
from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
import math

from database.db import get_connection

sensor_bp = Blueprint("sensor", __name__)

# Status values accepted from the sensor-processing system
VALID_STATUSES = {"NORMAL", "WARNING", "ALERT", "UNKNOWN"}


def validate_sensor_data(data):
    """Validate incoming processed sensor information."""

    if not isinstance(data, dict):
        return None, "A valid JSON object is required"

    sensor_name = data.get("sensor_name")
    sensor_value = data.get("sensor_value")
    sensor_status = data.get("sensor_status")

    if not isinstance(sensor_name, str) or not sensor_name.strip():
        return None, "sensor_name is required"

    if (
        isinstance(sensor_value, bool)
        or not isinstance(sensor_value, (int, float))
        or not math.isfinite(sensor_value)
    ):
        return None, "sensor_value must be a finite number"

    if not isinstance(sensor_status, str):
        return None, "sensor_status must be a string"

    sensor_status = sensor_status.strip().upper()

    if sensor_status not in VALID_STATUSES:
        return None, "Status must be NORMAL, WARNING, ALERT, or UNKNOWN"

    return {
        "sensor_name": sensor_name.strip().upper(),
        "sensor_value": float(sensor_value),
        "sensor_status": sensor_status,
        "recorded_at": datetime.now(timezone.utc).isoformat()
    }, None


def save_reading(reading):
    """Save a validated sensor reading into SQLite."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO sensor_readings
            (sensor_name, sensor_value, sensor_status, recorded_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                reading["sensor_name"],
                reading["sensor_value"],
                reading["sensor_status"],
                reading["recorded_at"]
            )
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def fetch_readings(sensor_name=None):
    """Retrieve recent sensor readings."""

    connection = get_connection()

    try:
        if sensor_name:
            rows = connection.execute(
                """
                SELECT id, sensor_name, sensor_value,
                       sensor_status, recorded_at
                FROM sensor_readings
                WHERE sensor_name = ?
                ORDER BY id DESC
                LIMIT 100
                """,
                (sensor_name.upper(),)
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT id, sensor_name, sensor_value,
                       sensor_status, recorded_at
                FROM sensor_readings
                ORDER BY id DESC
                LIMIT 100
                """
            ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
def save_driver_reading(reading):
    """Save a driver monitoring snapshot into SQLite."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO driver_readings
            (
                face_detected,
                eye_aspect_ratio,
                drowsiness,
                driver_status,
                distraction,
                recorded_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                int(bool(reading["face_detected"])),
                float(reading["eye_aspect_ratio"]),
                int(bool(reading["drowsiness"])),
                reading["driver_status"],
                int(bool(reading["distraction"])),
                reading["recorded_at"]
            )
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def fetch_driver_readings(limit=100):
    """Retrieve recent driver monitoring snapshots."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT id, face_detected, eye_aspect_ratio,
                   drowsiness, driver_status, distraction,
                   recorded_at
            FROM driver_readings
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

# -------------------------------------------------
# GENERIC SENSOR API
# -------------------------------------------------

@sensor_bp.route("/api/sensor/readings", methods=["POST"])
def receive_sensor_reading():

    data = request.get_json(silent=True)
    reading, error = validate_sensor_data(data)

    if error:
        return jsonify({"success": False, "error": error}), 400

    try:
        reading_id = save_reading(reading)

        return jsonify({
            "success": True,
            "message": "Sensor reading saved",
            "reading_id": reading_id,
            "reading": reading
        }), 201

    except Exception:
        return jsonify({
            "success": False,
            "error": "Database could not save the reading"
        }), 500


@sensor_bp.route("/api/sensor/readings", methods=["GET"])
def get_sensor_readings():

    sensor_name = request.args.get("sensor_name")

    try:
        readings = fetch_readings(sensor_name)

        return jsonify({
            "success": True,
            "count": len(readings),
            "readings": readings
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "error": "Could not retrieve sensor readings"
        }), 500


# -------------------------------------------------
# ALCOHOL SENSOR API (MQ-3)
# -------------------------------------------------

@sensor_bp.route("/api/alcohol/readings", methods=["POST"])
def receive_alcohol_reading():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "A valid JSON object is required"
        }), 400

    # The alcohol endpoint identifies the sensor as MQ-3.
    alcohol_data = {
        "sensor_name": "MQ-3",
        "sensor_value": data.get("sensor_value"),
        "sensor_status": data.get("sensor_status")
    }

    reading, error = validate_sensor_data(alcohol_data)

    if error:
        return jsonify({"success": False, "error": error}), 400

    try:
        reading_id = save_reading(reading)

        return jsonify({
            "success": True,
            "message": "Alcohol sensor reading saved",
            "reading_id": reading_id,
            "reading": reading
        }), 201

    except Exception:
        return jsonify({
            "success": False,
            "error": "Could not save alcohol sensor reading"
        }), 500


@sensor_bp.route("/api/alcohol/readings", methods=["GET"])
def get_alcohol_readings():

    try:
        readings = fetch_readings("MQ-3")

        return jsonify({
            "success": True,
            "count": len(readings),
            "readings": readings
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "error": "Could not retrieve alcohol readings"
        }), 500

@sensor_bp.route("/api/sensor-data", methods=["POST"])
def receive_sensor_data():

    data = request.get_json(silent=True)

    reading, error = validate_sensor_data(data)

    if error:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    try:
        reading_id = save_reading(reading)

        return jsonify({
            "success": True,
            "message": "Sensor data received and stored successfully",
            "reading_id": reading_id,
            "reading": reading
        }), 201

    except Exception:
        return jsonify({
            "success": False,
            "error": "Database could not save sensor data"
        }), 500


@sensor_bp.route("/api/sensor-data/latest", methods=["GET"])
def get_latest_sensor_data():

    try:
        readings = fetch_readings()

        if not readings:
            return jsonify({
                "success": True,
                "message": "No sensor readings found",
                "reading": None
            }), 200

        return jsonify({
            "success": True,
            "reading": readings[0]
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "error": "Could not retrieve latest sensor data"
        }), 500
    
@sensor_bp.route("/api/driver/readings", methods=["GET"])
def get_driver_readings():

    try:
        limit = request.args.get("limit", default=100, type=int)

        if limit < 1 or limit > 500:
            return jsonify({
                "success": False,
                "error": "Limit must be between 1 and 500"
            }), 400

        readings = fetch_driver_readings(limit)

        return jsonify({
            "success": True,
            "count": len(readings),
            "readings": readings
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "error": "Could not retrieve driver readings"
        }), 500

def save_warning(warning):
    """Save a warning to SQLite."""
    from datetime import datetime, timezone
    from database.db import get_connection

    connection = get_connection()

    try:
        recorded_at = warning.get("recorded_at") or datetime.now(
            timezone.utc
        ).isoformat()

        cursor = connection.execute("""
            INSERT INTO warning_history (
                warning_type,
                warning_message,
                severity,
                source,
                recorded_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            warning["warning_type"],
            warning["warning_message"],
            warning["severity"],
            warning["source"],
            recorded_at
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def fetch_warning_history(limit=100):
    """Retrieve recent warnings from SQLite."""
    from database.db import get_connection

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT *
            FROM warning_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

@sensor_bp.route("/api/warnings", methods=["POST"])
def create_warning():
    from flask import request, jsonify

    data = request.get_json(silent=True) or {}

    required = [
        "warning_type",
        "warning_message",
        "severity",
        "source"
    ]

    if any(not data.get(field) for field in required):
        return jsonify({
            "success": False,
            "error": "All warning fields are required"
        }), 400

    try:
        warning_id = save_warning(data)
        notification_id = save_notification(
        title=data["warning_type"].replace("_", " ").title(),
        message=data["warning_message"],
        severity=data["severity"],
        source=data["source"]
        )

        return jsonify({
            "success": True,
            "message": "Warning saved successfully",
            "warning_id": warning_id,
            "notification_id": notification_id
        }), 201

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)   
        }), 500


@sensor_bp.route("/api/warnings", methods=["GET"])
def get_warnings():
    from flask import request, jsonify

    try:
        limit = request.args.get("limit", default=100, type=int)

        if limit < 1 or limit > 500:
            return jsonify({
                "success": False,
                "error": "Limit must be between 1 and 500"
            }), 400

        warnings = fetch_warning_history(limit)

        return jsonify({
            "success": True,
            "count": len(warnings),
            "warnings": warnings
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500
def save_notification(title, message, severity, source):
    from datetime import datetime, timezone
    from database.db import get_connection

    connection = get_connection()
    try:
        cursor = connection.execute("""
            INSERT INTO notifications (
                title, message, severity, source, is_read, created_at
            )
            VALUES (?, ?, ?, ?, 0, ?)
        """, (
            title,
            message,
            severity,
            source,
            datetime.now(timezone.utc).isoformat()
        ))
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def fetch_notifications(limit=100):
    from database.db import get_connection

    connection = get_connection()
    try:
        rows = connection.execute("""
            SELECT * FROM notifications
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@sensor_bp.route("/api/notifications", methods=["GET"])
def get_notifications():
    from flask import request, jsonify

    limit = request.args.get("limit", default=100, type=int)
    if limit < 1 or limit > 500:
        return jsonify({
            "success": False,
            "error": "Limit must be between 1 and 500"
        }), 400

    notifications = fetch_notifications(limit)
    return jsonify({
        "success": True,
        "count": len(notifications),
        "notifications": notifications
    }), 200


@sensor_bp.route(
    "/api/notifications/<int:notification_id>/read",
    methods=["PATCH"]
)
def mark_notification_read(notification_id):
    from flask import jsonify
    from database.db import get_connection

    connection = get_connection()
    try:
        cursor = connection.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE id = ?
        """, (notification_id,))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "success": False,
                "error": "Notification not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Notification marked as read"
        }), 200
    finally:
        connection.close()

# ==========================================
# ALERT HISTORY
# ==========================================

def save_alert(alert):
    from datetime import datetime, timezone
    from database.db import get_connection

    connection = get_connection()
    try:
        recorded_at = alert.get("recorded_at") or datetime.now(
            timezone.utc
        ).isoformat()

        cursor = connection.execute("""
            INSERT INTO alert_history (
                alert_type,
                alert_message,
                severity,
                source,
                recorded_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            alert["alert_type"],
            alert["alert_message"],
            alert["severity"],
            alert["source"],
            recorded_at
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def fetch_alert_history(limit=100):
    from database.db import get_connection

    connection = get_connection()
    try:
        rows = connection.execute("""
            SELECT *
            FROM alert_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


@sensor_bp.route("/api/alerts", methods=["POST"])
def create_alert():
    from flask import request, jsonify

    data = request.get_json(silent=True) or {}

    required = [
        "alert_type",
        "alert_message",
        "severity",
        "source"
    ]

    if any(not data.get(field) for field in required):
        return jsonify({
            "success": False,
            "error": "All alert fields are required"
        }), 400

    try:
        alert_id = save_alert(data)

        return jsonify({
            "success": True,
            "message": "Alert saved successfully",
            "alert_id": alert_id
        }), 201

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@sensor_bp.route("/api/alerts", methods=["GET"])
def get_alert_history():
    from flask import request, jsonify

    limit = request.args.get("limit", default=100, type=int)

    if limit < 1 or limit > 500:
        return jsonify({
            "success": False,
            "error": "Limit must be between 1 and 500"
        }), 400

    try:
        alerts = fetch_alert_history(limit)

        return jsonify({
            "success": True,
            "count": len(alerts),
            "alerts": alerts
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500