from flask import Flask, request, jsonify
from datetime import datetime, timezone
import os
import json
import secrets
import hmac

app = Flask(__name__)

ENROLLMENT_KEY = os.environ["ENROLLMENT_KEY"]
ADMIN_KEY = os.environ["ADMIN_KEY"]

DB = "devices.json"


def load_devices():
    if not os.path.exists(DB):
        return {}
    with open(DB, "r") as f:
        return json.load(f)


def save_devices(devices):
    with open(DB, "w") as f:
        json.dump(devices, f, indent=4)


def authorized(token):
    return token and hmac.compare_digest(token, ADMIN_KEY)


@app.route("/enroll", methods=["POST"])
def enroll():
    data = request.json or {}

    if not hmac.compare_digest(
        data.get("enrollment_key", ""),
        ENROLLMENT_KEY
    ):
        return jsonify({"error": "No autorizado"}), 403

    device_id = secrets.token_hex(16)
    device_token = secrets.token_urlsafe(32)

    devices = load_devices()

    devices[device_id] = {
        "name": data.get("name", "Dispositivo"),
        "system": data.get("system", "Desconocido"),
        "token": device_token,
        "last_seen": datetime.now(timezone.utc).isoformat()
    }

    save_devices(devices)

    return jsonify({
        "device_id": device_id,
        "device_token": device_token
    })


@app.route("/heartbeat", methods=["POST"])
def heartbeat():
    data = request.json or {}
    device_id = data.get("device_id", "")
    token = data.get("device_token", "")

    devices = load_devices()
    device = devices.get(device_id)

    if not device or not hmac.compare_digest(
        token, device["token"]
    ):
        return jsonify({"error": "No autorizado"}), 403

    device["last_seen"] = datetime.now(
        timezone.utc
    ).isoformat()

    save_devices(devices)

    return jsonify({"status": "conectado"})


@app.route("/devices", methods=["GET"])
def list_devices():
    if not authorized(request.headers.get("X-Admin-Key")):
        return jsonify({"error": "Acceso denegado"}), 403

    devices = load_devices()

    result = []
    for device_id, device in devices.items():
        result.append({
            "id": device_id,
            "name": device["name"],
            "system": device["system"],
            "last_seen": device["last_seen"]
        })

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
