import json
from datetime import datetime
from flask_cors import CORS
from flask import Flask, request, jsonify

import requests

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Emergency Backend with API is running"

@app.route("/emergency", methods=["POST"])
def emergency():
    data = request.json

    emergency_type = data.get("type")
    latitude = data.get("latitude")
    longitude = data.get("longitude")

    address = "Address not available"

    if latitude and longitude:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {"lat": latitude, "lon": longitude, "format": "json"}
        headers = {"User-Agent": "Emergency-App"}

        try:
            r = requests.get(url, params=params, headers=headers, timeout=5)
            if r.status_code == 200:
                address = r.json().get("display_name", address)
        except:
            pass

    priority = "LOW"
    if emergency_type == "Medical":
        priority = "HIGH"
    elif emergency_type == "Fire":
        priority = "MEDIUM"

    log = {
        "type": emergency_type,
        "priority": priority,
        "latitude": latitude,
        "longitude": longitude,
        "address": address,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    try:
        with open("emergency_logs.json", "r") as f:
            logs = json.load(f)
    except:
        logs = []

    logs.append(log)

    with open("emergency_logs.json", "w") as f:
        json.dump(logs, f, indent=2)

    return jsonify(log)
from flask import jsonify
import os

@app.route("/api/logs", methods=["GET"])
def get_logs():
    if not os.path.exists("emergency_logs.json"):
        return jsonify([])

    with open("emergency_logs.json", "r") as file:
        data = json.load(file)

    return jsonify(data)



if __name__ == "__main__":
    app.run(debug=True)
