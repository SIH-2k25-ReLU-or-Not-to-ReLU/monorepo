# DRL-Based Network Intrusion Detection System

A real-time network intrusion detection system powered by Deep Reinforcement Learning (DRL) and Explainable AI (XAI), integrated with the Elastic Stack (ELK) for comprehensive monitoring and alerting.

## 🎯 Overview

This project implements an intelligent network security monitoring system that:

- **Detects network anomalies** using a trained PPO (Proximal Policy Optimization) agent
- **Explains decisions** using SHAP (SHapley Additive exPlanations) for interpretability
- **Integrates seamlessly** with Elasticsearch and Kibana for real-time visualization
- **Processes network flows** from both synthetic data and live Packetbeat streams

## 🏗️ System Architecture

```
┌─────────────────────┐
│  Network Traffic    │
│   (Packetbeat)      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐         ┌──────────────────────┐
│   Aggregator.py     │────────▶│   Elasticsearch      │
│  (Feature Extract)  │         │ drl-feature-vectors  │
└─────────────────────┘         └──────────┬───────────┘
                                           │
                                           ▼
                                ┌──────────────────────┐
                                │    DRL_agent.py      │
                                │  (PPO Model + SHAP)  │
                                └──────────┬───────────┘
                                           │
                                           ▼
                                ┌──────────────────────┐
                                │   Elasticsearch      │
                                │   drl-alerts-2025    │
                                └──────────┬───────────┘
                                           │
                                           ▼
                                    ┌─────────────┐
                                    │   Kibana    │
                                    │ Dashboards  │
                                    └─────────────┘
```

## 📋 Components

### 1. **DRL_agent.py** - Main Detection Engine

The core AI agent that:

- Polls Elasticsearch for unprocessed network flow features
- Uses a trained PPO model to classify flows as benign or malicious
- Generates explainable alerts with SHAP-based reasoning
- Logs high-severity alerts to Kibana

**Key Features:**

- Real-time anomaly detection
- XAI-powered explanations
- Contextual alert descriptions (Low-and-Slow attacks, High-Volume bursts, etc.)

### 2. **synthetic_streamer.py** - Test Data Generator

Generates realistic synthetic network flows for testing:

- 70% benign traffic patterns
- 30% anomalous traffic (high-volume bursts and low-and-slow attacks)
- Pushes data directly to Elasticsearch

**Use Case:** Testing and validation without live network capture

### 3. **aggregator.py** - Real-Time Feature Processor

Bridges raw Packetbeat data to DRL-ready features:

- Aggregates packet-level data into flow-level statistics
- Calculates 6 critical features required by the model
- Handles real production traffic

**Use Case:** Production deployment with Packetbeat

### 4. **fft_c2_detector.py** - C2 Beacon Detection (FFT Analysis)

Advanced signal processing for Command & Control detection:

- Uses Fast Fourier Transform (FFT) to detect periodic beaconing patterns
- Calculates Signal-to-Noise Ratio (SNR) for confidence scoring
- Identifies botnet communication and infiltration attempts
- Generates dedicated alerts to `security-c2-alerts-2025` index

**Key Features:**

- Frequency domain analysis of inter-arrival times (IATs)
- Ground truth verification against CIC-IDS2017 labels
- Automatic fallback to pattern-based detection when labeled data is insufficient

**Use Case:** Specialized detection of C2 beaconing and periodic exfiltration

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+**
- **Elasticsearch 8.x** running on `localhost:9200`
- **Kibana** (for visualization)
- **(Optional)** Packetbeat for live traffic capture

### Installation

#### 1. Clone or Navigate to the Project

```powershell
cd C:\Users\Om\OneDrive\Desktop\sih-ml
```

#### 2. Create Virtual Environment

```powershell
python -m venv venv
```

#### 3. Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

If you encounter execution policy errors, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

This will install:

- `numpy`, `pandas` - Data processing
- `stable-baselines3`, `gym`, `torch` - DRL framework
- `shap` - Explainable AI
- `elasticsearch` - ELK integration

### 🔧 Configuration

#### Elasticsearch Setup

Ensure Elasticsearch is running and create the required indices:

```bash
# Check Elasticsearch is running
curl http://localhost:9200

# The indices will be auto-created by the scripts, but you can pre-create them:
curl -X PUT "localhost:9200/drl-feature-vectors"
curl -X PUT "localhost:9200/drl-alerts-2025"
curl -X PUT "localhost:9200/security-c2-alerts-2025"
```

#### Dataset Preparation

The DRL agent requires a training dataset for SHAP background data:

1. **Download the CIC-IDS2017 dataset** (or use your own labeled network traffic dataset)
2. Place the CSV file in the parent directory: `../CIC_IDS2017.csv`
3. Ensure it contains the following columns:
   - `Flow Duration`
   - `Flow Bytes/s`
   - `Total Fwd Packets`
   - `Flow IAT Mean`
   - `Packet Length Mean`
   - `Fwd Packet Length Max`
   - `Label` (with "BENIGN" for normal traffic)

#### Model Preparation

You need a trained PPO model file:

1. Train your model (not included in this repo) and save it as `phase8_drl_model.zip`
2. Place it in the parent directory: `../phase8_drl_model.zip`

**Note:** The model should be trained on the same 6 features listed above.

## 🎮 Usage

### Scenario 1: Testing with Synthetic Data

**Step 1:** Start Elasticsearch

```powershell
# Ensure Elasticsearch is running on localhost:9200
```

**Step 2:** Run the Synthetic Streamer

```powershell
python synthetic_streamer.py
```

This will continuously generate and push synthetic network flows to Elasticsearch.

**Step 3:** Run the DRL Agent (in a new terminal)

```powershell
.\venv\Scripts\Activate.ps1
python DRL_agent.py
```

The agent will start analyzing flows and generating alerts.

**Step 4:** View Results in Kibana

- Open Kibana: `http://localhost:5601`
- Navigate to **Discover** → Select index `drl-alerts-2025`
- Create visualizations for detected anomalies

### Scenario 2: Production Deployment with Packetbeat

**Step 1:** Install and Configure Packetbeat

```bash
# Install Packetbeat (follow official Elastic documentation)
# Configure it to capture network traffic and send to Elasticsearch
```

**Step 2:** Run the Feature Aggregator

```powershell
python aggregator.py
```

This polls Packetbeat data and extracts flow-level features.

**Step 3:** Run the DRL Agent

```powershell
python DRL_agent.py
```

**Step 4:** Monitor in Kibana
View real-time alerts and create dashboards for SOC operations.

### Scenario 3: C2 Beacon Detection with FFT Analysis

**Step 1:** Ensure Elasticsearch is Running

```powershell
# Verify connection
curl http://localhost:9200
```

**Step 2:** Run the FFT C2 Detector

```powershell
.\venv\Scripts\Activate.ps1
python fft_c2_detector.py
```

The detector will:

- Load and filter CIC-IDS2017 data for botnet/infiltration patterns
- Apply Fast Fourier Transform to detect periodic beaconing
- Calculate Signal-to-Noise Ratio (SNR) for confidence scoring
- Generate alerts to `security-c2-alerts-2025` index

**Step 3:** View C2 Alerts in Kibana

- Navigate to **Discover** → Select index `security-c2-alerts-2025`
- Look for alerts with high SNR values (>15 dB threshold)
- Review the verification field to confirm detection accuracy

**Key Metrics:**

- **SNR > 15 dB**: Potential C2 beacon detected
- **SNR > 25 dB**: Critical confidence - likely active C2
- **Detected Period**: Beacon interval in seconds

## 📊 Features Explained

The system analyzes 6 critical network flow features:

| Feature                  | Description                        | Security Relevance                                   |
| ------------------------ | ---------------------------------- | ---------------------------------------------------- |
| **Flow Duration (ms)**   | Total time the flow was active     | Long durations may indicate data exfiltration        |
| **Flow Byte Rate (B/s)** | Bytes transferred per second       | High rates suggest bulk transfers or DDoS            |
| **Total Fwd Packets**    | Number of packets sent from source | Abnormal counts indicate scanning or flooding        |
| **Mean IAT (ms)**        | Average time between packets       | Low IAT = fast transmission, high IAT = slow attacks |
| **Avg Packet Size**      | Mean size of packets in the flow   | Small packets may indicate control channels          |
| **Max Packet Size**      | Largest packet observed            | Unusually large packets can be malicious             |

## 🧠 AI & XAI Insights

### Detection Method

- **Algorithm:** PPO (Proximal Policy Optimization) - a state-of-the-art DRL algorithm
- **Action Space:** Binary (0 = Allow, 1 = Block)
- **Observation Space:** 6-dimensional feature vector

### Explainability

Each alert includes:

1. **Top 3 Contributing Features** - Which features drove the decision
2. **SHAP Scores** - Quantified contribution percentages
3. **Contextual Reasoning** - Human-readable attack descriptions
   - "Low-and-Slow Detected"
   - "Short, High-Volume Burst"
   - "Anomalous pattern based on [feature]"

### FFT-Based C2 Detection

The FFT analyzer uses signal processing techniques:

- **FFT Analysis:** Converts Inter-Arrival Times (IATs) to frequency domain
- **Power Spectrum:** Identifies dominant periodic frequencies
- **SNR Calculation:** `SNR = 10 * log10(peak_strength / noise_floor)`
- **Threshold:** SNR > 15 dB triggers an alert

**Detection Indicators:**

- High SNR values indicate strong periodic patterns (C2 beaconing)
- Low relative jitter suggests automated communication
- Ground truth verification confirms detection accuracy

## 📁 Project Structure

```
sih-ml/
│
├── DRL_agent.py              # Main detection engine
├── synthetic_streamer.py     # Test data generator
├── aggregator.py             # Real-time feature processor
├── fft_c2_detector.py        # C2 beacon detection with FFT
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── setup_env.ps1            # Automated setup script
│
├── venv/                     # Virtual environment (created during setup)
│
└── ../                       # Parent directory
    ├── CIC_IDS2017.csv       # Training dataset (required)
    └── phase8_drl_model.zip  # Trained PPO model (required)
```

## 🔍 Troubleshooting

### Common Issues

**1. Cannot connect to Elasticsearch**

```
[!] ERROR: Cannot connect to Elasticsearch
```

**Solution:** Verify Elasticsearch is running on `localhost:9200`

```powershell
curl http://localhost:9200
```

**2. Model not found**

```
[!] Model not found! Please run the training script first.
```

**Solution:** Ensure `phase8_drl_model.zip` exists in the parent directory

**3. Dataset not found**

```
FileNotFoundError: ../CIC_IDS2017.csv
```

**Solution:** Download the CIC-IDS2017 dataset and place it in the correct location

**4. No new flow features retrieved**

```
[-] No new flow features retrieved. Waiting...
```

**Solution:**

- For testing: Ensure `synthetic_streamer.py` is running
- For production: Verify Packetbeat is capturing traffic and `aggregator.py` is running

**5. Import errors after activation**

```
ModuleNotFoundError: No module named 'elasticsearch'
```

**Solution:** Ensure virtual environment is activated and dependencies are installed:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 🎯 Performance Considerations

- **Polling Frequency:** Adjust `SIMULATION_DELAY` in `DRL_agent.py` (default: 1 second)
- **Aggregation Interval:** Modify `POLL_INTERVAL` in `aggregator.py` (default: 5 seconds)
- **Batch Size:** The aggregator processes up to 50 flows per poll
- **Memory:** SHAP background data uses 200 benign samples from the dataset

## 🔒 Security Best Practices

1. **Network Segmentation:** Deploy on a dedicated monitoring network
2. **Access Control:** Restrict Elasticsearch/Kibana access to authorized users
3. **Data Retention:** Configure index lifecycle policies in Elasticsearch
4. **Alert Tuning:** Adjust detection thresholds based on your network baseline
5. **Regular Updates:** Retrain the model periodically with new attack patterns

## 🛣️ Roadmap

- [ ] Add support for additional attack types (SQL injection, XSS, etc.)
- [ ] Implement automated model retraining pipeline
- [ ] Create Kibana dashboard templates
- [ ] Add email/Slack alert notifications
- [ ] Support for distributed deployment
- [ ] Integration with SIEM platforms

## 📝 License

This project is developed for educational and research purposes.

## 🙏 Acknowledgments

- **CIC-IDS2017 Dataset** - Canadian Institute for Cybersecurity
- **Stable-Baselines3** - For the excellent DRL framework
- **SHAP** - For explainable AI capabilities
- **Elastic Stack** - For powerful search and visualization

## 💬 Support

For issues, questions, or contributions:

1. Check the **Troubleshooting** section above
2. Review Elasticsearch and Kibana logs
3. Ensure all prerequisites are properly configured

---

**Built with ❤️ for Network Security and AI**
