import requests

# --- Configuration ---
TARGET_IP = "TARGET_IP_HERE"  # Replace with actual target IP
TARGET_PORT = 80
BASE_URL = f"http://{TARGET_IP}:{TARGET_PORT}/"

# Signature of a known web vulnerability scanner (e.g., Nikto)
# This string will be logged by the web server and captured by the Beat.
SCANNER_USER_AGENT = "Nikto/2.1.6"

headers = {
    'User-Agent': SCANNER_USER_AGENT,
}
# ---------------------

print(
    f"Starting Signature Scan simulation against {BASE_URL} with User-Agent: {SCANNER_USER_AGENT}")

try:
    # Send a request to a benign page (index.html)
    response = requests.get(BASE_URL + "index.html",
                            headers=headers, timeout=5)
    print(f"Request sent. Status: {response.status_code}")
except requests.exceptions.RequestException as e:
    print(f"ERROR: Failed to connect to the web server. {e}")
    print("Check TARGET_IP/PORT and ensure a web service is running.")

print("\nSignature Scan simulation complete. Check Kibana for the alert!")
