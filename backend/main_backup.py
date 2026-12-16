
from datetime import datetime
from flask import Flask, Response, jsonify, request
from flask_cors import CORS
from alcohol_simulation import alcohol_bp, sensor_data
from database.sensor_routes import sensor_bp
from camera_service import CameraService

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])

app.register_blueprint(alcohol_bp)
app.register_blueprint(sensor_bp)
camera_service = CameraService()

# Keep the existing driver API data structure.
driver_data = {
    "driver_status": "UNKNOWN",
    "eye_aspect_ratio": 0.0,
    "drowsiness": False,
    "last_updated": None,
}


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "SENTRA ROVER",
        "message": "Backend is running successfully",
        "framework": "Flask",
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ONLINE",
        "timestamp": datetime.now().isoformat(),
        "system": "SENTRA ROVER",
    })

@app.route("/api/status", methods=["GET"])
def system_status():
    camera = camera_service.get_status()
    camera_state = camera["camera_status"]

    driver_active = (
        camera_state == "RUNNING"
        or driver_data["last_updated"] is not None
    )

    return jsonify({
        "project": "SENTRA ROVER",
        "backend_status": "ONLINE",
        "camera": {
            "status": camera_state,
            "face_detected": camera["face_detected"],
            "error": camera["error"]
        },
        "driver_monitoring": {
            "status": "ACTIVE" if driver_active else "WAITING",
            "driver_status": (
                camera["driver_status"]
                if camera_state in ("RUNNING", "ERROR")
                else driver_data["driver_status"]
            )
        },
        "alcohol_sensor": {
            "mode": sensor_data.get("mode", "UNKNOWN"),
            "status": sensor_data.get("status", "UNKNOWN"),
            "reading": sensor_data.get("reading", None)
        },
        "timestamp": datetime.now().isoformat()
    }), 200

@app.route("/api/driver-status", methods=["POST"])
def update_driver_status():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    ear = data.get("eye_aspect_ratio")
    drowsiness = data.get("drowsiness")
    if (
        isinstance(ear, bool)
        or not isinstance(ear, (int, float))
        or not isinstance(drowsiness, bool)
    ):
        return jsonify({
            "error": "Valid eye_aspect_ratio and drowsiness are required"
        }), 400

    driver_data["eye_aspect_ratio"] = float(ear)
    driver_data["drowsiness"] = drowsiness
    driver_data["driver_status"] = "DROWSY" if drowsiness else "NORMAL"
    driver_data["last_updated"] = datetime.now().isoformat()
    return jsonify({"message": "Driver data received successfully", "driver": driver_data})


@app.route("/api/camera/start", methods=["POST"])
def camera_start():
    return jsonify(camera_service.start())


@app.route("/api/camera/stop", methods=["POST"])
def camera_stop():
    return jsonify(camera_service.stop())


@app.route("/api/camera/status", methods=["GET"])
def camera_status():
    return jsonify(camera_service.get_status())


@app.route("/api/camera/stream", methods=["GET"])
def camera_stream():
    status = camera_service.get_status()
    if status["camera_status"] not in ("STARTING", "RUNNING"):
        return jsonify({
            "error": "Camera is not running",
            "camera_status": status["camera_status"],
            "detail": status.get("error"),
        }), 503
    return Response(
        camera_service.mjpeg_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.route("/api/telemetry", methods=["GET"])
def telemetry():
    camera = camera_service.get_status()
    camera_is_active = camera["camera_status"] in ("STARTING", "RUNNING", "ERROR")

    if camera_is_active:
        current_driver = {
            "driver_status": camera["driver_status"],
            "eye_aspect_ratio": camera["eye_aspect_ratio"],
            "drowsiness": camera["drowsiness"],
            "distraction": camera["distraction"],
            "last_updated": camera["last_updated"],
        }
        system_status = "LIVE" if camera["camera_status"] == "RUNNING" else camera["camera_status"]
    else:
        current_driver = {
            **driver_data,
            "distraction": False,
        }
        system_status = "LIVE" if driver_data["last_updated"] else "WAITING"

    return jsonify({
        "vehicle_speed": 48,
        **current_driver,
        "alcohol_sensor": sensor_data["reading"],
        "alcohol_status": sensor_data["status"],
        "alcohol_mode": sensor_data["mode"],
        "camera_status": camera["camera_status"],
        "face_detected": camera["face_detected"],
        "camera_error": camera["error"],
        "lane_status": "CENTERED",
        "system_status": system_status,
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False, threaded=True)
