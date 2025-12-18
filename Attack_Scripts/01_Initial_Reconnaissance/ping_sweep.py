import os
import time
from datetime import datetime

# --- Configuration ---
TARGET_IP = "TARGET_IP_ADDRESS_HERE"  # Replace with the actual IP address
# Time to wait between each ping (seconds)
DELAY_SECONDS = 4
# Number of times to ping
PING_COUNT = 20
# ---------------------

print(f"Starting focused ping test on {TARGET_IP}...")

# Loop to ping the single IP multiple times
for i in range(PING_COUNT):
    # Ping once (-c 1) with a 1-second timeout (-W 1)
    command = f"ping -c 1 -W 1 {TARGET_IP}"

    # Execute the command in the operating system shell
    # os.system will print the output directly to your terminal
    os.system(command)

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Pinged {TARGET_IP}. ({i + 1}/{PING_COUNT})")
    time.sleep(DELAY_SECONDS)

print("\nFocused Ping Test complete.")
