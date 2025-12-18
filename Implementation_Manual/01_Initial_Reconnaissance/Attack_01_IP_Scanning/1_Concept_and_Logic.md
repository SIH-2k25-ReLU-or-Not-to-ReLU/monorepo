# Phase 1: IP Scanning (Ping Sweep)

## Objective

The attacker wants to identify which machines are "alive" (online) on the network `192.168.1.x` without triggering heavy alarms. This is the "Knocking on Doors" phase.

## Detection Logic (Behavioral Threshold)

We cannot rely on signatures because "pinging" is a legal network operation (used by admins for troubleshooting). Instead, we use **Statistical Anomaly Detection** based on volume and diversity.

- **Normal Behavior:** A user pings 1 or 2 servers (DNS, Gateway) to check connectivity.
- **Malicious Behavior:** A user pings **many distinct** IPs in a short burst.

### The Rule Logic

> **IF** a single `source.ip` sends ICMP Echo Requests (Type 8) to **> 10 distinct** `destination.ip` addresses
> **WITHIN** 60 seconds
> **THEN** Trigger Alert: "Potential Network Ping Sweep"

## Data Source

- **Sensor:** Packetbeat
- **Protocol:** ICMP (Internet Control Message Protocol)
- **Key Fields:** `source.ip`, `destination.ip`, `network.transport` (icmp).
