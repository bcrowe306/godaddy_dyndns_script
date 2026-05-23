import requests
import json
import os
from dotenv import load_dotenv

# This script updates a GoDaddy DNS A record with the current public IP address.
# How to use:
# 1. Install dependencies: pip install -r requirements.txt
# 2. Create a .env file with your GoDaddy API credentials and domain info:
#    API_KEY=your_api_key
#    API_SECRET=your_api_secret
#    DOMAIN=yourdomain.com
#    RECORD_NAME=subdomain (use "@" for root)
# 3. Run the script: python main.py

# Note: For security, do not hardcode API credentials in the script. Use environment variables or a .env file as shown above.


# Load environment variables from .env file
load_dotenv()

# Configuration - should be set with environment variables or provided by file on system for security in production
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
DOMAIN = os.getenv("DOMAIN")
RECORD_NAME = os.getenv("RECORD_NAME", "@")  # Use "@" for root or "subdomain" for ://yourdomain.com

class APIResults:
    def __init__(self, success: bool, response: requests.Response, custom_message: str):
        self.success: bool = success
        self.response: requests.Response = response
        self.custom_message: str = custom_message

# Headers for GoDaddy API
headers = {
    "Authorization": f"sso-key {API_KEY}:{API_SECRET}",
    "Content-Type": "application/json",
}


def get_public_ip() -> APIResults:
    response = requests.get("https://api.ipify.org")
    if response.status_code == 200:
        return APIResults(True, response, response.text)
    else:
        return APIResults(False, response, f"Error: {response.status_code} - {response.text}")


def update_dns(new_ip):
    url = f"https://api.godaddy.com/v1/domains/{DOMAIN}/records/A/{RECORD_NAME}"
    data = [{"data": new_ip, "ttl": 600}]
    response = requests.put(url, headers=headers, data=json.dumps(data))

    if response.status_code == 200:
        print(f"Successfully updated {RECORD_NAME}.{DOMAIN} to {new_ip}")
    else:
        print(f"Error: {response.status_code} - {response.text}")


if __name__ == "__main__":
    print("Checking current public IP...")
    current_ip_result = get_public_ip()
    if current_ip_result.success:
        current_ip = current_ip_result.custom_message
        print(f"Current public IP: {current_ip}")
        print(f"Updating DNS record for {RECORD_NAME}.{DOMAIN}... to {current_ip}")
        update_dns(current_ip)
