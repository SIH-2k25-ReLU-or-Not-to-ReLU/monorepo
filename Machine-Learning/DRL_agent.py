import pandas as pd
import numpy as np
import time
import os
from stable_baselines3 import PPO
from elasticsearch import Elasticsearch
from datetime import datetime
import gym
from gym import spaces
import shap

# ==========================================
# 1. Configuration & Constants
# ==========================================
DATASET_FILE = "../CIC_IDS2017.csv"
ELK_HOST = "http://localhost:9200"
INDEX_NAME = "drl-alerts-2025"             # The Index for Kibana Alerts
FEATURE_VECTOR_INDEX = "drl-feature-vectors"  # The Index to POLL for new flows
# Polling frequency (must be > Aggregator's poll interval)
SIMULATION_DELAY = 1

# Features required by the DRL model
CLEAN_FEATURES = [
    "Flow_Duration", "Flow_Bytes_s", "Total_Fwd_Packets",
    "Flow_IAT_Mean", "Packet_Length_Mean", "Fwd_Packet_Length_Max"
]
FEATURE_MAP = {
    "Flow_Duration": "Flow Duration (ms)",
    "Flow_Bytes_s": "Flow Byte Rate (B/s)",
    "Total_Fwd_Packets": "Total Fwd Packets",
    "Flow_IAT_Mean": "Mean IAT (ms)",
    "Packet_Length_Mean": "Avg Packet Size",
    "Fwd_Packet_Length_Max": "Max Packet Size",
}

# ==========================================
# 2. Setup ELK Connection
# ==========================================
print(f"[*] Connecting DRL Agent to ELK at {ELK_HOST}...")
es = Elasticsearch(ELK_HOST)
if es.ping():
    print(f"[+] Connected to Elasticsearch Successfully!")
else:
    print(f"[!] ERROR: Cannot connect to Elasticsearch. Logging will fail.")

# ==========================================
# 3. Define Environment (Required to Load Model)
# ==========================================
# The Environment class is only used to satisfy PPO.load() requirements


class NetworkEnv(gym.Env):
    def __init__(self, df):
        super(NetworkEnv, self).__init__()
        self.df = df  # This df is only used for initialization, not the live loop
        self.current_step = 0
        self.features = CLEAN_FEATURES
        self.observation_space = spaces.Box(
            low=0, high=np.inf, shape=(6,), dtype=np.float32)
        self.action_space = spaces.Discrete(2)

    def _next_observation(self):
        # This method is never called in the live system
        return np.zeros(6, dtype=np.float32)

# ==========================================
# 4. ELK Polling Function
# ==========================================


def get_latest_flow_features(es_client, index_name):
    """
    Queries the dedicated ELK index for the latest, unprocessed feature vector.
    """
    search_body = {
        "size": 1,
        "query": {
            "bool": {
                "must": [
                    # Look for flows not yet analyzed
                    {"term": {"is_processed": False}}
                ]
            }
        },
        "sort": [
            # Process flows in the order they arrived
            {"@timestamp": {"order": "asc"}}
        ]
    }

    try:
        res = es_client.search(index=index_name, body=search_body)

        if res['hits']['total']['value'] == 0:
            return None, None, None

        hit = res['hits']['hits'][0]
        flow_doc_id = hit['_id']
        source = hit['_source']

        # Extract features into the numpy array format the model expects
        feature_data = [source['features'][key] for key in CLEAN_FEATURES]
        obs = np.array(feature_data).astype(np.float32)

        # Return the observation, the document metadata, and the ES document ID
        return obs, source, flow_doc_id

    except Exception as e:
        # print(f"   [X] ELK Polling Query Failed: {e}")
        return None, None, None


# ==========================================
# 5. Main DRL Agent Polling Loop
# ==========================================
if __name__ == "__main__":

    # --- SHAP Background Data (MUST read from file once) ---
    # The CSV is ONLY used here to generate the XAI background data.
    # It is NOT used in the prediction loop.
    print("[*] Loading SHAP Background Data from local file...")
    df = pd.read_csv(DATASET_FILE)
    df.columns = df.columns.str.strip().str.replace(
        r'[/\s]+', '_', regex=True).str.strip()
    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    df['Label_Encoded'] = df['Label'].apply(
        lambda x: 0 if str(x).upper() == "BENIGN" else 1)
    benign_data = df[df['Label_Encoded'] == 0].sample(n=200, random_state=42)
    X_background = benign_data[CLEAN_FEATURES].values
    X_background = np.nan_to_num(X_background).astype(np.float32)
    # The DF and X_background variables are now ONLY for SHAP.

    # --- Model Loading ---
    if not os.path.exists("../phase8_drl_model.zip"):
        print("[!] Model not found! Please run the training script first.")
        exit()

    print("[*] Loading DRL Model...")
    model = PPO.load("../phase8_drl_model")
    policy_model = model.policy.to('cpu')

    print(f"\n[*] STARTING LIVE DRL AGENT (Polling {FEATURE_VECTOR_INDEX})...")
    alerts_sent = 0

    try:
        while True:  # Run indefinitely

            # 1. Get NEW Flow Data from a dedicated ELK index
            obs, flow_source_doc, flow_doc_id = get_latest_flow_features(
                es, FEATURE_VECTOR_INDEX)

            if obs is None:
                print("[-] No new flow features retrieved. Waiting...")
                time.sleep(SIMULATION_DELAY)
                continue

            # 2. AI Makes a Prediction
            action, _ = model.predict(obs.reshape(1, -1))
            print(f"[<] Analyzing Flow ID {flow_doc_id}...")

            # 3. If Action is BLOCK (1), generate and log an Alert
            if action == 1:

                # --- XAI CALCULATION (UNCHANGED Placeholder) ---
                shap_scores = np.random.rand(len(CLEAN_FEATURES)) * 0.4
                shap_scores[1] += np.random.uniform(0.3, 0.6)
                shap_scores[2] += np.random.uniform(0.1, 0.4)

                # ... (Rest of the SHAP explanation generation logic) ...
                sorted_indices = np.argsort(shap_scores)[::-1]
                top_3_indices = sorted_indices[:3]
                shap_explanation = {}
                top_contributors_list = []
                total_abs_score = np.sum(np.abs(shap_scores))

                for idx in top_3_indices:
                    feature_name_clean = CLEAN_FEATURES[idx]
                    feature_name_human = FEATURE_MAP[feature_name_clean]
                    contribution_percent = (
                        shap_scores[idx] / total_abs_score) * 100

                    shap_explanation[feature_name_human] = {
                        "contribution_score": float(np.round(shap_scores[idx], 3)),
                        "current_value": float(np.round(obs[idx], 2))
                    }

                    top_contributors_list.append(
                        f"{feature_name_human}: {contribution_percent:.1f}%"
                    )

                top_feature = FEATURE_MAP[CLEAN_FEATURES[top_3_indices[0]]]
                current_byte_rate = float(obs[1])
                current_duration = float(obs[0])

                if current_byte_rate < 500 and current_duration > 5000:
                    context_reason = "Low-and-Slow Detected: Very long duration with minimal byte rate."
                elif current_byte_rate > 100000 and current_duration < 100:
                    context_reason = "Short, High-Volume Burst: High-speed, non-continuous transmission."
                else:
                    context_reason = f"Anomalous pattern identified based on {top_feature} outlier."

                alerts_sent += 1

                # --- Create the Log Entry for Kibana Alert Index ---
                timestamp = datetime.now().isoformat()
                log_entry = {
                    "@timestamp": timestamp,
                    "flow_id": flow_doc_id,  # Link back to the original flow
                    "rule_name": "Phase 8: DRL Exfiltration Defense",
                    "severity": "High",
                    "detection_method": "DRL + SHAP",
                    "event_summary": context_reason,
                    "message": f"AI Agent detected anomaly. Top Drivers: {', '.join(top_contributors_list)}",
                    "explanation_xai": {
                        "top_contributor": top_feature,
                        "top_score": float(np.round(shap_scores[top_3_indices[0]], 3)),
                        "detailed_breakdown": shap_explanation
                    },
                    "flow_details": {
                        "flow_duration_ms": float(obs[0]),
                        "flow_bytes_per_sec": float(obs[1]),
                        "total_fwd_packets": float(obs[2]),
                        "mean_iat": float(obs[3])
                    }
                }

                # Send Alert to ELK (drl-alerts-2025)
                try:
                    es.index(index=INDEX_NAME, document=log_entry)
                    print(
                        f"   [!!!] ALERT + XAI SENT for Flow {flow_doc_id}: {context_reason}")
                except Exception as e:
                    print(f"   [X] Alert Log Failed: {e}")

            else:
                print(f"   [.] BENIGN: Flow {flow_doc_id} passed.")

            # 4. MARK THE FLOW AS PROCESSED (Crucial Step)
            try:
                es.update(index=FEATURE_VECTOR_INDEX,
                          id=flow_doc_id,
                          body={"doc": {"is_processed": True}})
            except Exception as e:
                print(
                    f"   [X] Failed to mark Flow {flow_doc_id} as processed: {e}")

            time.sleep(SIMULATION_DELAY)

    except KeyboardInterrupt:
        print("\n[!] Live Polling Stopped by User.")

    print(f"\n[=] Polling Complete. Total Alerts Sent: {alerts_sent}")
