# 📡 Network Sensor Setup (Packetbeat)

This module captures raw network traffic (DNS, HTTP, Flows) to detect **Reconnaissance**, **C2 Beacons**, and **Data Exfiltration**.

## 📋 Prerequisites
* A Linux machine (Ubuntu/Debian recommended) acting as a gateway or mirror.

## 🚀 Quick Start (Docker)

1.  **Identify your Network Interface:**
    Run `ip addr` and find your main interface (e.g., `eth0`, `ens33`, or `wlan0`).

2.  **Edit `packetbeat.yml`:**
    * Find `packetbeat.interfaces.device: any`. Changing `any` to your specific interface (e.g., `eth0`) is recommended for better performance, but `any` works for labs.
    * Ensure `output.logstash` points to your ELK Server IP.

3.  **Run the Sensor:**
    ```bash
    docker-compose up -d
    ```

4.  **Verify:**
    * Check logs: `docker logs -f packetbeat_sensor`
    * Go to Kibana -> Discover. You should see `packetbeat-*` logs flowing in.

## ⚙️ What this captures
* **DNS:** Queries, Responses (Detects Tunneling/DGA).
* **HTTP:** URI, Headers, Body (Detects SQLi, Uploads).
* **Flows:** Byte counts, Durations (Detects Large Uploads/Exfiltration).
* **ICMP:** Pings (Detects Scanning).