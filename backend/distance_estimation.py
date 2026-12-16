
"""
SENTRA ROVER - Experimental Object Distance Estimation

This module provides a preliminary monocular distance estimate
using a known real-world object width and its bounding-box width.

IMPORTANT:
- Estimates are experimental, not safety-grade measurements.
- Accuracy depends on the actual object's dimensions and camera calibration.
- Do not use these estimates for collision warnings or driving decisions.
"""

KNOWN_OBJECT_WIDTHS_METERS = {
    "car": 1.8,
    "bus": 2.5,
    "truck": 2.5,
    "motorcycle": 0.8,
    "bicycle": 0.6,
    "person": 0.45,
}


def estimate_distance(
    object_name,
    bounding_box_width_pixels,
    focal_length_pixels,
):
    """
    Estimate distance using:
        distance = (known object width * focal length) / pixel width

    Returns an experimental estimate in meters.
    """

    object_name = str(object_name).lower().strip()

    if object_name not in KNOWN_OBJECT_WIDTHS_METERS:
        return {
            "success": False,
            "error": f"Unsupported object: {object_name}",
        }

    if bounding_box_width_pixels <= 0:
        return {
            "success": False,
            "error": "Bounding-box width must be greater than zero.",
        }

    if focal_length_pixels <= 0:
        return {
            "success": False,
            "error": "Focal length must be greater than zero.",
        }

    known_width = KNOWN_OBJECT_WIDTHS_METERS[object_name]

    distance_meters = (
        known_width * focal_length_pixels
    ) / bounding_box_width_pixels

    return {
        "success": True,
        "object": object_name,
        "estimated_distance_meters": round(distance_meters, 2),
        "method": "MONOCULAR_KNOWN_WIDTH",
        "measurement_status": "EXPERIMENTAL",
    }
