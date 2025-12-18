# Phase 1: Web Vulnerability Scanning (Web Probing)

## Objective

After finding a live server with open ports (e.g., Port 80/443), the attacker shifts from "mapping" to "probing." They use automated tools to bombard the web server with thousands of requests, looking for specific software flaws (SQL Injection, XSS, outdated plugins) or hidden administrative pages (e.g., `/admin`, `/backup`).

## Detection Logic (Hybrid Approach)

We use a **Hybrid Defense** strategy here because scanners are noisy in two distinct ways: they often identify themselves (Signature), and they guess wrong frequently (Behavioral).

### 1. Signature-Based Detection (The "Name Tag")

Many scanning tools default to a specific "User-Agent" string that identifies them.

- **Normal Behavior:** User-Agent is "Mozilla/5.0 (Windows NT 10...)" or "Chrome/90...".
- **Malicious Behavior:** User-Agent explicitly contains "Nikto", "Nmap Scripting Engine", "sqlmap", or "Hydra".

### 2. Behavioral Detection (The "404 Noise")

Scanners use "dictionaries" to guess thousands of file paths (`/login.php`, `/wp-admin`, `/secret.txt`). Since most of these don't exist on your specific server, the server responds with "404 Not Found" errors.

- **Normal Behavior:** A user clicks a broken link once or twice.
- **Malicious Behavior:** A single IP generates a flood of 404 errors in seconds.

### The Rule Logic

#### **Rule A: Tool Signature Match**

> **IF** `http.request.headers.user_agent` contains **"Nessus"**, **"Nmap"**, **"Nikto"**, or **"Sqlmap"** > **THEN** Trigger Alert: "Known Web Vulnerability Scanner Detected"

#### **Rule B: Directory Brute Force (Error Rate)**

> **IF** a single `source.ip` receives **> 50** responses with `http.response.status_code: 404` > **WITHIN** 10 seconds
> **THEN** Trigger Alert: "High-Volume Web Directory Brute Force"

## Data Source

- **Sensor:** Packetbeat (preferred for raw wire data) or Filebeat (reading Nginx/Apache logs).
- **Protocol:** HTTP / HTTPS.
- **Key Fields:**
  - `user_agent.original` (The tool name)
  - `http.response.status_code` (The 404 error)
  - `source.ip` (The attacker)
