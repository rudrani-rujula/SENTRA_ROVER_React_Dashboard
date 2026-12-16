
"""
SENTRA ROVER - Camera Calibration Manager

Stores and validates camera calibration parameters.
Numeric distance estimation remains disabled until
valid calibration parameters are supplied.
"""

import json
from pathlib import Path

CALIBRATION_FILE = Path(__file__).parent / "camera_calibration.json"


def default_calibration():
    return {
        "camera_name": "Android DroidCam",
        "camera_index": 3,
        "image_width": None,
        "image_height": None,
        "focal_length_pixels": None,
        "calibrated": False,
        "calibration_method": None,
        "validation_status": "NOT_CALIBRATED"
    }


def load_calibration():
    if not CALIBRATION_FILE.exists():
        return default_calibration()

    try:
        with open(CALIBRATION_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data

    except (json.JSONDecodeError, OSError):
        return default_calibration()


def validate_calibration(data):
    required_fields = [
        "image_width",
        "image_height",
        "focal_length_pixels"
    ]

    for field in required_fields:
        value = data.get(field)

        if not isinstance(value, (int, float)) or value <= 0:
            return False, f"Invalid or missing field: {field}"

    if data["image_width"] <= 0 or data["image_height"] <= 0:
        return False, "Invalid camera resolution"

    return True, "Calibration parameters are valid"


def save_calibration(data):
    valid, message = validate_calibration(data)

    if not valid:
        return {
            "success": False,
            "error": message
        }

    calibration = default_calibration()
    calibration.update(data)

    calibration["calibrated"] = True
    calibration["validation_status"] = "VALID"
    
    try:
        with open(CALIBRATION_FILE, "w", encoding="utf-8") as file:
            json.dump(calibration, file, indent=4)

        return {
            "success": True,
            "message": "Calibration saved successfully",
            "calibration": calibration
        }

    except OSError as error:
        return {
            "success": False,
            "error": str(error)
        }


def get_calibration_status():
    calibration = load_calibration()

    valid, message = validate_calibration(calibration)

    if not calibration.get("calibrated") or not valid:
        return {
            "calibrated": False,
            "status": "NOT_CALIBRATED",
            "message": message if not valid else "Camera calibration is pending"
        }

    return {
        "calibrated": True,
        "status": "CALIBRATED",
        "message": "Calibration parameters loaded",
        "calibration": calibration
    }
