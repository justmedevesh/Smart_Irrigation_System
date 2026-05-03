# ═══════════════════════════════════════════════════════════
#  Smart Irrigation System — Flask API Server
#  Receives sensor data from ESP32, predicts irrigation
# ═══════════════════════════════════════════════════════════

from flask import Flask, request, jsonify
import joblib
import numpy as np
import json
import os
from datetime import datetime
from pathlib import Path

# ── Setup ────────────────────────────────────────────────
app = Flask(__name__)

# Paths
ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "best_model.pkl"
SCALER_PATH = ROOT / "models" / "scaler.pkl"
LOG_FILE = ROOT / "data" / "sensor_log.json"

# Load model once at startup
print("📦 Loading model...")
model = joblib.load(str(MODEL_PATH))
print(f"✅ Model loaded: {type(model).__name__}")

# Feature order — MUST match training order
FEATURES = ["Avg_Temperature", "Avg_Humidity", "Avg_Rainfall", "Avg_Soil_Moisture"]


# ── Helper: Save reading to JSON log ─────────────────────
def save_reading(reading):
    """Append a sensor reading to the JSON log file."""
    # Load existing data
    if LOG_FILE.exists():
        with open(LOG_FILE, "r") as f:
            try:
                readings = json.load(f)
            except json.JSONDecodeError:
                readings = []
    else:
        readings = []

    # Keep only the last 100 readings to prevent file from growing too large
    readings.append(reading)
    readings = readings[-100:]

    # Save
    with open(LOG_FILE, "w") as f:
        json.dump(readings, f, indent=2)


# ═══════════════════════════════════════════════════════════
#  API ENDPOINTS
# ═══════════════════════════════════════════════════════════

# ── Health Check ─────────────────────────────────────────
@app.route("/", methods=["GET"])
def home():
    """Simple health check — confirms API is running."""
    return jsonify({
        "status": "online",
        "message": "🌾 Smart Irrigation API is running!",
        "model": type(model).__name__,
        "features": FEATURES
    })


# ── Predict Irrigation ───────────────────────────────────
@app.route("/predict", methods=["POST"])
def predict():
    """
    Receives sensor data from ESP32 and returns irrigation prediction.

    Expected JSON body:
    {
        "temperature": 25.5,
        "humidity": 65.0,
        "rainfall": 0.0,
        "soil_moisture": 20.0
    }

    Returns:
    {
        "irrigation": 1,
        "label": "YES — Irrigation Needed",
        "confidence": 87.5,
        "timestamp": "2026-04-27 01:50:00"
    }
    """
    try:
        # Step 1: Get JSON data from ESP32
        data = request.get_json()

        if data is None:
            return jsonify({"error": "No JSON data received. Send Content-Type: application/json"}), 400

        # Step 2: Extract sensor values
        temperature = float(data.get("temperature", 0))
        humidity = float(data.get("humidity", 0))
        rainfall = float(data.get("rainfall", 0))
        soil_moisture = float(data.get("soil_moisture", 0))

        # Step 3: Validate ranges (Nepal farming context)
        if not (0 <= temperature <= 50):
            return jsonify({"error": f"Temperature {temperature}°C out of range (0-50)"}), 400
        if not (0 <= humidity <= 100):
            return jsonify({"error": f"Humidity {humidity}% out of range (0-100)"}), 400
        if not (0 <= rainfall <= 200):
            return jsonify({"error": f"Rainfall {rainfall}mm out of range (0-200)"}), 400
        if not (0 <= soil_moisture <= 100):
            return jsonify({"error": f"Soil Moisture {soil_moisture}% out of range (0-100)"}), 400

        # Step 4: Build feature array in EXACT order the model expects
        features = np.array([[temperature, humidity, rainfall, soil_moisture]])

        # Step 5: Predict
        prediction = int(model.predict(features)[0])

        # Step 6: Get confidence (probability)
        try:
            proba = model.predict_proba(features)[0]
            confidence = round(float(proba[prediction]) * 100, 1)
        except Exception:
            confidence = None

        # Step 7: Build result
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        label = "YES — Irrigation Needed" if prediction == 1 else "NO — Irrigation Not Needed"

        result = {
            "irrigation": prediction,
            "label": label,
            "confidence": confidence,
            "timestamp": timestamp,
            "sensor_data": {
                "temperature": temperature,
                "humidity": humidity,
                "rainfall": rainfall,
                "soil_moisture": soil_moisture,
            }
        }

        # Step 8: Save to log file (for Streamlit to read)
        save_reading(result)

        print(f"📡 [{timestamp}] Temp={temperature}°C Hum={humidity}% Rain={rainfall}mm Soil={soil_moisture}% → {label}")

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Get Latest Readings (for Streamlit) ──────────────────
@app.route("/readings", methods=["GET"])
def get_readings():
    """Returns the latest sensor readings from the log file."""
    if LOG_FILE.exists():
        with open(LOG_FILE, "r") as f:
            try:
                readings = json.load(f)
            except json.JSONDecodeError:
                readings = []
    else:
        readings = []

    return jsonify(readings)


# ── Run Server ───────────────────────────────────────────
if __name__ == "__main__":
    print()
    print("═" * 50)
    print("  🌾 Smart Irrigation API Server")
    print("═" * 50)
    print(f"  Model   : {type(model).__name__}")
    print(f"  Features: {FEATURES}")
    print(f"  Log file: {LOG_FILE}")
    print("═" * 50)
    print()

    # Run on all interfaces so ESP32 (Wokwi) can connect
    app.run(host="0.0.0.0", port=5001, debug=True)
