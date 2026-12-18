
from datetime import datetime

from flask import Flask, Response, jsonify, request
from flask_cors import CORS

from alcohol_simulation import alcohol_bp, sensor_data
from backend.database.sensor_routes import sensor_bp
from backend.safety_reports import reports_bp

from camera_service import CameraService
from road_camera_service import RoadCameraService

from camera_calibration import (
    get_calibration_status,
    save_calibration,
)

from calibration_workflow import run_calibration_workflow

from distance_validation import (
    add_validation_sample,
    get_validation_samples,
    calculate_validation_metrics,
)


# --------------------------------------------------
# FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])

app.register_blueprint(alcohol_bp)
app.register_blueprint(sensor_bp)
app.register_blueprint(reports_bp)


# --------------------------------------------------
# CAMERA SERVICES
# --------------------------------------------------

# Camera 1: Driver monitoring
# Camera 2: Road object detection

camera_service = CameraService(camera_index=1)
road_camera_service = RoadCameraService()


driver_data = {
    "driver_status": "UNKNOWN",
    "eye_aspect_ratio": 0.0,
    "drowsiness": False,
    "last_updated": None,
}


# --------------------------------------------------
# HOME AND HEALTH
# --------------------------------------------------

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


# --------------------------------------------------
# SYSTEM STATUS
# --------------------------------------------------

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
            "error": camera["error"],
        },

        "road_camera": road_camera_service.get_status(),

        "driver_monitoring": {
            "status": "ACTIVE" if driver_active else "WAITING",

            "driver_status": (
                camera["driver_status"]
                if camera_state in ("RUNNING", "ERROR")
                else driver_data["driver_status"]
            ),
        },

        "alcohol_sensor": {
            "mode": sensor_data.get("mode", "UNKNOWN"),
            "status": sensor_data.get("status", "UNKNOWN"),
            "reading": sensor_data.get("reading", None),
        },

        "timestamp": datetime.now().isoformat(),

    }), 200


# --------------------------------------------------
# DRIVER STATUS
# --------------------------------------------------

@app.route("/api/driver-status", methods=["POST"])
def update_driver_status():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON data"
        }), 400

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

    driver_data["driver_status"] = (
        "DROWSY" if drowsiness else "NORMAL"
    )

    driver_data["last_updated"] = datetime.now().isoformat()

    return jsonify({
        "message": "Driver data received successfully",
        "driver": driver_data,
    })


# --------------------------------------------------
# CAMERA 1 - DRIVER MONITORING
# --------------------------------------------------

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

        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate"
        },
    )


# --------------------------------------------------
# CAMERA CALIBRATION
# --------------------------------------------------

@app.route("/api/camera-calibration/status", methods=["GET"])
def camera_calibration_status():

    return jsonify(get_calibration_status())


@app.route("/api/camera-calibration/configure", methods=["POST"])
def configure_camera_calibration():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "success": False,
            "error": "Invalid JSON data"
        }), 400

    # Operator confirmation is a safeguard.
    # It does not independently prove measurement accuracy.

    if data.get("measurement_confirmed") is not True:

        return jsonify({
            "success": False,
            "error": (
                "Genuine camera calibration measurements "
                "must be confirmed"
            )
        }), 400

    calibration_data = {

        "camera_name": data.get(
            "camera_name",
            "Android DroidCam"
        ),

        "camera_index": data.get("camera_index", 3),

        "image_width": data.get("image_width"),

        "image_height": data.get("image_height"),

        "focal_length_pixels": data.get(
            "focal_length_pixels"
        ),

        "calibration_method": data.get(
            "calibration_method"
        ),
    }

    if not calibration_data["calibration_method"]:

        return jsonify({
            "success": False,
            "error": "Calibration method is required"
        }), 400

    result = save_calibration(calibration_data)

    return jsonify(result), (
        200 if result["success"] else 400
    )


# --------------------------------------------------
# CHECKERBOARD CALIBRATION WORKFLOW
# --------------------------------------------------

@app.route(
    "/api/calibration-workflow/status",
    methods=["GET"]
)
def calibration_workflow_status():

    calibration = get_calibration_status()

    return jsonify({

        "calibration": calibration,

        "workflow": {

            "ready_to_run": (
                not calibration.get("calibrated", False)
            ),

            "image_directory": "backend/calibration_images",

            "minimum_accepted_images": 10,

            "required_pattern": (
                "9 x 6 inner checkerboard corners"
            ),

            "note": (
                "Real checkerboard photographs are required. "
                "Calibration calculation requires subsequent "
                "real-world validation."
            ),
        },
    })


@app.route(
    "/api/calibration-workflow/run",
    methods=["POST"]
)
def calibration_workflow_run():

    try:

        result = run_calibration_workflow()

        success = bool(result.get("success"))

        return jsonify(result), (
            200 if success else 400
        )

    except Exception as exc:

        app.logger.exception(
            "Camera calibration workflow failed"
        )

        return jsonify({

            "success": False,

            "status": "WORKFLOW_ERROR",

            "message": str(exc),

        }), 500


# --------------------------------------------------
# CAMERA 2 - ROAD OBJECT DETECTION
# --------------------------------------------------

@app.route("/api/road-camera/start", methods=["POST"])
def road_camera_start():
    return jsonify(road_camera_service.start())


@app.route("/api/road-camera/stop", methods=["POST"])
def road_camera_stop():
    return jsonify(road_camera_service.stop())


@app.route("/api/road-camera/status", methods=["GET"])
def road_camera_status():
    return jsonify(road_camera_service.get_status())


@app.route("/api/road-camera/stream", methods=["GET"])
def road_camera_stream():

    status = road_camera_service.get_status()

    if status["camera_status"] not in ("STARTING", "RUNNING"):

        return jsonify({
            "error": "Road camera is not running",
            "camera_status": status["camera_status"],
            "detail": status.get("error"),
        }), 503

    return Response(
        road_camera_service.mjpeg_frames(),

        mimetype="multipart/x-mixed-replace; boundary=frame",

        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate"
        },
    )


# --------------------------------------------------
# SYSTEM TELEMETRY
# --------------------------------------------------

@app.route("/api/telemetry", methods=["GET"])
def telemetry():

    camera = camera_service.get_status()

    camera_is_active = (
        camera["camera_status"]
        in ("STARTING", "RUNNING", "ERROR")
    )

    if camera_is_active:

        current_driver = {

            "driver_status": camera["driver_status"],

            "eye_aspect_ratio": camera["eye_aspect_ratio"],

            "drowsiness": camera["drowsiness"],

            "distraction": camera["distraction"],

            "last_updated": camera["last_updated"],
        }

        current_system_status = (
            "LIVE"
            if camera["camera_status"] == "RUNNING"
            else camera["camera_status"]
        )

    else:

        current_driver = {
            **driver_data,
            "distraction": False,
        }

        current_system_status = (
            "LIVE"
            if driver_data["last_updated"]
            else "WAITING"
        )

    road = road_camera_service.get_status()

    return jsonify({

        "vehicle_speed": 48,

        **current_driver,

        "alcohol_sensor": sensor_data["reading"],

        "alcohol_status": sensor_data["status"],

        "alcohol_mode": sensor_data["mode"],

        "camera_status": camera["camera_status"],

        "face_detected": camera["face_detected"],

        "camera_error": camera["error"],

        "road_camera_status": road["camera_status"],

        "detected_objects": road["detected_objects"],

        "object_count": road["object_count"],

        "system_status": current_system_status,
    })


# ============================================================
# DISTANCE VALIDATION API
# ============================================================

@app.route("/api/distance-validation/add", methods=["POST"])
def api_add_distance_validation():
    data = request.get_json(silent=True) or {}

    try:
        result = add_validation_sample(
            actual_distance_m=data.get("actual_distance_m"),
            estimated_distance_m=data.get("estimated_distance_m"),
            object_class=data.get("object_class", "unknown"),
            notes=data.get("notes", ""),
        )
        return jsonify(result), 201

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception as error:
        app.logger.exception("Distance validation save failed")
        return jsonify({
            "success": False,
            "message": "Could not save validation sample."
        }), 500


@app.route("/api/distance-validation/samples", methods=["GET"])
def api_get_distance_validation_samples():
    try:
        samples = get_validation_samples()

        return jsonify({
            "success": True,
            "sample_count": len(samples),
            "samples": samples
        }), 200

    except Exception:
        app.logger.exception("Could not retrieve validation samples")
        return jsonify({
            "success": False,
            "message": "Could not retrieve validation samples."
        }), 500


@app.route("/api/distance-validation/metrics", methods=["GET"])
def api_get_distance_validation_metrics():
    try:
        return jsonify(calculate_validation_metrics()), 200

    except Exception:
        app.logger.exception("Could not calculate validation metrics")
        return jsonify({
            "success": False,
            "message": "Could not calculate validation metrics."
        }), 500

# --------------------------------------------------
# START FLASK SERVER
# --------------------------------------------------

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True,

        use_reloader=False,

        threaded=True,
    )
