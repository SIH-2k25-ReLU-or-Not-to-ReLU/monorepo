import numpy as np
import time
from elasticsearch import Elasticsearch
from datetime import datetime
import random

# ==========================================
# 1. Configuration & Constants
# ==========================================
ELK_HOST = "http://localhost:9200"
FEATURE_VECTOR_INDEX = "drl-feature-vectors"
# Delay between sending each synthetic flow (in seconds)
SIMULATION_DELAY = 1.0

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
print(f"[*] Connecting Synthetic Streamer to ELK at {ELK_HOST}...")
es = Elasticsearch(ELK_HOST)
if es.ping():
    print(f"[+] Connected to Elasticsearch Successfully!")
else:
    print(f"[!] ERROR: Cannot connect to Elasticsearch. Streamer will fail.")
    exit()

# ==========================================
# 3. Synthetic Data Generation Function
# ==========================================
flow_counter = 0


def generate_synthetic_flow():
    global flow_counter

    # 70% chance of generating a 'benign' looking flow
    is_benign = random.random() < 0.7

    if is_benign:
        # Typical Benign Flow (Low packets, moderate duration)
        duration = random.uniform(500, 15000)
        packets = random.randint(5, 50)
        byte_rate = random.uniform(500, 10000)
    else:
        # Typical Anomalous Flow (High byte rate OR very long/short duration)
        if random.random() < 0.5:
            # High-Volume Burst (Simulating Exfiltration/DDoS)
            duration = random.uniform(10, 500)
            packets = random.randint(100, 500)
            byte_rate = random.uniform(50000, 500000)
        else:
            # Low-and-Slow (Simulating Covert Channel)
            duration = random.uniform(20000, 60000)
            packets = random.randint(2, 10)
            byte_rate = random.uniform(10, 500)

    # Calculate dependent features
    packet_length_mean = byte_rate * duration / packets if packets > 0 else 0
    flow_iat_mean = duration / packets if packets > 0 else 0
    fwd_packet_length_max = packet_length_mean * random.uniform(1.0, 1.5)

    feature_vector = {
        "Flow_Duration": duration,
        "Flow_Bytes_s": byte_rate,
        "Total_Fwd_Packets": float(packets),
        "Flow_IAT_Mean": flow_iat_mean,
        "Packet_Length_Mean": packet_length_mean,
        "Fwd_Packet_Length_Max": fwd_packet_length_max,
    }

    # Apply nan_to_num to handle any division by zero or resulting NaNs, ensuring data integrity
    for k, v in feature_vector.items():
        feature_vector[k] = np.nan_to_num(v)

    flow_counter += 1

    return feature_vector


# ==========================================
# 4. Main Streaming Loop
# ==========================================
if __name__ == "__main__":
    print(f"\n[*] STARTING SYNTHETIC DATA STREAMER...")

    try:
        while True:
            # 1. Generate new feature vector
            feature_vector = generate_synthetic_flow()
            flow_id = flow_counter

            # 2. Prepare log entry
            log_entry = {
                "@timestamp": datetime.now().isoformat(),
                "flow_id": int(flow_id),
                "is_processed": False,  # Flag for the DRL agent
                "features": {
                    k: float(v) for k, v in feature_vector.items()
                }
            }

            # 3. Write to the dedicated index
            try:
                # Use the flow_counter as the document ID
                es.index(index=FEATURE_VECTOR_INDEX,
                         id=flow_id,
                         document=log_entry)

                status = "ANOMALY-LIKE" if feature_vector['Flow_Bytes_s'] > 50000 or feature_vector['Flow_Duration'] > 20000 else "BENIGN-LIKE"

                print(
                    f"   [+] STREAMED Flow ID {int(flow_id)}. Status: {status} | Rate: {feature_vector['Flow_Bytes_s']:.0f} B/s")
            except Exception as e:
                print(f"   [X] Stream Failed for Flow ID {int(flow_id)}: {e}")

            time.sleep(SIMULATION_DELAY)

    except KeyboardInterrupt:
        print("\n[!] Synthetic Stream Stopped by User.")

    print(f"\n[=] Streamer Process Terminated.")
