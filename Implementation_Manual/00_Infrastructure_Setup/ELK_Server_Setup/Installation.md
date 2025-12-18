# 🛡️ NTRO APT Defense Framework: Infrastructure Setup Guide

**Project:** Advanced Persistent Threat (APT) Detection using Federated ELK & Graph Analytics
**Team:** ReLU or Not to ReLU (Team ID: 99480)

This guide provides three methods to set up the detection infrastructure (ELK Stack + Sensors).

---

## 🚀 Method 1: Docker Setup (Recommended)

_Best for: Speed, reliability, and ensuring everyone has the same environment._

### 1\. Prerequisites

_If using Windows_

**1. Install Docker Desktop:** [Download Here](https://www.docker.com/products/docker-desktop)
**2. Allocate Resources:** Ensure Docker has at least **4GB RAM**. (Settings -\> Resources).

_If using Linux_

**1. Install Docker**
This script automatically detects your OS and installs the latest Docker Engine and Docker Compose plugin.

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

**2. Configure User Permissions (Avoid `sudo`)**
By default, Docker requires root. This fixes permission errors so you can run commands easily.

```bash
sudo usermod -aG docker $USER
newgrp docker
```

_(Verify by running `docker run hello-world`. If it works without `sudo`, you are set.)_

**3. Configure Virtual Memory (CRITICAL for Elasticsearch)**
Elasticsearch uses a `mmapfs` directory to store indices. The default operating system limits on mmap counts are too low, which **will cause Elasticsearch to crash** immediately upon startup.

- **Temporary Fix (Resets on reboot):**

  ```bash
  sudo sysctl -w vm.max_map_count=262144
  ```

- **Permanent Fix:**

  ```bash
  echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
  sudo sysctl -p
  ```

### 2\. Deployment

1.  Navigate to the `00_Infrastructure_Setup/ELK_Server_Setup/` directory.
2.  **Run the Stack:**
    ```bash
    docker-compose up -d
    ```
3.  **Verify:** Open `http://localhost:5601`. If Kibana loads, you are ready.

---

## 🖥️ Method 2: Manual Setup on Windows

_Use this if you are running the server directly on a Windows laptop without Docker._

### 1\. Elasticsearch

1.  **Download:** [Elasticsearch 8.11 (Windows)](https://www.elastic.co/downloads/elasticsearch)
2.  **Unzip:** Extract to `C:\ELK\elasticsearch`.
3.  **Configure:** Edit `config/elasticsearch.yml`:
    ```yaml
    network.host: 0.0.0.0
    http.port: 9200
    xpack.security.enabled: false
    discovery.type: single-node
    ```
4.  **Run:** Open CMD as Admin -\> `cd C:\ELK\elasticsearch\bin` -\> `elasticsearch.bat`.

### 2\. Kibana

1.  **Download:** [Kibana 8.11 (Windows)](https://www.elastic.co/downloads/kibana)
2.  **Unzip:** Extract to `C:\ELK\kibana`.
3.  **Configure:** Edit `config/kibana.yml`:
    ```yaml
    server.port: 5601
    server.host: "0.0.0.0"
    elasticsearch.hosts: ["http://localhost:9200"]
    ```
4.  **Run:** `bin\kibana.bat`.

### 3\. Logstash

1.  **Download:** [Logstash 8.11](https://www.elastic.co/downloads/logstash)
2.  **Unzip:** Extract to `C:\ELK\logstash`.
3.  **Pipeline Config:** Create `config/ntro-pipeline.conf`:
    ```ruby
    input { beats { port => 5044 } }
    output {
      elasticsearch { hosts => ["http://localhost:9200"] index => "ntro-logs" }
      stdout { codec => rubydebug }
    }
    ```
4.  **Run:** `bin\logstash.bat -f config\ntro-pipeline.conf`.

---

## 🐧 Method 3: Manual Setup on Linux (Ubuntu/Debian)

_Use this for a cloud VM or dedicated Linux server._

### 1\. Install Java & Add Repos

```bash
sudo apt update && sudo apt install default-jre -y
curl -fsSL https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo gpg --dearmor -o /usr/share/keyrings/elastic.gpg
echo "deb [signed-by=/usr/share/keyrings/elastic.gpg] https://artifacts.elastic.co/packages/8.x/apt stable main" | sudo tee /etc/apt/sources.list.d/elastic-8.x.list
sudo apt update
```

### 2\. Install & Configure Components

#### **Elasticsearch**

```bash
sudo apt install elasticsearch -y
```

- **Edit Config:** `sudo nano /etc/elasticsearch/elasticsearch.yml`
  - Set `network.host: 0.0.0.0`
  - Set `xpack.security.enabled: false`
  - Set `discovery.type: single-node`
- **Start:** `sudo systemctl start elasticsearch`

#### **Kibana**

```bash
sudo apt install kibana -y
```

- **Edit Config:** `sudo nano /etc/kibana/kibana.yml`
  - Set `server.host: "0.0.0.0"`
  - Set `elasticsearch.hosts: ["http://localhost:9200"]`
- **Start:** `sudo systemctl start kibana`

#### **Logstash**

```bash
sudo apt install logstash -y
```

- **Create Pipeline:** `sudo nano /etc/logstash/conf.d/ntro.conf`
  - Paste the same configuration code used in the Docker/Windows steps.
- **Start:** `sudo systemctl start logstash`

---

## ✅ Verification Checklist

1.  **Elasticsearch:** `curl http://localhost:9200` returns JSON with version info.
2.  **Kibana:** Browser opens `http://localhost:5601`.
3.  **Logstash:** Port 5044 is listening (`netstat -an | grep 5044`).
