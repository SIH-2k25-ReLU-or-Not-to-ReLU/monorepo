# Victim Machine Setup - Sysmon & Winlogbeat Configuration

Complete setup guide for configuring Windows endpoint monitoring with Sysmon and Winlogbeat to send logs to remote ELK stack.

---

## Prerequisites

- Windows 10/11 or Windows Server
- Administrator access
- Network connectivity to ELK server
- ELK server IP address (e.g., 192.168.1.100)

---

## Step 1: Install Sysmon

Sysmon provides detailed process, network, and file system monitoring.

### Download Sysmon

```powershell
# Create working directory
New-Item -ItemType Directory -Path "C:\Sysmon" -Force
cd C:\Sysmon

# Download Sysmon
Invoke-WebRequest -Uri "https://download.sysinternals.com/files/Sysmon.zip" -OutFile "Sysmon.zip"
Expand-Archive -Path "Sysmon.zip" -DestinationPath "C:\Sysmon" -Force
```

### Download Sysmon Configuration

```powershell
# Download SwiftOnSecurity configuration (recommended)
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/SwiftOnSecurity/sysmon-config/master/sysmonconfig-export.xml" -OutFile "C:\Sysmon\sysmonconfig.xml"
```

### Install Sysmon

```powershell
# Install with configuration
cd C:\Sysmon
.\sysmon64.exe -accepteula -i sysmonconfig.xml
```

### Verify Sysmon Installation

```powershell
# Check service status
Get-Service Sysmon64

# View recent Sysmon events
Get-WinEvent -LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 10
```

---

## Step 2: Install Winlogbeat

Winlogbeat ships Windows event logs to Logstash/Elasticsearch.

### Download and Extract Winlogbeat

```powershell
# Download Winlogbeat 9.2.2
$version = "9.2.2"
Invoke-WebRequest -Uri "https://artifacts.elastic.co/downloads/beats/winlogbeat/winlogbeat-$version-windows-x86_64.zip" -OutFile "C:\winlogbeat.zip"

# Extract to Elastic Beats directory
New-Item -ItemType Directory -Path "C:\Program Files\Elastic\Beats\9.2.2" -Force | Out-Null
Expand-Archive -Path "C:\winlogbeat.zip" -DestinationPath "C:\Program Files\Elastic\Beats\9.2.2" -Force
Rename-Item "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat-$version-windows-x86_64" "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"

# Clean up
Remove-Item "C:\winlogbeat.zip"
```

---

## Step 3: Configure Winlogbeat

### Edit winlogbeat.yml

```powershell
cd "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"
notepad winlogbeat.yml
```

### Complete Configuration File

Replace the contents with this configuration (update ELK_SERVER_IP):

```yaml
# Winlogbeat configuration for sending logs to remote ELK

winlogbeat.event_logs:
  - name: Application
    ignore_older: 72h

  - name: System
    ignore_older: 72h

  - name: Security
    ignore_older: 72h

  - name: Microsoft-Windows-Sysmon/Operational
    ignore_older: 72h

  - name: Windows PowerShell
    ignore_older: 72h

  - name: Microsoft-Windows-PowerShell/Operational
    ignore_older: 72h

# Add hostname and other metadata
processors:
  - add_host_metadata:
      when.not.contains.tags: forwarded
  - add_cloud_metadata: ~
  - add_docker_metadata: ~

# Output to Logstash on remote ELK server
output.logstash:
  hosts: ["192.168.1.100:5044"] # Replace with your ELK server IP

# If you want to output directly to Elasticsearch instead, comment out output.logstash and use:
# output.elasticsearch:
#   hosts: ["192.168.1.100:9200"]
#   username: "elastic"
#   password: "your_password"

# Logging configuration
logging.level: info
logging.to_files: true
logging.files:
  path: C:/ProgramData/winlogbeat/Logs
  name: winlogbeat
  keepfiles: 7
  permissions: 0644
```

---

## Step 4: Install and Start Winlogbeat Service

### Install as Windows Service

```powershell
cd "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"

# Set execution policy if needed
Set-ExecutionPolicy RemoteSigned -Scope Process -Force

# Run the installation script
PowerShell.exe -ExecutionPolicy UnRestricted -File .\install-service-winlogbeat.ps1
```

### Start Winlogbeat Service

```powershell
# Start the service
Start-Service winlogbeat

# Verify service is running
Get-Service winlogbeat

# Check service status
sc query winlogbeat
```

### Configure Service to Auto-Start

```powershell
Set-Service winlogbeat -StartupType Automatic
```

---

## Step 5: Configure Windows Firewall

Allow outbound connections to ELK server:

```powershell
# Allow outbound to Logstash port
New-NetFirewallRule -DisplayName "Winlogbeat to Logstash" -Direction Outbound -RemoteAddress "192.168.1.100" -RemotePort 5044 -Protocol TCP -Action Allow

# Test connectivity to ELK server
Test-NetConnection -ComputerName 192.168.1.100 -Port 5044
```

---

## Step 6: Verification

### Check Winlogbeat Logs

```powershell
# View Winlogbeat logs
Get-Content "C:\ProgramData\winlogbeat\Logs\winlogbeat" -Tail 50

# Monitor logs in real-time
Get-Content "C:\ProgramData\winlogbeat\Logs\winlogbeat" -Wait
```

### Test Event Generation

```powershell
# Generate test events
whoami
systeminfo
hostname
ipconfig
net user
```

### Verify on ELK Server

On your ELK server, check Kibana:

1. Open Kibana: http://ELK_SERVER_IP:5601
2. Navigate to **Discover**
3. Create index pattern: `winlogbeat-*`
4. Search for recent events from your victim machine

### Query Sysmon Events in Kibana

```
event.provider: "Microsoft-Windows-Sysmon"
host.name: "YOUR_VICTIM_HOSTNAME"
```

---

## Troubleshooting

### Winlogbeat Not Starting

```powershell
# Check for configuration errors
cd "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"
.\winlogbeat.exe test config

# Test output connection
.\winlogbeat.exe test output
```

### No Logs Appearing in ELK

```powershell
# Verify Logstash is listening on ELK server
Test-NetConnection -ComputerName 192.168.1.100 -Port 5044

# Check Windows Event Logs
Get-EventLog -LogName Application -Source winlogbeat -Newest 20

# Restart Winlogbeat
Restart-Service winlogbeat
```

### High CPU Usage

```powershell
# Reduce logging frequency by increasing ignore_older
# Edit winlogbeat.yml and change ignore_older to 168h (1 week)
```

---

## Uninstall (If Needed)

### Remove Winlogbeat

```powershell
Stop-Service winlogbeat
cd "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"
.\uninstall-service-winlogbeat.ps1
Remove-Item "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat" -Recurse -Force
```

### Remove Sysmon

```powershell
cd C:\Sysmon
.\sysmon64.exe -u force
Remove-Item "C:\Sysmon" -Recurse -Force
```

---

## Quick Setup Script

Save this as `setup_monitoring.ps1` and run as Administrator:

```powershell
# Quick setup script for Sysmon and Winlogbeat
param(
    [Parameter(Mandatory=$true)]
    [string]$ELKServerIP
)

Write-Host "Installing Sysmon..." -ForegroundColor Cyan

# Install Sysmon
New-Item -ItemType Directory -Path "C:\Sysmon" -Force | Out-Null
Invoke-WebRequest -Uri "https://download.sysinternals.com/files/Sysmon.zip" -OutFile "C:\Sysmon\Sysmon.zip"
Expand-Archive -Path "C:\Sysmon\Sysmon.zip" -DestinationPath "C:\Sysmon" -Force
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/SwiftOnSecurity/sysmon-config/master/sysmonconfig-export.xml" -OutFile "C:\Sysmon\sysmonconfig.xml"
cd C:\Sysmon
.\sysmon64.exe -accepteula -i sysmonconfig.xml

Write-Host "Installing Winlogbeat..." -ForegroundColor Cyan

# Install Winlogbeat
$version = "9.2.2"
New-Item -ItemType Directory -Path "C:\Program Files\Elastic\Beats\9.2.2" -Force | Out-Null
Invoke-WebRequest -Uri "https://artifacts.elastic.co/downloads/beats/winlogbeat/winlogbeat-$version-windows-x86_64.zip" -OutFile "C:\winlogbeat.zip"
Expand-Archive -Path "C:\winlogbeat.zip" -DestinationPath "C:\Program Files\Elastic\Beats\9.2.2" -Force
Rename-Item "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat-$version-windows-x86_64" "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"

# Configure Winlogbeat
$config = @"
winlogbeat.event_logs:
  - name: Application
  - name: System
  - name: Security
  - name: Microsoft-Windows-Sysmon/Operational
  - name: Windows PowerShell
  - name: Microsoft-Windows-PowerShell/Operational

output.logstash:
  hosts: ["${ELKServerIP}:5044"]

logging.level: info
"@

Set-Content -Path "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat\winlogbeat.yml" -Value $config

# Install and start service
cd "C:\Program Files\Elastic\Beats\9.2.2\winlogbeat"
PowerShell.exe -ExecutionPolicy UnRestricted -File .\install-service-winlogbeat.ps1
Start-Service winlogbeat

Write-Host "`nSetup complete! Logs are now being sent to $ELKServerIP" -ForegroundColor Green
Write-Host "Verify in Kibana: http://${ELKServerIP}:5601" -ForegroundColor Yellow
}
```

### Run the quick setup:

```powershell
.\setup_monitoring.ps1 -ELKServerIP "192.168.1.100"
```

---

## Network Configuration Summary

| Component     | Port | Protocol | Direction                   |
| ------------- | ---- | -------- | --------------------------- |
| Logstash      | 5044 | TCP      | Victim → ELK                |
| Elasticsearch | 9200 | TCP      | Optional direct connection  |
| Kibana        | 5601 | TCP      | For web access verification |

Make sure these ports are open on your ELK server firewall.
