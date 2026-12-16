
"""
SENTRA ROVER - Calibration Image Quality Checker

Checks image readability, resolution, blur and
checkerboard visibility before camera calibration.
"""

import cv2
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BACKEND_DIR / "calibration_images"

CHECKERBOARD_COLUMNS = 9
CHECKERBOARD_ROWS = 6

MIN_IMAGE_WIDTH = 640
MIN_IMAGE_HEIGHT = 480
MIN_SHARPNESS_SCORE = 50.0


def check_calibration_image(image_path):
    image_path = Path(image_path)

    if not image_path.exists():
        return {
            "success": False,
            "error": "Image file does not exist."
        }

    image = cv2.imread(str(image_path))

    if image is None:
        return {
            "success": False,
            "error": "Image could not be read."
        }

    height, width = image.shape[:2]

    if width < MIN_IMAGE_WIDTH or height < MIN_IMAGE_HEIGHT:
        return {
            "success": False,
            "error": "Image resolution is too low.",
            "resolution": [width, height]
        }

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Measure image sharpness.
    sharpness = cv2.Laplacian(
        gray, cv2.CV_64F
    ).var()

    if sharpness < MIN_SHARPNESS_SCORE:
        return {
            "success": False,
            "error": "Image appears too blurry.",
            "sharpness_score": round(sharpness, 2)
        }

    pattern_size = (
        CHECKERBOARD_COLUMNS,
        CHECKERBOARD_ROWS
    )

    if hasattr(cv2, "findChessboardCornersSB"):
        found, corners = cv2.findChessboardCornersSB(
            gray, pattern_size
        )
    else:
        found, corners = cv2.findChessboardCorners(
            gray,
            pattern_size,
            cv2.CALIB_CB_ADAPTIVE_THRESH
            + cv2.CALIB_CB_NORMALIZE_IMAGE
        )

    if not found:
        return {
            "success": False,
            "error": "Checkerboard pattern not detected."
        }

    return {
        "success": True,
        "message": "Image passed quality checks.",
        "filename": image_path.name,
        "resolution": [width, height],
        "sharpness_score": round(sharpness, 2),
        "checkerboard_detected": True
    }


def check_all_images():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    image_paths = []

    for extension in ("*.jpg", "*.jpeg", "*.png", "*.bmp"):
        image_paths.extend(IMAGE_DIR.glob(extension))

    results = []

    for image_path in sorted(image_paths):
        result = check_calibration_image(image_path)
        results.append(result)

    accepted = sum(
        1 for result in results if result["success"]
    )

    return {
        "images_found": len(results),
        "images_accepted": accepted,
        "images_rejected": len(results) - accepted,
        "results": results
    }


if __name__ == "__main__":
    print("SENTRA ROVER - Image Quality Checker")
    print("-" * 45)

    report = check_all_images()

    print("Images found:", report["images_found"])
    print("Accepted:", report["images_accepted"])
    print("Rejected:", report["images_rejected"])

    if report["images_found"] == 0:
        print("No calibration photographs available yet.")

    for result in report["results"]:
        print(result)
