
"""
SENTRA ROVER - Camera Calibration Workflow Manager

Coordinates:
1. Calibration image quality checking.
2. Checkerboard camera calibration.
3. Calibration quality validation.
4. Saving validated calibration parameters.

Calibration is never activated if validation fails.
"""

from calibration_image_checker import check_all_images
from checkerboard_calibration import calibrate_camera
from camera_calibration import save_calibration


# Maximum permitted RMS reprojection error, in pixels.
# This is a preliminary software threshold, not proof of accuracy.
MAX_RMS_ERROR = 1.0

MINIMUM_ACCEPTED_IMAGES = 10


def run_calibration_workflow():

    print("\nSENTRA ROVER - Calibration Workflow")
    print("=" * 45)

    # STEP 1: Check calibration photographs.
    print("\nStep 1: Checking calibration images...")

    image_report = check_all_images()

    print("Images found:", image_report["images_found"])
    print("Images accepted:", image_report["images_accepted"])
    print("Images rejected:", image_report["images_rejected"])

    if image_report["images_found"] < MINIMUM_ACCEPTED_IMAGES:
        return {
            "success": False,
            "status": "INSUFFICIENT_IMAGES",
            "message": "At least 10 calibration images are required."
        }

    if image_report["images_accepted"] != image_report["images_found"]:
        return {
            "success": False,
            "status": "IMAGE_QUALITY_FAILED",
            "message": "Some images failed quality checks.",
            "image_report": image_report
        }

    # STEP 2: Calculate camera parameters.
    print("\nStep 2: Running checkerboard calibration...")

    calibration_result = calibrate_camera()

    if not calibration_result.get("success"):
        return {
            "success": False,
            "status": "CALIBRATION_FAILED",
            "message": calibration_result.get("error")
        }

    # STEP 3: Validate reprojection error.
    print("\nStep 3: Validating calibration quality...")

    rms_error = calibration_result.get("rms_reprojection_error")

    if rms_error is None or rms_error > MAX_RMS_ERROR:
        return {
            "success": False,
            "status": "VALIDATION_FAILED",
            "message": "Calibration RMS error exceeds the permitted threshold.",
            "rms_reprojection_error": rms_error,
            "maximum_allowed_error": MAX_RMS_ERROR
        }

    resolution = calibration_result["camera_resolution"]
    focal_lengths = calibration_result["focal_length_pixels"]

    # STEP 4: Save the validated calibration.
    print("\nStep 4: Saving calibration parameters...")

    calibration_data = {
        "camera_name": "Android DroidCam",
        "camera_index": 3,
        "image_width": resolution["width"],
        "image_height": resolution["height"],
        "focal_length_pixels": focal_lengths["fx"],
        "camera_matrix": calibration_result["camera_matrix"],
        "distortion_coefficients": (
            calibration_result["distortion_coefficients"]
        ),
        "calibration_method": "CHECKERBOARD",
        "rms_reprojection_error": rms_error
    }

    save_result = save_calibration(calibration_data)

    if not save_result.get("success"):
        return {
            "success": False,
            "status": "SAVE_FAILED",
            "message": save_result.get("error")
        }

    print("\nCalibration workflow completed.")

    return {
        "success": True,
        "status": "CALIBRATED_PENDING_REAL_WORLD_VALIDATION",
        "message": "Calibration parameters saved.",
        "resolution": resolution,
        "focal_length_pixels": focal_lengths,
        "rms_reprojection_error": rms_error,
        "images_used": calibration_result["images_used"]
    }


if __name__ == "__main__":

    result = run_calibration_workflow()

    print("\nFINAL WORKFLOW RESULT")
    print("=" * 45)

    print(result)
