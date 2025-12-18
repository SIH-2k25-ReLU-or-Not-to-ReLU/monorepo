# Quick Start Guide

## Prerequisites

- Elasticsearch 7.x/8.x
- Kibana 7.x/8.x
- Beats (Filebeat, Winlogbeat, Packetbeat) configured

## Installation Steps

### 1. Import Rules

```bash
# Navigate to the APT_Rules directory
cd c:\APT_Rules

# Import all rules at once
curl -X POST "http://localhost:5601/api/detection_engine/rules/_import" \
  -H "kbn-xsrf: true" \
  -H "Content-Type: multipart/form-data" \
  --form "file=@all_rules_connectors.ndjson"
```

### 2. Verify Import

- Open Kibana: http://localhost:5601
- Navigate to: **Security → Rules**
- Verify 19 rules are imported

### 3. Enable Rules

- Select all imported rules
- Click **Bulk actions → Enable**

### 4. Configure Connectors

Update these fields in connector files before import:

- Email addresses
- Webhook URLs
- API tokens

## Quick Commands

### Check Rule Status

```bash
curl -X GET "http://localhost:5601/api/detection_engine/rules/_find" \
  -H "kbn-xsrf: true"
```

### View Alerts

Navigate to: **Kibana → Security → Alerts**

### Export Rules

```bash
curl -X POST "http://localhost:5601/api/detection_engine/rules/_export" \
  -H "kbn-xsrf: true" \
  --output exported_rules.ndjson
```

## Troubleshooting

### Rules Not Triggering?

1. Check data ingestion: `GET _cat/indices/winlogbeat-*`
2. Verify rule syntax in Kibana UI
3. Check rule execution logs

### High False Positives?

1. Adjust risk scores in rule files
2. Add exclusions for legitimate processes
3. Tune threshold values

## Support

See README.md for complete documentation.
