import os
import threading
import time
from datetime import datetime, timezone
hi
import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from driver_monitoring.ear import calculate_ear
from driver_monitoring.drowsiness import DrowsinessDetector
from database.sensor_routes import save_driver_reading


class CameraService:
    """
    SENTRA ROVER - Integrated Driver Monitoring Service

    Features:
    1. Face Detection
    2. Eye Monitoring
    3. Drowsiness Detection
    4. Head Pose Estimation
    5. Distraction Detection
    6. Flask Camera Streaming
    """

    # Eye landmarks
    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    # Head pose landmarks
    NOSE_TIP = 1
    CHIN = 152
    LEFT_EYE_CORNER = 33
    RIGHT_EYE_CORNER = 263
    LEFT_MOUTH = 61
    RIGHT_MOUTH = 291

    LANDMARK_IDS = [
        NOSE_TIP,
        CHIN,
        LEFT_EYE_CORNER,
        RIGHT_EYE_CORNER,
        LEFT_MOUTH,
        RIGHT_MOUTH,
    ]

    # 3D face model
    MODEL_POINTS = np.array([
        (0.0, 0.0, 0.0),
        (0.0, -330.0, -65.0),
        (-225.0, 170.0, -135.0),
        (225.0, 170.0, -135.0),
        (-150.0, -150.0, -125.0),
        (150.0, -150.0, -125.0),
    ], dtype=np.float64)

    # Detection settings
    EAR_THRESHOLD = 0.25
    CLOSED_EYE_DURATION = 1.5

    # Thresholds are applied to angles relative to the calibrated neutral pose.
    YAW_THRESHOLD = 20
    PITCH_THRESHOLD = 20

    DISTRACTION_TIME = 3.0
    CALIBRATION_DURATION = 3.0
    CALIBRATION_MIN_SAMPLES = 15

    def __init__(self, model_path=None, camera_index=0):

        backend_dir = os.path.dirname(os.path.abspath(__file__))

        self.model_path = model_path or os.path.join(
            backend_dir,
            "models",
            "face_landmarker.task"
        )

        self.camera_index = camera_index

        self._lock = threading.RLock()
        self._frame_lock = threading.Lock()

        self._stop_event = threading.Event()

        self._thread = None
        self._latest_jpeg = None

        self._status = {
            "camera_status": "STOPPED",
            "face_detected": False,

            "eye_aspect_ratio": 0.0,
            "drowsiness": False,

            "yaw": None,
            "pitch": None,
            "roll": None,

            "head_direction": "UNAVAILABLE",
            "distraction": False,
            "calibration_status": "NOT_STARTED",
            "neutral_yaw": None,
            "neutral_pitch": None,
            "relative_yaw": None,
            "relative_pitch": None,

            "driver_status": "UNKNOWN",

            "last_updated": None,
            "error": None,
        }

    # =========================================
    # CAMERA START
    # =========================================

    def start(self):

        with self._lock:

            if self._thread and self._thread.is_alive():

                return {
                    "ok": True,
                    **self.get_status()
                }

            self._stop_event.clear()

            self._set_status(
                camera_status="STARTING",
                face_detected=False,
                eye_aspect_ratio=0.0,
                drowsiness=False,
                yaw=None,
                pitch=None,
                roll=None,
                head_direction="UNAVAILABLE",
                distraction=False,
                calibration_status="CALIBRATING",
                neutral_yaw=None,
                neutral_pitch=None,
                relative_yaw=None,
                relative_pitch=None,
                driver_status="UNKNOWN",
                last_updated=None,
                error=None,
            )

            self._thread = threading.Thread(
                target=self._run,
                name="sentra-camera",
                daemon=True
            )

            self._thread.start()

        return {
            "ok": True,
            **self.get_status()
        }

    # =========================================
    # CAMERA STOP
    # =========================================

    def stop(self):

        self._stop_event.set()

        thread = self._thread

        if thread and thread.is_alive():

            thread.join(timeout=3.0)

        self._set_status(
            camera_status="STOPPED",
            face_detected=False,
            eye_aspect_ratio=0.0,
            drowsiness=False,
            yaw=None,
            pitch=None,
            roll=None,
            head_direction="UNAVAILABLE",
            distraction=False,
            calibration_status="NOT_STARTED",
            neutral_yaw=None,
            neutral_pitch=None,
            relative_yaw=None,
            relative_pitch=None,
            driver_status="UNKNOWN",
            last_updated=None,
        )

        with self._frame_lock:

            self._latest_jpeg = None

        return {
            "ok": True,
            **self.get_status()
        }

    # =========================================
    # STATUS
    # =========================================

    def get_status(self):

        with self._lock:

            return dict(self._status)

    def _set_status(self, **values):

        with self._lock:

            self._status.update(values)

    # =========================================
    # GET CAMERA FRAME
    # =========================================

    def get_frame(self):

        with self._frame_lock:

            return self._latest_jpeg

    # =========================================
    # OPEN CAMERA
    # =========================================

    def _open_camera(self):

        cap = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not cap.isOpened():

            cap.release()

            cap = cv2.VideoCapture(
                self.camera_index,
                cv2.CAP_MSMF
            )

        if not cap.isOpened():

            cap.release()

            raise RuntimeError(
                "Could not open webcam. "
                "Close other camera applications and check permissions."
            )

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

        return cap

    # =========================================
    # HEAD POSE ESTIMATION
    # =========================================

    def estimate_head_pose(self, landmarks, frame):

        height, width = frame.shape[:2]

        image_points = []

        for index in self.LANDMARK_IDS:

            point = landmarks[index]

            image_points.append((
                point.x * width,
                point.y * height
            ))

        image_points = np.array(
            image_points,
            dtype=np.float64
        )

        focal_length = width

        camera_matrix = np.array([
            [focal_length, 0, width / 2],
            [0, focal_length, height / 2],
            [0, 0, 1]
        ], dtype=np.float64)

        distortion_coefficients = np.zeros(
            (4, 1),
            dtype=np.float64
        )

        success, rotation_vector, translation_vector = cv2.solvePnP(
            self.MODEL_POINTS,
            image_points,
            camera_matrix,
            distortion_coefficients,
            flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success:

            return None

        rotation_matrix, _ = cv2.Rodrigues(
            rotation_vector
        )

        angles = cv2.RQDecomp3x3(
            rotation_matrix
        )[0]

        pitch = float(angles[0])
        yaw = float(angles[1])
        roll = float(angles[2])

        return yaw, pitch, roll

    # =========================================
    # HEAD DIRECTION
    # =========================================

    def get_head_direction(self, yaw, pitch):

        if yaw < -self.YAW_THRESHOLD:

            return "TURNED RIGHT"

        elif yaw > self.YAW_THRESHOLD:

            return "TURNED LEFT"

        elif pitch > self.PITCH_THRESHOLD:

            return "LOOKING UP"

        elif pitch < -self.PITCH_THRESHOLD:

            return "LOOKING DOWN"

        return "LOOKING FORWARD"

    # =========================================
    # DRAW TEXT
    # =========================================

    @staticmethod
    def draw_text(frame, text, position, color, scale=0.65):

        cv2.putText(
            frame,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            color,
            2,
            cv2.LINE_AA
        )

    # =========================================
    # MAIN CAMERA PROCESS
    # =========================================

    def _run(self):

        camera = None
        detector = None

        try:

            if not os.path.isfile(self.model_path):

                raise FileNotFoundError(
                    f"MediaPipe model not found: {self.model_path}"
                )

            camera = self._open_camera()

            base_options = python.BaseOptions(
                model_asset_path=self.model_path
            )

            options = vision.FaceLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.VIDEO,
                num_faces=1
            )

            detector = vision.FaceLandmarker.create_from_options(
                options
            )

            drowsiness_detector = DrowsinessDetector(
                ear_threshold=self.EAR_THRESHOLD,
                closed_duration=self.CLOSED_EYE_DURATION
            )

            distraction_start_time = None
            is_distracted = False

            # Neutral head pose is learned from several valid forward-facing
            # frames after the camera starts.
            calibration_start_time = None
            calibration_yaw_samples = []
            calibration_pitch_samples = []
            neutral_yaw = None
            neutral_pitch = None
            relative_yaw = None
            relative_pitch = None

            self._set_status(
                calibration_status="CALIBRATING",
                neutral_yaw=None,
                neutral_pitch=None,
                relative_yaw=None,
                relative_pitch=None,
                camera_status="RUNNING",
                error=None
            )

            last_timestamp_ms = 0
            last_saved_time = 0.0
            last_saved_status = None

            while not self._stop_event.is_set():

                ok, frame = camera.read()

                if not ok:

                    raise RuntimeError(
                        "Webcam frame could not be read"
                    )

                frame = cv2.flip(frame, 1)

                height, width = frame.shape[:2]

                current_time = time.monotonic()

                rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb
                )

                timestamp_ms = max(
                    time.monotonic_ns() // 1_000_000,
                    last_timestamp_ms + 1
                )

                last_timestamp_ms = timestamp_ms

                result = detector.detect_for_video(
                    mp_image,
                    timestamp_ms
                )

                face_detected = bool(result.face_landmarks)

                ear = 0.0
                drowsy = False

                yaw = None
                pitch = None
                roll = None

                direction = "UNAVAILABLE"

                driver_status = "NO_FACE"

                # =================================
                # FACE DETECTED
                # =================================

                if face_detected:

                    landmarks = result.face_landmarks[0]

                    self.draw_text(
                        frame,
                        "FACE DETECTED",
                        (18, 30),
                        (0, 255, 0)
                    )

                    # -----------------------------
                    # EYE LANDMARKS
                    # -----------------------------

                    def eye_points(indices):

                        points = []

                        for index in indices:

                            landmark = landmarks[index]

                            x = int(landmark.x * width)
                            y = int(landmark.y * height)

                            points.append((x, y))

                            cv2.circle(
                                frame,
                                (x, y),
                                3,
                                (40, 220, 120),
                                -1
                            )

                        return points

                    left_ear = calculate_ear(
                        eye_points(self.LEFT_EYE)
                    )

                    right_ear = calculate_ear(
                        eye_points(self.RIGHT_EYE)
                    )

                    ear = round(
                        (left_ear + right_ear) / 2.0,
                        4
                    )

                    # -----------------------------
                    # DROWSINESS DETECTION
                    # -----------------------------

                    drowsy_result = drowsiness_detector.update(
                        ear,
                        current_time
                    )

                    drowsy = bool(
                        drowsy_result["drowsiness"]
                    )

                    # -----------------------------
                    # FACE BOUNDING BOX
                    # -----------------------------

                    xs = [
                        int(point.x * width)
                        for point in landmarks
                    ]

                    ys = [
                        int(point.y * height)
                        for point in landmarks
                    ]

                    x1 = max(0, min(xs))
                    x2 = min(width - 1, max(xs))

                    y1 = max(0, min(ys))
                    y2 = min(height - 1, max(ys))

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (40, 180, 255),
                        2
                    )

                    # -----------------------------
                    # HEAD POSE ESTIMATION
                    # -----------------------------

                    pose = self.estimate_head_pose(
                        landmarks,
                        frame
                    )

                    if pose is not None:

                        yaw, pitch, roll = pose

                        # Collect a short neutral baseline before judging
                        # whether the driver's head has moved away.
                        if neutral_yaw is None or neutral_pitch is None:
                            if calibration_start_time is None:
                                calibration_start_time = current_time
                                calibration_yaw_samples = []
                                calibration_pitch_samples = []

                            calibration_yaw_samples.append(yaw)
                            calibration_pitch_samples.append(pitch)

                            calibration_elapsed = current_time - calibration_start_time

                            if (
                                calibration_elapsed >= self.CALIBRATION_DURATION
                                and len(calibration_yaw_samples) >= self.CALIBRATION_MIN_SAMPLES
                            ):
                                neutral_yaw = float(np.median(calibration_yaw_samples))
                                neutral_pitch = float(np.median(calibration_pitch_samples))
                                self._set_status(
                                    calibration_status="CALIBRATED",
                                    neutral_yaw=round(neutral_yaw, 2),
                                    neutral_pitch=round(neutral_pitch, 2),
                                )
                                print(
                                    "SENTRA ROVER neutral pose calibrated: "
                                    f"yaw={neutral_yaw:.2f}, pitch={neutral_pitch:.2f}"
                                )

                            if neutral_yaw is None:
                                direction = "CALIBRATING"
                                distraction_start_time = None
                                is_distracted = False
                            else:
                                direction = "LOOKING FORWARD"

                        if neutral_yaw is not None and neutral_pitch is not None:
                            # Wrap angular differences to the -180..180 range.
                            relative_yaw = ((yaw - neutral_yaw + 180.0) % 360.0) - 180.0
                            relative_pitch = ((pitch - neutral_pitch + 180.0) % 360.0) - 180.0

                            direction = self.get_head_direction(
                                relative_yaw,
                                relative_pitch
                            )

                            # Do not start distraction timing until calibration
                            # has completed successfully.
                            if direction == "LOOKING FORWARD":
                                distraction_start_time = None
                                is_distracted = False
                            else:
                                if distraction_start_time is None:
                                    distraction_start_time = current_time

                                elapsed_time = current_time - distraction_start_time
                                if elapsed_time >= self.DISTRACTION_TIME:
                                    is_distracted = True

                    else:
                        if neutral_yaw is None:
                            calibration_start_time = None
                            calibration_yaw_samples = []
                            calibration_pitch_samples = []
                        distraction_start_time = None
                        is_distracted = False
                        direction = "CALIBRATING" if neutral_yaw is None else "UNAVAILABLE"

                    # -----------------------------
                    # COMBINED DRIVER STATUS
                    # -----------------------------

                    if drowsy and is_distracted:

                        driver_status = "DROWSY + DISTRACTED"

                        status_color = (0, 0, 255)

                    elif drowsy:

                        driver_status = "DROWSY"

                        status_color = (0, 0, 255)

                    elif is_distracted:

                        driver_status = "DISTRACTED"

                        status_color = (0, 0, 255)

                    elif pose is None:

                        driver_status = "MONITORING UNAVAILABLE"

                        status_color = (0, 165, 255)

                    elif neutral_yaw is None:

                        driver_status = "CALIBRATING"

                        status_color = (0, 165, 255)

                    elif direction == "LOOKING FORWARD":

                        driver_status = "ATTENTIVE"

                        status_color = (0, 255, 0)

                    else:

                        driver_status = "MONITORING"

                        status_color = (0, 165, 255)

                    # -----------------------------
                    # DISPLAY EAR
                    # -----------------------------

                    self.draw_text(
                        frame,
                        f"EAR: {ear:.3f}",
                        (18, 65),
                        (255, 255, 0)
                    )

                    # -----------------------------
                    # DISPLAY EYE STATUS
                    # -----------------------------

                    eye_status = (
                        "DROWSY" if drowsy else "EYES NORMAL"
                    )

                    eye_color = (
                        (0, 0, 255) if drowsy else (0, 255, 0)
                    )

                    self.draw_text(
                        frame,
                        f"EYE STATUS: {eye_status}",
                        (18, 100),
                        eye_color
                    )

                    # -----------------------------
                    # DISPLAY HEAD POSE
                    # -----------------------------

                    if pose is not None:

                        self.draw_text(
                            frame,
                            f"YAW: {yaw:.1f} deg",
                            (18, 140),
                            (255, 255, 0)
                        )

                        self.draw_text(
                            frame,
                            f"PITCH: {pitch:.1f} deg",
                            (18, 175),
                            (255, 255, 0)
                        )

                        self.draw_text(
                            frame,
                            f"ROLL: {roll:.1f} deg",
                            (18, 210),
                            (255, 255, 0)
                        )

                        self.draw_text(
                            frame,
                            f"HEAD: {direction}",
                            (18, 245),
                            (255, 255, 255)
                        )

                    else:

                        self.draw_text(
                            frame,
                            "HEAD POSE: UNAVAILABLE",
                            (18, 140),
                            (0, 0, 255)
                        )

                    if neutral_yaw is None:
                        self.draw_text(
                            frame,
                            "PLEASE LOOK STRAIGHT - CALIBRATING",
                            (18, 375),
                            (0, 165, 255),
                            0.65
                        )
                    else:
                        self.draw_text(
                            frame,
                            f"CALIBRATED | REL YAW: {relative_yaw:.1f} | REL PITCH: {relative_pitch:.1f}",
                            (18, 375),
                            (0, 255, 0),
                            0.55
                        )

                    # -----------------------------
                    # DISTRACTION COUNTDOWN
                    # -----------------------------

                    if distraction_start_time is not None:

                        elapsed_time = (
                            current_time - distraction_start_time
                        )

                        remaining = max(
                            0,
                            self.DISTRACTION_TIME - elapsed_time
                        )

                        if not is_distracted:

                            self.draw_text(
                                frame,
                                f"DISTRACTION IN: {remaining:.1f}s",
                                (18, 285),
                                (0, 165, 255)
                            )

                        else:

                            self.draw_text(
                                frame,
                                "DISTRACTION WARNING!",
                                (18, 285),
                                (0, 0, 255)
                            )

                    # -----------------------------
                    # FINAL DRIVER STATUS
                    # -----------------------------

                    self.draw_text(
                        frame,
                        f"DRIVER: {driver_status}",
                        (18, 330),
                        status_color,
                        0.75
                    )

                # =================================
                # NO FACE DETECTED
                # =================================

                else:

                    drowsiness_detector.update(
                        1.0,
                        current_time
                    )

                    distraction_start_time = None
                    is_distracted = False
                    if neutral_yaw is None:
                        calibration_start_time = None
                        calibration_yaw_samples = []
                        calibration_pitch_samples = []

                    driver_status = "UNAVAILABLE"

                    self.draw_text(
                        frame,
                        "NO FACE DETECTED",
                        (18, 45),
                        (0, 0, 255),
                        0.8
                    )

                    self.draw_text(
                        frame,
                        "DRIVER STATUS: UNAVAILABLE",
                        (18, 85),
                        (0, 0, 255)
                    )

                # =================================
                # ENCODE LIVE CAMERA FRAME
                # =================================

                encoded, buffer = cv2.imencode(
                    ".jpg",
                    frame,
                    [int(cv2.IMWRITE_JPEG_QUALITY), 82]
                )

                if encoded:

                    with self._frame_lock:

                        self._latest_jpeg = buffer.tobytes()

                # =================================
                # UPDATE FLASK STATUS
                # =================================

                self._set_status(
                    camera_status="RUNNING",

                    face_detected=face_detected,

                    eye_aspect_ratio=ear,
                    drowsiness=drowsy,

                    yaw=round(yaw, 2) if yaw is not None else None,
                    pitch=round(pitch, 2) if pitch is not None else None,
                    roll=round(roll, 2) if roll is not None else None,

                    head_direction=direction,

                    distraction=is_distracted,
                    calibration_status=(
                        "CALIBRATED" if neutral_yaw is not None else "CALIBRATING"
                    ),
                    neutral_yaw=round(neutral_yaw, 2) if neutral_yaw is not None else None,
                    neutral_pitch=round(neutral_pitch, 2) if neutral_pitch is not None else None,
                    relative_yaw=round(relative_yaw, 2) if relative_yaw is not None else None,
                    relative_pitch=round(relative_pitch, 2) if relative_pitch is not None else None,

                    driver_status=driver_status,

                    last_updated=time.strftime(
                        "%Y-%m-%dT%H:%M:%S"
                    ),

                    error=None
                )

                # =========================================
                # SAVE DRIVER DATA TO SQLITE
                # =========================================
                # Save on status changes and at one-second intervals.
                if (
                    current_time - last_saved_time >= 1.0
                    or driver_status != last_saved_status
                ):
                    try:
                        save_driver_reading({
                            "face_detected": face_detected,
                            "eye_aspect_ratio": ear,
                            "drowsiness": drowsy,
                            "driver_status": driver_status,
                            "distraction": is_distracted,
                            "recorded_at": datetime.now(timezone.utc).isoformat()
                        })

                        last_saved_time = current_time
                        last_saved_status = driver_status

                    except Exception as db_error:
                        print(f"Driver database save error: {db_error}")

        except Exception as exc:
            self._set_status(
                camera_status="ERROR",
                error=str(exc)
            )

        finally:
            if camera is not None:
                camera.release()

            if detector is not None:
                detector.close()

            if self._stop_event.is_set():
                self._set_status(camera_status="STOPPED")

    # =========================================
    # MJPEG STREAM
    # =========================================

    def mjpeg_frames(self):

        while not self._stop_event.is_set():

            frame = self.get_frame()

            if frame:

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + frame
                    + b"\r\n"
                )

            else:

                time.sleep(0.05)
