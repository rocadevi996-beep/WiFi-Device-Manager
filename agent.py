import requests
import platform
import socket
import os
import json
import time

SERVER = os.getenv(
    "WIFI_MANAGER_SERVER",
    "http://127.0.0.1:5000"
)

ENROLLMENT_KEY = os.environ["ENROLLMENT_KEY"]
CONFIG = "device_config.json"


def register():
    response = requests.post(
        SERVER + "/enroll",
        json={
            "enrollment_key": ENROLLMENT_KEY,
            "name": socket.gethostname(),
            "system": platform.system()
        },
        timeout=10
    )

    response.raise_for_status()
    credentials = response.json()

    with open(CONFIG, "w") as f:
        json.dump(credentials, f)

    return credentials


def main():
    if os.path.exists(CONFIG):
        with open(CONFIG) as f:
            credentials = json.load(f)
    else:
        credentials = register()

    while True:
        try:
            response = requests.post(
                SERVER + "/heartbeat",
                json={
                    "device_id": credentials["device_id"],
                    "device_token": credentials["device_token"]
                },
                timeout=10
            )

            print(response.json())

        except requests.RequestException as error:
            print("Error de conexión:", error)

        time.sleep(30)


if __name__ == "__main__":
    main()
