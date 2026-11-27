
import os
import json
import logging
import requests

from pathlib import Path
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth
from urllib3.exceptions import InsecureRequestWarning


# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


# Configure logging
logging.basicConfig(
    filename=LOG_DIR / "lab5.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

# Disable warnings because the sandbox uses a self-signed certificate
requests.packages.urllib3.disable_warnings(
    category=InsecureRequestWarning
)


# Cisco sandbox credentials
HOST = os.getenv("DEVICE_HOST")
USERNAME = os.getenv("DEVICE_USERNAME")
PASSWORD = os.getenv("DEVICE_PASSWORD")

if not all([HOST, USERNAME, PASSWORD]):
    raise ValueError("Missing Cisco sandbox credentials in .env")


# RESTCONF configuration
BASE_URL = f"https://{HOST}/restconf/data/"

HEADERS = {
    "Accept": "application/yang-data+json",
    "Content-Type": "application/yang-data+json"
}


# RESTCONF endpoints
ENDPOINTS = {
    "hostname": "Cisco-IOS-XE-native:native/hostname",
    "interfaces": "ietf-interfaces:interfaces"
}


def get_restconf_data(name, endpoint, session):
    """Request RESTCONF data and save the JSON response."""

    url = BASE_URL + endpoint
    filename = f"restconf_{name}.json"
    output_file = DATA_DIR / filename

    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        logging.info("RESTCONF_REQ_OK:%s", name)
        logging.info("RAW_SAVED=%s", filename)

        print(f"RESTCONF successful: {name}")
        print(f"Saved {filename}")

        return data

    except requests.exceptions.RequestException as error:
        logging.error("RESTCONF_REQ_FAIL:%s - %s", name, error)
        print(f"RESTCONF failed: {name}: {error}")

    except (ValueError, OSError) as error:
        logging.error("RESTCONF_REQ_FAIL:%s - %s", name, error)
        print(f"RESTCONF processing failed: {name}: {error}")

    return None


def main():
    """Connect to RESTCONF and request both endpoints."""

    session = requests.Session()
    session.auth = HTTPBasicAuth(USERNAME, PASSWORD)
    session.headers.update(HEADERS)
    session.verify = False

    # Check whether the RESTCONF data service responds
    try:
        response = session.get(BASE_URL, timeout=10)

        # HTTP 401/403 still confirms the server responded.
        # Other HTTP errors are logged but endpoint tests continue.
        if response.status_code in (401, 403) or response.ok:
            logging.info("CONNECT_OK: RESTCONF")
        else:
            logging.error(
                "RESTCONF base endpoint returned HTTP %s",
                response.status_code
            )

    except requests.exceptions.RequestException as error:
        logging.error("RESTCONF_REQ_FAIL:connection - %s", error)
        print(f"RESTCONF connection error: {error}")
        session.close()
        return

    successful = 0

    # Test each endpoint independently
    for name, endpoint in ENDPOINTS.items():
        if get_restconf_data(name, endpoint, session) is not None:
            successful += 1

    session.close()

    print(f"RESTCONF requests successful: {successful}/{len(ENDPOINTS)}")


if __name__ == "__main__":
    main()
