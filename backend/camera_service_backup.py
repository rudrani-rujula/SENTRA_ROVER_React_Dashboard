import os
import threading
import time

import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from driver_monitoring.ear import calculate_ear
from driver_monitoring.drowsiness import DrowsinessDetector


class CameraService:
    """One webcam + MediaPipe FaceLandmarker service for the Flask app."""

    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    def __init__(self, model_path=None, camera_index=0):
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = model_path or os.path.join(
            backend_dir, "models", "face_landmarker.task"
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
            "driver_status": "UNKNOWN",
            "distraction": False,
            "last_updated": None,
            "error": None,
        }

    def start(self):
        with self._lock:
            if self._thread and self._thread.is_alive():
                return {"ok": True, **self.get_status()}

            self._stop_event.clear()
            self._set_status(
                camera_status="STARTING",
                face_detected=False,
                eye_aspect_ratio=0.0,
                drowsiness=False,
                driver_status="UNKNOWN",
                last_updated=None,
                error=None,
            )
            self._thread = threading.Thread(
                target=self._run, name="sentra-camera", daemon=True
            )
            self._thread.start()

        return {"ok": True, **self.get_status()}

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
            driver_status="UNKNOWN",
            last_updated=None,
        )
        with self._frame_lock:
            self._latest_jpeg = None
        return {"ok": True, **self.get_status()}

    def get_status(self):
        with self._lock:
            return dict(self._status)

    def _set_status(self, **values):
        with self._lock:
            self._status.update(values)

    def get_frame(self):
        with self._frame_lock:
            return self._latest_jpeg

    def _open_camera(self):
        # DirectShow is generally reliable on Windows; MSMF is the fallback.
        cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(self.camera_index, cv2.CAP_MSMF)
        if not cap.isOpened():
            cap.release()
            raise RuntimeError(
                "Could not open webcam. Close other camera apps and check camera permissions."
            )
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
        return cap

    def _run(self):
        camera = None
        detector = None
        try:
            if not os.path.isfile(self.model_path):
                raise FileNotFoundError(
                    f"MediaPipe model not found: {self.model_path}"
                )

            camera = self._open_camera()
            base_options = python.BaseOptions(model_asset_path=self.model_path)
            options = vision.FaceLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.VIDEO,
                num_faces=1,
            )
            detector = vision.FaceLandmarker.create_from_options(options)
            drowsiness_detector = DrowsinessDetector(
                ear_threshold=0.25, closed_duration=1.5
            )
            self._set_status(camera_status="RUNNING", error=None)

            last_timestamp_ms = 0
            while not self._stop_event.is_set():
                ok, frame = camera.read()
                if not ok:
                    raise RuntimeError("Webcam frame could not be read")

                frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                timestamp_ms = max(
                    time.monotonic_ns() // 1_000_000, last_timestamp_ms + 1
                )
                last_timestamp_ms = timestamp_ms
                result = detector.detect_for_video(mp_image, timestamp_ms)

                face_detected = bool(result.face_landmarks)
                ear = 0.0
                drowsy = False
                driver_status = "NO_FACE" if not face_detected else "NORMAL"

                if face_detected:
                    landmarks = result.face_landmarks[0]

                    def eye_points(indices):
                        points = []
                        for index in indices:
                            landmark = landmarks[index]
                            x = int(landmark.x * width)
                            y = int(landmark.y * height)
                            points.append((x, y))
                            cv2.circle(frame, (x, y), 3, (40, 220, 120), -1)
                        return points

                    left_ear = calculate_ear(eye_points(self.LEFT_EYE))
                    right_ear = calculate_ear(eye_points(self.RIGHT_EYE))
                    ear = round((left_ear + right_ear) / 2.0, 4)
                    drowsy_result = drowsiness_detector.update(ear, time.monotonic())
                    drowsy = bool(drowsy_result["drowsiness"])
                    driver_status = "DROWSY" if drowsy else "NORMAL"

                    xs = [int(point.x * width) for point in landmarks]
                    ys = [int(point.y * height) for point in landmarks]
                    x1, x2 = max(0, min(xs)), min(width - 1, max(xs))
                    y1, y2 = max(0, min(ys)), min(height - 1, max(ys))
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (40, 180, 255), 2)
                    label = f"EAR: {ear:.3f}  |  {'DROWSY' if drowsy else 'NORMAL'}"
                    color = (0, 0, 255) if drowsy else (40, 220, 120)
                else:
                    # Reset the closed-eye timer when no face is visible.
                    drowsiness_detector.update(1.0, time.monotonic())
                    label = "NO FACE DETECTED"
                    color = (0, 0, 255)

                cv2.putText(
                    frame, "SENTRA ROVER - DRIVER MONITORING", (18, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2,
                )
                cv2.putText(
                    frame, label, (18, 62), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, color, 2,
                )

                encoded, buffer = cv2.imencode(
                    ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82]
                )
                if encoded:
                    with self._frame_lock:
                        self._latest_jpeg = buffer.tobytes()

                self._set_status(
                    camera_status="RUNNING",
                    face_detected=face_detected,
                    eye_aspect_ratio=ear,
                    drowsiness=drowsy,
                    driver_status=driver_status,
                    # Yaw/pitch are not calculated by the current implementation.
                    distraction=False,
                    last_updated=time.strftime("%Y-%m-%dT%H:%M:%S"),
                    error=None,
                )

        except Exception as exc:
            self._set_status(camera_status="ERROR", error=str(exc))
        finally:
            if camera is not None:
                camera.release()
            if detector is not None:
                detector.close()
            if self._stop_event.is_set():
                self._set_status(camera_status="STOPPED")

    def mjpeg_frames(self):
        while not self._stop_event.is_set():
            frame = self.get_frame()
            if frame:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
                )
            else:
                time.sleep(0.05)
