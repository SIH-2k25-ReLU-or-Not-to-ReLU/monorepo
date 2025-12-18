import numpy as np
import time
from elasticsearch import Elasticsearch
from datetime import datetime

# ==========================================
# 1. Configuration & Constants
# ==========================================
ELK_HOST = "http://localhost:9200"
PACKETBEAT_INDEX = "packetbeat-*"  # Index where your raw Packetbeat data lands
FEATURE_VECTOR_INDEX = "drl-feature-vectors"  # Index to write processed features
POLL_INTERVAL = 5  # Time (seconds) between polling Packetbeat for new flows
# Time to wait for a flow to be considered 'complete' (Elasticsearch aggregation time window)
FLOW_INACTIVITY_TIMEOUT = "30s"

# Features required by the DRL model
CLEAN_FEATURES = [
    "Flow_Duration",
    "Flow_Bytes_s",
    "Total_Fwd_Packets",
    "Flow_IAT_Mean",
    "Packet_Length_Mean",
    "Fwd_Packet_Length_Max"
]

# ==========================================
# 2. Setup ELK Connection
# ==========================================
print(f"[*] Connecting Feature Aggregator to ELK at {ELK_HOST}...")
es = Elasticsearch(ELK_HOST)
if es.ping():
    print(f"[+] Connected to Elasticsearch Successfully!")
else:
    print(f"[!] ERROR: Cannot connect to Elasticsearch. Aggregator will fail.")
    exit()

# ==========================================
# 3. Aggregation Logic (The Hard Part)
# ==========================================


def calculate_flow_features(es_client, index_name):
    """
    Polls the raw Packetbeat index, aggregates data into flow features,
    and writes the final feature vector to a clean index.

    This uses Elasticsearch Aggregations to mimic flow calculation.
    """

    # 1. AGGREGATE RAW PACKETBEAT DATA INTO FLOWS
    # We find the top flows (defined by a hash of source/dest IP/Port and protocol)
    # that have been recently active but are now 'inactive' (to ensure flow completeness).

    # NOTE: Flow ID must be a unique identifier in Packetbeat, usually defined
    # by its internal hash field, e.g., 'network.flow.id'.
    # We will use 'source.ip' + 'destination.ip' + 'network.transport' as a simulated Flow ID for robustness.

    # Find flows whose last event was recent (last 30 seconds) but haven't been processed yet.

    search_body = {
        "size": 0,
        "aggs": {
            "recent_flows": {
                # Aggregate on a composite key to define a unique flow
                "composite": {
                    "sources": [
                        {"s_ip": {"terms": {"field": "source.ip"}}},
                        {"d_ip": {"terms": {"field": "destination.ip"}}},
                        {"proto": {"terms": {"field": "network.transport"}}}
                    ],
                    "size": 50  # Process up to 50 flows per poll
                },
                # Calculate the 6 required features for each flow
                "aggs": {
                    "flow_duration": {"max": {"field": "event.duration"}},
                    "total_fwd_packets": {"value_count": {"field": "@timestamp"}},
                    "total_bytes": {"sum": {"field": "destination.bytes"}},
                    "max_packet_length": {"max": {"field": "destination.bytes"}},
                    # Simplified IAT approximation
                    "min_iat": {"min": {"field": "event.duration"}},
                    # Simplified IAT approximation
                    "max_iat": {"max": {"field": "event.duration"}},
                }
            }
        },
        "query": {
            "range": {
                "@timestamp": {
                    "gte": "now-5m"  # Look for any packets in the last 5 minutes
                }
            }
        }
    }

    try:
        res = es_client.search(
            index=index_name, body=search_body, request_timeout=60)
        flow_buckets = res['aggregations']['recent_flows']['buckets']

        processed_count = 0
        for bucket in flow_buckets:
            key = bucket['key']

            # Use a unique identifier based on the aggregation keys
            # The flow_id used here must be unique and consistent!
            flow_id = f"{key['s_ip']}-{key['d_ip']}-{key['proto']}-{bucket['doc_count']}"

            # Check if this flow_id has already been processed and logged in the clean index
            if es_client.exists(index=FEATURE_VECTOR_INDEX, id=flow_id):
                continue

            duration_s = bucket['flow_duration']['value'] / \
                1e9 if bucket['flow_duration']['value'] else 1e-6  # Convert ns to s
            total_bytes = bucket['total_bytes']['value'] if bucket['total_bytes']['value'] else 0

            # --- Feature Calculation ---
            feature_vector = {
                # ms
                "Flow_Duration": bucket['flow_duration']['value'] / 1000000 if bucket['flow_duration']['value'] else 0,
                "Flow_Bytes_s": total_bytes / duration_s,  # B/s
                "Total_Fwd_Packets": bucket['total_fwd_packets']['value'],
                # Approximated mean IAT (ms)
                "Flow_IAT_Mean": ((bucket['max_iat']['value'] - bucket['min_iat']['value']) / bucket['total_fwd_packets']['value']) / 1000000 if bucket['total_fwd_packets']['value'] > 1 else 0,
                "Packet_Length_Mean": total_bytes / bucket['total_fwd_packets']['value'] if bucket['total_fwd_packets']['value'] else 0,
                "Fwd_Packet_Length_Max": bucket['max_packet_length']['value'] if bucket['max_packet_length']['value'] else 0,
            }

            # --- Write to the dedicated clean index ---
            log_entry = {
                "@timestamp": datetime.now().isoformat(),
                "flow_id": flow_id,
                "is_processed": False,  # Flag for the DRL agent to check
                "features": {k: float(v) for k, v in feature_vector.items()}
            }

            es_client.index(index=FEATURE_VECTOR_INDEX,
                            id=flow_id, document=log_entry)
            processed_count += 1

        print(
            f"   [+] Aggregated and Streamed {processed_count} new flows from Packetbeat.")

    except Exception as e:
        print(f"   [X] Aggregation Failed (Check ELK/Packetbeat setup): {e}")


# ==========================================
# 4. Main Loop
# ==========================================
if __name__ == "__main__":
    print(f"\n[*] STARTING REAL-TIME FEATURE AGGREGATOR...")

    try:
        while True:
            calculate_flow_features(es, PACKETBEAT_INDEX)
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n[!] Feature Aggregator Stopped by User.")

    print(f"\n[=] Aggregator Process Terminated.")
