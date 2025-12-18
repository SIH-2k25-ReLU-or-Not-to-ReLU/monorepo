# APT Detection Rules for ELK Stack

## Smart India Hackathon 2025

![Security](https://img.shields.io/badge/Security-APT%20Detection-red)
![ELK](https://img.shields.io/badge/Platform-ELK%20Stack-blue)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Rule Categories](#rule-categories)
- [Installation](#installation)
- [Usage](#usage)
- [Rule Details](#rule-details)
- [Connectors](#connectors)
- [MITRE ATT&CK Mapping](#mitre-attck-mapping)
- [Testing](#testing)
- [Contributing](#contributing)
- [Team](#team)

---

## 🎯 Overview

This project contains a comprehensive set of **Advanced Persistent Threat (APT) detection rules** developed for the **Smart India Hackathon 2025**. The rules are designed to work with the **Elastic Stack (ELK)** and provide real-time detection capabilities for various threat actor behaviors, focusing on **APT36** and other sophisticated attack patterns.

### Key Features

- ✅ **19 Detection Rules** covering the complete attack lifecycle
- ✅ **16 Alert Connectors** for automated incident response
- ✅ **MITRE ATT&CK Framework** aligned
- ✅ **Multi-stage threat detection** from initial access to exfiltration
- ✅ **Dynamic and static connectors** for flexible alerting
- ✅ **Production-ready** NDJSON format

---

## 📁 Project Structure

```
APT_Rules/
├── README.md                          # This file
├── all_rules_connectors.ndjson       # Complete ruleset (all rules + connectors)
├── rules/                            # Detection rules organized by category
│   ├── privilege_escalation_rules.ndjson
│   ├── reconnaissance_rules.ndjson
│   ├── apt_threat_group_rules.ndjson
│   ├── exfiltration_rules.ndjson
│   ├── persistence_rules.ndjson
│   ├── initial_access_rules.ndjson
│   └── defense_evasion_rules.ndjson
└── connectors/                       # Alert connectors
    ├── action_connectors.ndjson
    ├── specialized_connectors.ndjson
    └── dynamic_connectors.ndjson
```

---

## 🔍 Rule Categories

### 1. **Privilege Escalation** (3 rules)

Detects attempts to gain elevated permissions through various techniques:

- UAC bypass mechanisms
- Token manipulation
- Suspicious service creation

### 2. **Reconnaissance** (9 rules)

Identifies adversary activities to gather information:

- Network scanning (vertical port scanning)
- ICMP reconnaissance
- System enumeration
- Vulnerability scanning tools
- Active Directory enumeration

### 3. **APT Threat Groups** (2 rules)

Specialized detection for known APT groups:

- **APT36 (Transparent Tribe)** - Malware delivery and C2 communication
- Custom malware families (Crimson, Peppy)

### 4. **Data Exfiltration** (2 rules)

Monitors data theft activities:

- Large volume data transfers
- HTTP/HTTPS exfiltration
- Unusual outbound traffic patterns

### 5. **Persistence** (1 rule)

Detects mechanisms to maintain access:

- Registry run keys
- Scheduled tasks
- Startup folder modifications

### 6. **Initial Access** (1 rule)

Identifies entry point techniques:

- Spear phishing with malicious attachments
- Suspicious email patterns

### 7. **Defense Evasion** (1 rule)

Monitors attempts to avoid detection:

- Log tampering
- Event log clearing
- Syslog manipulation

---

## 🚀 Installation

### Prerequisites

- Elasticsearch 7.x or 8.x
- Kibana 7.x or 8.x
- Appropriate data sources (Beats, Logstash, etc.)

### Step 1: Import Rules

#### Option A: Import All Rules at Once

```bash
curl -X POST "localhost:5601/api/detection_engine/rules/_import" \
  -H "kbn-xsrf: true" \
  -H "Content-Type: multipart/form-data" \
  --form "file=@all_rules_connectors.ndjson"
```

#### Option B: Import by Category

```bash
# Import specific rule categories
curl -X POST "localhost:5601/api/detection_engine/rules/_import" \
  -H "kbn-xsrf: true" \
  --form "file=@rules/privilege_escalation_rules.ndjson"
```

### Step 2: Configure Connectors

```bash
# Import connectors
curl -X POST "localhost:5601/api/actions/connector" \
  -H "kbn-xsrf: true" \
  -H "Content-Type: application/json" \
  -d @connectors/action_connectors.ndjson
```

### Step 3: Enable Rules

Navigate to **Kibana → Security → Rules** and enable the imported rules.

---

## 💡 Usage

### Viewing Alerts

1. Navigate to **Kibana → Security → Alerts**
2. Filter by severity: `Critical`, `High`, `Medium`, `Low`
3. Filter by tag: `APT36`, `Reconnaissance`, `Exfiltration`, etc.

### Creating Indices

The rules automatically create the following indices:

- `apt-detection-alerts`
- `security-alerts`
- `vulnerability-scan-alerts`
- `recon-alerts`
- `persistence-alerts`
- `icmp-alerts`

### Customizing Rules

Edit the NDJSON files to adjust:

- Risk scores
- Severity levels
- Query conditions
- Time windows

---

## 📊 Rule Details

### High-Priority Rules (Critical Severity)

#### 1. **APT36 Detection**

```json
Risk Score: 90-95
MITRE: T1566 (Phishing), T1071 (Application Layer Protocol)
Description: Detects APT36 malware and C2 communication patterns
```

#### 2. **Data Exfiltration**

```json
Risk Score: 90
MITRE: T1041 (Exfiltration Over C2 Channel)
Description: Monitors large outbound data transfers to external IPs
```

#### 3. **HTTP Exfiltration**

```json
Risk Score: 85
MITRE: T1048.003 (Exfiltration Over Unencrypted/Obfuscated Non-C2 Protocol)
Description: Detects data theft via HTTP/HTTPS POST requests
```

### Detection Logic Examples

#### Port Scanning Detection

```
Query: event.category:network AND destination.ip:*
       | stats dc(destination.port) as port_count by source.ip
       | where port_count > 20
```

#### Privilege Escalation Detection

```
Query: event.code:4688 AND process.command_line:(*eventvwr.exe* OR *fodhelper.exe*)
       AND NOT user.name:SYSTEM
```

---

## 🔗 Connectors

### Action Connectors (7 connectors)

- Index-based alerting to dedicated indices
- Server log integration
- Default routing for various alert types

### Specialized Connectors (4 connectors)

- **HTTP Exfiltration Connector**: Webhook to SIEM
- **Spear Phishing Connector**: Email notifications
- **Privilege Escalation Connector**: Dedicated webhook
- **Reconnaissance Connector**: API integration with security platforms

### Dynamic Connectors (5 connectors)

- Rule name-based routing
- Process image path-based alerting
- User-based tracking
- Flexible email notifications

---

## 🎯 MITRE ATT&CK Mapping

| Tactic                   | Technique ID        | Coverage                                |
| ------------------------ | ------------------- | --------------------------------------- |
| **Initial Access**       | T1566.001           | Spear Phishing                          |
| **Execution**            | T1059               | Command Execution                       |
| **Persistence**          | T1547, T1053        | Registry Run Keys, Scheduled Tasks      |
| **Privilege Escalation** | T1548.002, T1068    | UAC Bypass, Exploitation                |
| **Defense Evasion**      | T1070               | Log Clearing                            |
| **Discovery**            | T1087, T1590, T1592 | Account/Network/Vulnerability Discovery |
| **Lateral Movement**     | T1021               | Remote Services                         |
| **Collection**           | T1005               | Data from Local System                  |
| **Exfiltration**         | T1041, T1048.003    | C2 Channel, Non-C2 Protocol             |
| **Command & Control**    | T1071               | Application Layer Protocol              |

---

## 🧪 Testing

### Test with Sample Data

```bash
# Generate test events for reconnaissance
curl -X POST "localhost:9200/winlogbeat-*/_doc" \
  -H "Content-Type: application/json" \
  -d '{
    "event": {"category": "process"},
    "process": {"name": "whoami.exe", "args": "localgroup"}
  }'
```

### Validate Rules

```bash
# Check rule status
curl -X GET "localhost:5601/api/detection_engine/rules" \
  -H "kbn-xsrf: true"
```

### Review Alerts

Navigate to **Security → Alerts** and verify rule triggers.

---

## 🛡️ Detection Capabilities

### APT36 Specific Detections

- ✅ Crimson RAT malware detection
- ✅ Dynamic DNS C2 communication
- ✅ Suspicious blog platform usage for C2
- ✅ File-based indicators (SCR, VBS extensions)

### Network Threat Detection

- ✅ Vertical/horizontal port scanning
- ✅ ICMP sweep detection
- ✅ Unusual protocol usage
- ✅ High-volume data transfers

### Host-Based Detection

- ✅ Process injection attempts
- ✅ Registry modification monitoring
- ✅ Service manipulation
- ✅ Log tampering detection

---

## 🔧 Configuration Tips

### Tuning False Positives

1. **Whitelist legitimate IPs**: Add trusted destinations to exclusion lists
2. **Adjust thresholds**: Modify port count, byte count, or time windows
3. **Process exclusions**: Add legitimate administrative tools to exclusions

### Performance Optimization

- Use index patterns efficiently
- Implement time-based filtering
- Aggregate similar rules where possible
- Archive old alerts regularly

---

## 📈 Metrics & Monitoring

### Key Performance Indicators

- **Rule Effectiveness**: Alert-to-Incident ratio
- **False Positive Rate**: < 5% target
- **Mean Time to Detect (MTTD)**: < 5 minutes
- **Mean Time to Respond (MTTR)**: < 30 minutes

### Monitoring Dashboards

Create visualizations for:

- Alerts by severity over time
- Top triggered rules
- MITRE ATT&CK heatmap
- Alert response times

---

## 🤝 Contributing

We welcome contributions! To add new rules:

1. Follow the NDJSON format
2. Include comprehensive descriptions
3. Map to MITRE ATT&CK framework
4. Test thoroughly before submission
5. Update this README with new rules

---

## 👥 Team

**SIH 2025 Team**

- Project: APT Detection & Response System
- Institution: [Your Institution]
- Hackathon: Smart India Hackathon 2025
- Category: Cybersecurity

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🔗 References

- [Elastic Security Documentation](https://www.elastic.co/guide/en/security/current/index.html)
- [MITRE ATT&CK Framework](https://attack.mitre.org/)
- [APT36 Threat Profile](https://attack.mitre.org/groups/G0099/)
- [Detection Engineering Best Practices](https://www.elastic.co/guide/en/security/current/detection-engine-overview.html)

---

## 📞 Support

For questions or issues:

- Open an issue on GitHub
- Contact: [Your Email]
- Documentation: See individual rule files for detailed queries

---

## 🎓 Learning Resources

### For Beginners

- [Elastic Security Getting Started](https://www.elastic.co/guide/en/security/current/index.html)
- [KQL Query Language](https://www.elastic.co/guide/en/kibana/current/kuery-query.html)
- [Detection Engineering 101](https://www.elastic.co/security-labs)

### Advanced Topics

- Custom rule development
- Threat hunting with ELK
- SIEM architecture best practices
- Incident response automation

---

## 🚨 Important Notes

⚠️ **Before Deployment**:

1. Update connector URLs with your actual SIEM endpoints
2. Configure email addresses for notifications
3. Adjust risk scores based on your environment
4. Test rules in a non-production environment first
5. Ensure proper data ingestion from Beats/agents

⚠️ **Security Considerations**:

- Protect API tokens and credentials
- Use TLS for all webhook communications
- Implement rate limiting on connectors
- Regularly update rule patterns for new threats

---

## 📊 Statistics

- **Total Rules**: 19
- **Total Connectors**: 16
- **Critical Rules**: 3
- **High Severity Rules**: 11
- **Medium Severity Rules**: 5
- **MITRE Techniques Covered**: 15+
- **Detection Categories**: 7

---

**Last Updated**: December 2025  
**Version**: 1.0.0  
**Status**: Production Ready ✅

---

### 🌟 Acknowledgments

Special thanks to:

- Smart India Hackathon 2025 organizers
- Elastic Security community
- MITRE ATT&CK framework contributors
- Open-source security research community

---

**Built with ❤️ for Smart India Hackathon 2025**
