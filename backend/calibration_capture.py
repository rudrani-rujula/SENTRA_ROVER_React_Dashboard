
"""
SENTRA ROVER - Checkerboard Calibration Capture

Captures checkerboard photographs from Camera 2 (DroidCam).

Only saves frames where the complete checkerboard is detected
and preliminary image-quality checks pass.

This module does not activate camera calibration.
"""

import time
from pathlib import Path

import cv2


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BACKEND_DIR / "calibration_images"

CAMERA_INDEX = 3
CAMERA_BACKEND = cv2.CAP_DSHOW

# Number of INNER checkerboard corners.
CHECKERBOARD_COLUMNS = 9
CHECKERBOARD_ROWS = 6

MIN_IMAGE_WIDTH = 640
MIN_IMAGE_HEIGHT = 480
MIN_SHARPNESS_SCORE = 50.0

CAPTURE_INTERVAL_SECONDS = 1.5
MIN_CORNER_MOVEMENT_PIXELS = 12.0


# --------------------------------------------------
# CALIBRATION CAPTURE CLASS
# --------------------------------------------------

class CalibrationCapture:

    def __init__(self):
        self.camera = None
        self.last_capture_time = 0.0
        self.previous_saved_corners = None
        self.saved_count = 0

        IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------
    # START CAMERA
    # --------------------------------------------------

    def start_camera(self):

        if self.camera is not None and self.camera.isOpened():
            return {
                "success": True,
                "message": "Camera is already running."
            }

        self.camera = cv2.VideoCapture(
            CAMERA_INDEX,
            CAMERA_BACKEND
        )

        if not self.camera.isOpened():

            self.camera.release()
            self.camera = None

            return {
                "success": False,
                "error": (
                    "Could not open Camera 2. "
                    "Check DroidCam and camera index 3. "
                    "Make sure the Road Camera service is stopped."
                )
            }

        return {
            "success": True,
            "message": "Calibration capture camera started."
        }

    # --------------------------------------------------
    # STOP CAMERA
    # --------------------------------------------------

    def stop_camera(self):

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        cv2.destroyAllWindows()

        return {
            "success": True,
            "message": "Calibration capture camera stopped."
        }

    # --------------------------------------------------
    # CHECK FRAME
    # --------------------------------------------------

    def process_frame(self, frame):

        if frame is None:
            return {
                "success": False,
                "error": "Invalid camera frame."
            }

        height, width = frame.shape[:2]

        if (
            width < MIN_IMAGE_WIDTH
            or height < MIN_IMAGE_HEIGHT
        ):
            return {
                "success": False,
                "error": "Camera resolution is too low."
            }

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        sharpness = float(
            cv2.Laplacian(
                gray,
                cv2.CV_64F
            ).var()
        )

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

                criteria = (
                    cv2.TERM_CRITERIA_EPS
                    + cv2.TERM_CRITERIA_MAX_ITER,
                    30,
                    0.001
                )

                corners = cv2.cornerSubPix(
                    gray,
                    corners,
                    (11, 11),
                    (-1, -1),
                    criteria
                )

        if not found:

            return {
                "success": False,
                "error": (
                    "Complete 9 x 6 inner-corner "
                    "checkerboard not detected."
                )
            }

        # Check time between captures.
        now = time.time()

        if (
            now - self.last_capture_time
            < CAPTURE_INTERVAL_SECONDS
        ):
            return {
                "success": False,
                "error": "Please wait before saving another image.",
                "corners": corners,
                "sharpness_score": round(sharpness, 2)
            }

        # Reject frames too similar to the last saved frame.
        if self.previous_saved_corners is not None:

            movement = cv2.norm(
                corners,
                self.previous_saved_corners,
                cv2.NORM_L2
            ) / len(corners)

            if movement < MIN_CORNER_MOVEMENT_PIXELS:

                return {
                    "success": False,
                    "error": (
                        "Move or tilt the checkerboard "
                        "before the next capture."
                    ),
                    "corners": corners,
                    "sharpness_score": round(sharpness, 2)
                }

        return {
            "success": True,
            "message": "Checkerboard detected. Press S to save.",
            "corners": corners,
            "sharpness_score": round(sharpness, 2),
            "resolution": [width, height]
        }

    # --------------------------------------------------
    # SAVE FRAME
    # --------------------------------------------------

    def save_frame(self, frame, corners):

        now = time.time()

        if (
            now - self.last_capture_time
            < CAPTURE_INTERVAL_SECONDS
        ):
            return {
                "success": False,
                "error": "Please wait before saving another image."
            }

        if self.previous_saved_corners is not None:

            movement = cv2.norm(
                corners,
                self.previous_saved_corners,
                cv2.NORM_L2
            ) / len(corners)

            if movement < MIN_CORNER_MOVEMENT_PIXELS:

                return {
                    "success": False,
                    "error": (
                        "Move or tilt the checkerboard "
                        "before saving another image."
                    )
                }

        filename = (
            f"calibration_{int(now * 1000)}.jpg"
        )

        output_path = IMAGE_DIR / filename

        saved = cv2.imwrite(
            str(output_path),
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, 95]
        )

        if not saved:

            return {
                "success": False,
                "error": "Could not save calibration image."
            }

        self.last_capture_time = now
        self.previous_saved_corners = corners.copy()
        self.saved_count += 1

        return {
            "success": True,
            "filename": filename,
            "saved_count": self.saved_count,
            "message": "Calibration image saved."
        }


# --------------------------------------------------
# CAPTURE WINDOW
# --------------------------------------------------

def run_capture():

    capture = CalibrationCapture()

    start_result = capture.start_camera()

    if not start_result["success"]:
        print(start_result["error"])
        return

    print("SENTRA ROVER - Calibration Capture")
    print("-----------------------------------")
    print("Show the complete 9 x 6 inner-corner checkerboard.")
    print("Move it to different angles and positions.")
    print("Press S to save an accepted frame.")
    print("Press Q to quit.")
    print("")

    print("Images folder:", IMAGE_DIR)

    try:

        while True:

            success, frame = capture.camera.read()

            if not success:
                print("Camera frame unavailable.")
                break

            result = capture.process_frame(frame)

            display = frame.copy()

            # Draw detected checkerboard corners.
            if result.get("corners") is not None:

                cv2.drawChessboardCorners(
                    display,
                    (
                        CHECKERBOARD_COLUMNS,
                        CHECKERBOARD_ROWS
                    ),
                    result["corners"],
                    True
                )

            if result["success"]:

                message = "CHECKERBOARD READY - PRESS S"
                color = (0, 255, 0)

            else:

                message = result["error"]
                color = (0, 0, 255)

            cv2.putText(
                display,
                message[:75],
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2
            )

            cv2.putText(
                display,
                f"Saved images: {capture.saved_count}",
                (15, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2
            )

            if result.get("sharpness_score") is not None:

                cv2.putText(
                    display,
                    f"Sharpness: {result['sharpness_score']}",
                    (15, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 0),
                    2
                )

            cv2.imshow(
                "SENTRA ROVER - Calibration Capture",
                display
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("s"):

                if result["success"]:

                    save_result = capture.save_frame(
                        frame,
                        result["corners"]
                    )

                    print(save_result)

                else:

                    print(
                        "Frame not saved:",
                        result["error"]
                    )

            elif key == ord("q"):
                break

    finally:

        capture.stop_camera()

    print("")
    print("Capture session completed.")
    print("Images saved:", capture.saved_count)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    run_capture()
