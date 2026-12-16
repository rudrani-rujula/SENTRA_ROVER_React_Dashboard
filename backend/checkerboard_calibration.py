
"""
SENTRA ROVER - Checkerboard Camera Calibration

Calibrates camera intrinsics from multiple checkerboard images.
No calibration values are invented or assumed.
"""

import cv2
import json
import numpy as np
from pathlib import Path


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BACKEND_DIR / "calibration_images"
OUTPUT_FILE = BACKEND_DIR / "checkerboard_calibration_result.json"

# Number of INNER corners, not squares.
CHECKERBOARD_COLUMNS = 9
CHECKERBOARD_ROWS = 6

# Physical side length of one checkerboard square in mm.
SQUARE_SIZE_MM = 25.0

MINIMUM_IMAGES = 10


# --------------------------------------------------
# CALIBRATION FUNCTION
# --------------------------------------------------

def calibrate_camera(
    image_dir=IMAGE_DIR,
    board_columns=CHECKERBOARD_COLUMNS,
    board_rows=CHECKERBOARD_ROWS,
    square_size_mm=SQUARE_SIZE_MM,
    minimum_images=MINIMUM_IMAGES,
):

    image_dir = Path(image_dir)

    if not image_dir.is_dir():
        return {
            "success": False,
            "error": f"Image directory not found: {image_dir}"
        }

    if board_columns < 2 or board_rows < 2:
        return {
            "success": False,
            "error": "Invalid checkerboard dimensions."
        }

    if square_size_mm <= 0:
        return {
            "success": False,
            "error": "Square size must be greater than zero."
        }

    image_paths = []

    for extension in ("*.jpg", "*.jpeg", "*.png", "*.bmp"):
        image_paths.extend(image_dir.glob(extension))

    image_paths = sorted(image_paths)

    if len(image_paths) < minimum_images:
        return {
            "success": False,
            "error": (
                f"At least {minimum_images} calibration images are required. "
                f"Found {len(image_paths)}."
            ),
            "images_found": len(image_paths)
        }

    # Real-world checkerboard coordinates.
    object_points_template = np.zeros(
        (board_rows * board_columns, 3),
        dtype=np.float32
    )

    object_points_template[:, :2] = np.mgrid[
        0:board_columns,
        0:board_rows
    ].T.reshape(-1, 2)

    object_points_template *= square_size_mm

    object_points = []
    image_points = []

    image_size = None
    successful_images = []
    rejected_images = []

    criteria = (
        cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
        30,
        0.001
    )

    pattern_size = (board_columns, board_rows)

    # --------------------------------------------------
    # READ AND VALIDATE IMAGES
    # --------------------------------------------------

    for image_path in image_paths:

        image = cv2.imread(str(image_path))

        if image is None:
            rejected_images.append({
                "file": image_path.name,
                "reason": "Could not read image."
            })
            continue

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        current_size = (gray.shape[1], gray.shape[0])

        if image_size is None:
            image_size = current_size

        elif current_size != image_size:
            rejected_images.append({
                "file": image_path.name,
                "reason": "Image resolution does not match other images."
            })
            continue

        # Detect checkerboard corners.
        if hasattr(cv2, "findChessboardCornersSB"):

            found, corners = cv2.findChessboardCornersSB(
                gray,
                pattern_size
            )

        else:

            found, corners = cv2.findChessboardCorners(
                gray,
                pattern_size,
                cv2.CALIB_CB_ADAPTIVE_THRESH
                + cv2.CALIB_CB_NORMALIZE_IMAGE
            )

            if found:
                corners = cv2.cornerSubPix(
                    gray,
                    corners,
                    (11, 11),
                    (-1, -1),
                    criteria
                )

        if not found or corners is None:
            rejected_images.append({
                "file": image_path.name,
                "reason": "Checkerboard corners not detected."
            })
            continue

        # Store consistently shaped float32 image points.
        corners = np.asarray(
            corners,
            dtype=np.float32
        ).reshape(-1, 1, 2)

        if len(corners) != board_rows * board_columns:
            rejected_images.append({
                "file": image_path.name,
                "reason": "Unexpected number of checkerboard corners."
            })
            continue

        object_points.append(object_points_template.copy())
        image_points.append(corners)

        successful_images.append(image_path.name)

    if len(successful_images) < minimum_images:
        return {
            "success": False,
            "error": (
                f"Only {len(successful_images)} usable images found. "
                f"At least {minimum_images} are required."
            ),
            "images_found": len(image_paths),
            "images_accepted": len(successful_images),
            "rejected_images": rejected_images
        }

    # --------------------------------------------------
    # CALCULATE CAMERA INTRINSICS
    # --------------------------------------------------

    rms_error, camera_matrix, distortion_coefficients, rotations, translations = (
        cv2.calibrateCamera(
            object_points,
            image_points,
            image_size,
            None,
            None
        )
    )

    # --------------------------------------------------
    # CALCULATE MEAN REPROJECTION ERROR
    # --------------------------------------------------

    total_error = 0.0

    for index in range(len(object_points)):

        projected_points, _ = cv2.projectPoints(
            object_points[index],
            rotations[index],
            translations[index],
            camera_matrix,
            distortion_coefficients
        )

        # IMPORTANT FIX:
        # Convert both arrays into matching Nx2 float32 arrays.
        observed_points = image_points[index].reshape(
            -1, 2
        ).astype(np.float32)

        projected_points = projected_points.reshape(
            -1, 2
        ).astype(np.float32)

        error = cv2.norm(
            observed_points,
            projected_points,
            cv2.NORM_L2
        ) / len(projected_points)

        total_error += error

    mean_reprojection_error = (
        total_error / len(object_points)
    )

    # --------------------------------------------------
    # BUILD CALIBRATION RESULT
    # --------------------------------------------------

    result = {
        "success": True,
        "calibration_method": "CHECKERBOARD",

        "camera_resolution": {
            "width": int(image_size[0]),
            "height": int(image_size[1])
        },

        "checkerboard": {
            "inner_columns": board_columns,
            "inner_rows": board_rows,
            "square_size_mm": square_size_mm
        },

        "camera_matrix": camera_matrix.tolist(),

        "distortion_coefficients": (
            distortion_coefficients.flatten().tolist()
        ),

        "focal_length_pixels": {
            "fx": float(camera_matrix[0, 0]),
            "fy": float(camera_matrix[1, 1])
        },

        "rms_reprojection_error": float(rms_error),
        "mean_reprojection_error": float(mean_reprojection_error),

        "images_used": len(successful_images),
        "successful_images": successful_images,
        "rejected_images": rejected_images,

        "status": "CALIBRATION_COMPUTED_PENDING_VALIDATION"
    }

    # Save computed results separately.
    # This does NOT automatically activate distance estimation.
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    return result


# --------------------------------------------------
# DIRECT TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("SENTRA ROVER - Checkerboard Calibration")
    print("-" * 45)

    result = calibrate_camera()

    if result["success"]:

        print("Calibration calculation completed.")
        print("Resolution:", result["camera_resolution"])
        print("Focal length:", result["focal_length_pixels"])
        print("RMS error:", result["rms_reprojection_error"])
        print("Mean reprojection error:", result["mean_reprojection_error"])
        print("Images used:", result["images_used"])
        print("Status:", result["status"])
        print("Saved to:", OUTPUT_FILE)

    else:

        print("Calibration not completed.")
        print("Reason:", result["error"])
