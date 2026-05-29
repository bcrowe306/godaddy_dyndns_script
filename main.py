import argparse
import json
import logging
import os
import requests
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()
raw_log_level = os.getenv("LOG_LEVEL", "INFO").upper()
log_level = getattr(logging, raw_log_level, None)
if not isinstance(log_level, int):
    raw_log_level = "INFO"
    log_level = logging.INFO

logging.basicConfig(
    level=log_level,
    format="%(asctime)s %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# This script updates a GoDaddy DNS A record with the current public IP address.
# How to use:
# 1. Install dependencies: pip install -r requirements.txt
# 2. Create a .env file with your GoDaddy API credentials and domain info:
#    API_KEY=your_api_key
#    API_SECRET=your_api_secret
#    DOMAIN=yourdomain.com
#    RECORD_NAME=subdomain (use "@" for root)
# 3. Run the script: python main.py
# 4. To generate a new .env interactively: python main.py -c


# Config class
@dataclass
class GoDaddyConfig:
    API_KEY: str
    API_SECRET: str
    DOMAIN: str
    RECORD_NAME: str
    LOG_LEVEL: str = "INFO"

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


def getConfig() -> GoDaddyConfig:
    conf: GoDaddyConfig = GoDaddyConfig(
        API_KEY=os.getenv("API_KEY", ""),
        API_SECRET=os.getenv("API_SECRET", ""),
        DOMAIN=os.getenv("DOMAIN", ""),
        RECORD_NAME=os.getenv("RECORD_NAME", "@"),
        LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
    return conf


def prompt_for_config() -> GoDaddyConfig:
    logger.info("Enter GoDaddy configuration values to generate .env")
    api_key = input("GoDaddy API_KEY: ").strip()
    api_secret = input("GoDaddy API_SECRET: ").strip()
    domain = input("GoDaddy DOMAIN: ").strip()
    record_name = input('GoDaddy RECORD_NAME (use "@" for root): ').strip() or "@"
    log_level = input('LOG_LEVEL (INFO/DEBUG/WARNING/ERROR/CRITICAL) [INFO]: ').strip().upper() or "INFO"
    if getattr(logging, log_level, None) is None:
        logger.warning(
            f"Invalid LOG_LEVEL '{log_level}' provided; falling back to INFO"
        )
        log_level = "INFO"

    return GoDaddyConfig(
        API_KEY=api_key,
        API_SECRET=api_secret,
        DOMAIN=domain,
        RECORD_NAME=record_name,
        LOG_LEVEL=log_level,
    )


def write_env_file(config: GoDaddyConfig, path: str = ".env") -> None:
    with open(path, "w", encoding="utf-8") as env_file:
        env_file.write(f"API_KEY={config.API_KEY}\n")
        env_file.write(f"API_SECRET={config.API_SECRET}\n")
        env_file.write(f"DOMAIN={config.DOMAIN}\n")
        env_file.write(f"RECORD_NAME={config.RECORD_NAME}\n")
        env_file.write(f"LOG_LEVEL={config.LOG_LEVEL}\n")
    logger.info(f"Wrote configuration to {path}")


def checkConfig(config: GoDaddyConfig) -> bool:
    if config.API_KEY == "":
        return False

    if config.API_SECRET == "":
        return False

    if config.DOMAIN == "":
        return False

    if config.RECORD_NAME == "":
        return False

    return True


def get_public_ip() -> APIResults:
    response = requests.get("https://api.ipify.org")
    if response.status_code == 200:
        return APIResults(True, response, response.text)
    else:
        return APIResults(False, response, f"Error: {response.status_code} - {response.text}")


def update_dns(new_ip: str, config: GoDaddyConfig):
    
    url = f"https://api.godaddy.com/v1/domains/{config.DOMAIN}/records/A/{config.RECORD_NAME}"

    # Headers for GoDaddy API
    headers = {
        "Authorization": f"sso-key {config.API_KEY}:{config.API_SECRET}",
        "Content-Type": "application/json",
    }
    data = [{"data": new_ip, "ttl": 600}]
    response = requests.put(url, headers=headers, data=json.dumps(data))

    if response.status_code == 200:
        logger.info(f"Successfully updated {config.RECORD_NAME}.{config.DOMAIN} to {new_ip}")
    else:
        logger.error(f"Error: {response.status_code} - {response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GoDaddy Dynamic DNS updater")
    parser.add_argument(
        "-c",
        "--configure",
        action="store_true",
        help="Prompt for GoDaddy configuration values and write them to .env",
    )
    args = parser.parse_args()

    if args.configure:
        config = prompt_for_config()
        if not checkConfig(config):
            logger.error("Invalid configuration values provided. .env was not written.")
        else:
            write_env_file(config)
        exit(0)


    # Load environment variables from .env file
    load_dotenv(override=True)
    config: GoDaddyConfig = getConfig()
    if not checkConfig(config):
        logger.error("Config Invalid: Please check environment configuration")
        exit(1)

    logger.info("Checking current public IP...")
    current_ip_result = get_public_ip()
    if current_ip_result.success:
        current_ip = current_ip_result.custom_message
        logger.info(f"Current public IP: {current_ip}")
        logger.info(f"Updating DNS record for {config.RECORD_NAME}.{config.DOMAIN}... to {current_ip}")
        update_dns(current_ip, config)
    else:
        logger.error("Unable to get public IP Address from: https://api.ipify.org")
        logger.error(current_ip_result.custom_message)
