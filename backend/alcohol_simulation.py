
from flask import Blueprint, jsonify, request
from datetime import datetime, timezone

from database.sensor_routes import save_reading

alcohol_bp = Blueprint("alcohol", __name__)

# Simulation configuration
SIMULATION_MODE = True
ALCOHOL_THRESHOLD = 30

# Initial virtual sensor reading
sensor_data = {
    "mode": "SIMULATION",
    "sensor": "MQ-3",
    "reading": 0,
    "unit": "simulated_scale",
    "status": "NO_SIMULATED_DETECTION",
    "message": "Virtual sensor initialized"
}


@alcohol_bp.route("/api/alcohol/status", methods=["GET"])
def alcohol_status():
    return jsonify(sensor_data)


@alcohol_bp.route("/api/alcohol/simulate", methods=["POST"])
def simulate_alcohol():

    if not SIMULATION_MODE:
        return jsonify({
            "error": "Simulation mode is disabled"
        }), 403

    data = request.get_json(silent=True) or {}

    try:
        reading = float(data.get("reading"))
    except (TypeError, ValueError):
        return jsonify({
            "error": "Please provide a valid numeric reading"
        }), 400

    if not 0 <= reading <= 100:
        return jsonify({
            "error": "Reading must be between 0 and 100"
        }), 400

    if reading < ALCOHOL_THRESHOLD:
        status = "NO_SIMULATED_DETECTION"
        message = "No simulated alcohol detection"
        database_status = "NORMAL"

    elif reading < 60:
        status = "SIMULATED_ALCOHOL_DETECTED"
        message = "Simulated alcohol detection"
        database_status = "WARNING"

    else:
        status = "HIGH_SIMULATED_READING"
        message = "High simulated alcohol reading"
        database_status = "ALERT"

    sensor_data.update({
        "reading": reading,
        "status": status,
        "message": message
    })

    try:
        reading_id = save_reading({
            "sensor_name": "MQ-3",
            "sensor_value": reading,
            "sensor_status": database_status,
            "recorded_at": datetime.now(timezone.utc).isoformat()
        })
    except Exception:
        return jsonify({
            **sensor_data,
            "success": False,
            "error": "Simulation updated, but database storage failed"
        }), 500

    return jsonify({
        **sensor_data,
        "success": True,
        "reading_id": reading_id,
        "database_status": database_status
    }), 200
