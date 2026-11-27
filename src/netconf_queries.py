import os
from ncclient import manager
from dotenv import load_dotenv

load_dotenv()

HOST = os.getenv("DEVICE_HOST")
USERNAME = os.getenv("DEVICE_USERNAME")
PASSWORD = os.getenv("DEVICE_PASSWORD")

os.makedirs("data", exist_ok=True)
os.makedirs("logs", exist_ok=True)


def log(message):
    with open("logs/lab5.log", "a") as file:
        file.write(message + "\n")


def main():
    if not HOST or not USERNAME or not PASSWORD:
        print("Missing Cisco credentials in .env")
        return

    try:
        with manager.connect(
            host=HOST,
            port=830,
            username=USERNAME,
            password=PASSWORD,
            hostkey_verify=False,
            timeout=10
        ) as connection:

            log("CONNECT_OK: NETCONF")
            print("NETCONF connected!")

            operations = {
                "device_data": connection.get,
                "running_config": lambda: connection.get_config(
                    source="running"
                )
            }

            for name, operation in operations.items():
                try:
                    response = operation()
                    filename = f"netconf_{name}.xml"

                    with open(f"data/{filename}", "w") as file:
                        file.write(response.xml)

                    log(f"NETCONF_RPC_OK:{name}")
                    log(f"RAW_SAVED={filename}")
                    print(f"Saved {filename}")

                except Exception as error:
                    log(f"NETCONF_RPC_FAIL:{name}")
                    print(f"{name} failed: {error}")

    except Exception as error:
        log("NETCONF_CONNECT_FAIL")
        print(f"NETCONF connection error: {error}")


if __name__ == "__main__":
    main()