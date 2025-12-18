import numpy as np
import pandas as pd
from datetime import datetime
import uuid
from elasticsearch import Elasticsearch, ConnectionError

# ==========================================
# 1. CONFIGURATION & CONSTANTS
# ==========================================
ELK_HOST = "http://localhost:9200"
INDEX_NAME = "security-c2-alerts-2025"
CIC_IDS_FILE = "../CIC_IDS2017.csv"
SNR_THRESHOLD = 15.0  # Minimum Signal-to-Noise Ratio (in dB) to flag as C2

# --- TARGET FLOW PARAMETERS ---
# NOTE: CIC-IDS2017 dataset doesn't include IP addresses or timestamps in the CSV
# We'll filter based on Label (attack type) instead
# These variables are kept for reference but not used in the current implementation
# Example: Victim host IP (for documentation)
ANALYSIS_SRC_IP = "192.168.10.8"
# Example: Attacker C2 IP (for documentation)
ANALYSIS_DST_IP = "205.174.165.73"

# ==========================================
# 2. DATA LOADING AND FILTERING
# ==========================================


def load_and_filter_c2_data(filepath, src_ip, dst_ip):
    """
    Loads CIC-IDS data, cleans, and filters flows for C2/Botnet traffic.
    NOTE: CIC-IDS2017 doesn't have Source_IP/Dest_IP columns, so we filter by Label instead.
    """
    print(f"[*] Loading and preparing data from {filepath}...")

    # Load data robustly (limit rows for faster testing)
    df = pd.read_csv(filepath, index_col=False, nrows=50000)

    # Clean column names (CRITICAL step for CIC-IDS)
    df.columns = df.columns.str.strip().str.replace(
        r'[/\s]+', '_', regex=True).str.strip()

    print(
        f"[*] Loaded {len(df)} flows. Available columns: {df.columns.tolist()[:5]}...")

    # --- FILTER FOR C2/BOTNET TRAFFIC ---
    # Since CIC-IDS doesn't have IP/Timestamp columns, we filter by attack type
    # Look for Botnet, Infiltration, or DDoS patterns (known C2 indicators)
    c2_keywords = ['Bot', 'Infiltration', 'DDoS']
    df_filtered = df[df['Label'].str.contains(
        '|'.join(c2_keywords), case=False, na=False)]

    if len(df_filtered) < 50:
        print(
            f"[!] Warning: Insufficient C2/Botnet flows ({len(df_filtered)} < 50).")
        print(
            f"[*] Trying alternative: Using flows with suspicious periodicity patterns...")
        # Fallback: Use flows with low variance in IAT (indicator of beaconing)
        df['IAT_Variance'] = df['Flow_IAT_Std'] / (df['Flow_IAT_Mean'] + 1)
        df_filtered = df[df['IAT_Variance'] < 0.3].head(500)

    df_filtered = df_filtered.reset_index(drop=True)

    print(f"[+] Filtered to {len(df_filtered)} suspicious flows.")

    # --- SIMULATE TIMESTAMPS BASED ON FLOW IAT ---
    # Use the Flow_IAT_Mean as inter-arrival times
    if 'Flow_IAT_Mean' in df_filtered.columns:
        iats = df_filtered['Flow_IAT_Mean'].values / \
            1000000  # Convert microseconds to seconds
    else:
        print("[!] ERROR: Flow_IAT_Mean column not found!")
        return None, None, None

    # Remove invalid IATs
    iats = iats[~np.isnan(iats)]
    iats = iats[iats > 0]

    if len(iats) < 50:
        print(
            f"[!] Insufficient valid IATs ({len(iats)} < 50) for FFT analysis.")
        return None, None, None

    # Get the ground truth label for verification
    ground_truth_label = df_filtered['Label'].iloc[0] if len(
        df_filtered) > 0 else "Unknown"

    print(f"[+] Extracted {len(iats)} IATs for periodicity analysis.")
    print(f"[+] Ground Truth Label: {ground_truth_label}")

    return df_filtered, iats, ground_truth_label

# ==========================================
# 3. SIGNAL PROCESSING: FFT ANALYSIS
# ==========================================


def analyze_periodicity(iats):
    """
    Applies Fast Fourier Transform (FFT) to the IATs to find dominant frequency (C2 beacon).
    """
    N = len(iats)
    fft_result = np.fft.fft(iats)
    power_spectrum = np.abs(fft_result)**2

    dominant_index = np.argmax(power_spectrum[1:N//2]) + 1

    peak_strength = power_spectrum[dominant_index]
    noise_floor = np.mean(np.delete(power_spectrum, dominant_index))
    detection_score_dB = 10 * np.log10(peak_strength / noise_floor)

    total_time_window = iats.sum()
    detected_period = total_time_window / dominant_index

    return detected_period, detection_score_dB

# ==========================================
# 4. MAIN EXECUTION & ELK LOGGING
# ==========================================


if __name__ == "__main__":

    # A. Setup ELK Connection
    try:
        es = Elasticsearch(ELK_HOST)
        es.info()
        elk_enabled = True
        print(f"[+] Connected to Elasticsearch at {ELK_HOST}")
    except ConnectionError:
        elk_enabled = False
        print("[X] ELK Connection failed. Alerts will only print to console.")

    # B. Load Data and Analyze
    # Note: IPs are not used since CIC-IDS2017 doesn't contain them
    df_filtered, iats, ground_truth_label = load_and_filter_c2_data(
        CIC_IDS_FILE, ANALYSIS_SRC_IP, ANALYSIS_DST_IP
    )

    if iats is None:
        exit()

    detected_period, detection_score_dB = analyze_periodicity(iats)

    # C. Generate Alert
    if detection_score_dB > SNR_THRESHOLD:

        confidence = "CRITICAL" if detection_score_dB > SNR_THRESHOLD + 10 else "HIGH"
        mean_iat = np.mean(iats)
        std_iat = np.std(iats)

        # --- ALERT DOCUMENT ---
        alert_doc = {
            "@timestamp": datetime.now().isoformat(),
            "event_type": "C2_Beacon_Detection",
            "detection_method": "FFT_Periodicity_Analysis",
            "host_ip": ANALYSIS_SRC_IP,
            "dest_target": ANALYSIS_DST_IP,
            "severity": confidence,
            "message": f"CRITICAL: C2 Beaconing detected with SNR {detection_score_dB:.2f} dB. Period is {detected_period:.2f}s.",

            # --- CONTEXTUAL EVIDENCE & VERIFICATION ---
            "periodicity_analysis": {
                "detected_period_seconds": f"{detected_period:.2f}",
                "signal_to_noise_ratio_db": f"{detection_score_dB:.2f}",
                "mean_interval_s": f"{mean_iat:.2f}",
                "relative_jitter_pct": f"{(std_iat / mean_iat) * 100:.2f}",
                "flows_analyzed_count": len(iats)
            },
            "verification": {  # <-- NEW VERIFICATION BLOCK
                "ground_truth_label": ground_truth_label,
                "detection_result": "MATCH" if "Botnet" in ground_truth_label or "Infiltration" in ground_truth_label else "POTENTIAL FALSE POSITIVE"
            },
            "proactive_action": "Isolate host and block communication to destination."
        }

        # Send Alert to ELK
        if elk_enabled:
            try:
                es.index(index=INDEX_NAME, document=alert_doc)
                print(
                    f"\n[!!!] {confidence} ALERT SENT TO ELK - SNR: {detection_score_dB:.2f} dB")
                print(f"[+] Alert indexed to: {INDEX_NAME}")
                print(
                    f"[+] Detection Result: {alert_doc['verification']['detection_result']}")
            except Exception as e:
                print(f"\n[X] ELK Indexing FAILED: {e}")
        else:
            print("\n[!!!] ALERT TRIGGERED (ELK Disabled) !!!")
            print(f"[*] SNR: {detection_score_dB:.2f} dB")
            print(f"[*] Period: {detected_period:.2f}s")
            print(f"[*] Ground Truth: {ground_truth_label}")

    else:
        print(
            f"[*] No strong periodicity detected (SNR: {detection_score_dB:.2f} dB < {SNR_THRESHOLD} dB threshold).")
        print("[*] Traffic appears random or non-periodic.")
