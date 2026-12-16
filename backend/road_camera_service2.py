import cv2
import threading
import time
from pathlib import Path
from ultralytics import YOLO


class RoadCameraService:
    """Camera 2 + YOLO road-object detection, exposed as an MJPEG stream."""

    CAMERA_INDEX = 3
    CAMERA_BACKEND = cv2.CAP_DSHOW
    CONFIDENCE = 0.35
    IMAGE_SIZE = 640

    ROAD_OBJECTS = {
        "person", "car", "motorcycle", "bus", "truck",
        "bicycle", "traffic light", "stop sign",
    }

    def __init__(self):
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread = None
        self._camera = None
        self._model = None
        self._latest_jpeg = None
        self._status = {
            "camera_status": "STOPPED",
            "error": None,
            "detected_objects": [],
            "object_count": 0,
            "last_updated": None,
        }

        # This file is placed directly in backend/.
        self.model_path = Path(__file__).resolve().parent / "yolo11n.pt"

    def _set_status(self, **updates):
        with self._lock:
            self._status.update(updates)
            self._status["last_updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")

    def get_status(self):
        with self._lock:
            return dict(self._status)

    def start(self):
        with self._lock:
            if self._thread and self._thread.is_alive():
                return dict(self._status)

            self._stop_event.clear()
            self._latest_jpeg = None
            self._status.update({
                "camera_status": "STARTING",
                "error": None,
                "detected_objects": [],
                "object_count": 0,
            })

            self._thread = threading.Thread(
                target=self._run,
                name="SENTRA-Road-Camera",
                daemon=True,
            )
            self._thread.start()
            return dict(self._status)

    def stop(self):
        self._stop_event.set()
        thread = self._thread
        if thread and thread.is_alive():
            thread.join(timeout=3)

        with self._lock:
            if self._camera is not None:
                self._camera.release()
                self._camera = None
            self._latest_jpeg = None
            self._status.update({
                "camera_status": "STOPPED",
                "error": None,
                "detected_objects": [],
                "object_count": 0,
            })
            return dict(self._status)

    def _run(self):
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(f"YOLO model not found: {self.model_path}")

            if self._model is None:
                self._model = YOLO(str(self.model_path))

            camera = cv2.VideoCapture(self.CAMERA_INDEX, self.CAMERA_BACKEND)
            with self._lock:
                self._camera = camera

            if not camera.isOpened():
                raise RuntimeError(
                    "Road camera could not be opened. Check DroidCam and camera index 3."
                )

            self._set_status(camera_status="RUNNING", error=None)

            while not self._stop_event.is_set():
                success, frame = camera.read()
                if not success:
                    raise RuntimeError("Road camera frame unavailable.")

                results = self._model.predict(
                    frame,
                    conf=self.CONFIDENCE,
                    imgsz=self.IMAGE_SIZE,
                    verbose=False,
                )

                detected = []
                for result in results:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        object_name = self._model.names[class_id]

                        if object_name not in self.ROAD_OBJECTS:
                            continue

                        coords = box.xyxy[0].tolist()
                        x1, y1, x2, y2 = map(int, coords)
                        frame_height, frame_width = frame.shape[:2]
                        box_area = max(0, x2 - x1) * max(0, y2 - y1)
                        frame_area = max(1, frame_width * frame_height)
                        frame_coverage_percent = round(
                            (box_area / frame_area) * 100, 2
                        )

                        # Screen-space size only: it is not a measured distance.
                        if frame_coverage_percent >= 8:
                            apparent_size = "LARGE IN FRAME"
                        elif frame_coverage_percent >= 2:
                            apparent_size = "MEDIUM IN FRAME"
                        else:
                            apparent_size = "SMALL IN FRAME"

                        detected.append({
                            "name": object_name,
                            "confidence": round(confidence, 4),
                            "confidence_percent": round(confidence * 100, 1),
                            "box": [x1, y1, x2, y2],
                            "frame_coverage_percent": frame_coverage_percent,
                            "apparent_size": apparent_size,
                        })

                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        label = f"{object_name}: {confidence * 100:.1f}%"
                        cv2.putText(
                            frame, label, (x1, max(y1 - 10, 20)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2
                        )

                cv2.putText(
                    frame, f"OBJECTS DETECTED: {len(detected)}", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2
                )
                cv2.putText(
                    frame, "SENTRA ROVER - ROAD AI", (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
                )

                encoded_ok, encoded = cv2.imencode(".jpg", frame)
                if encoded_ok:
                    with self._lock:
                        self._latest_jpeg = encoded.tobytes()
                        self._status.update({
                            "camera_status": "RUNNING",
                            "detected_objects": detected,
                            "object_count": len(detected),
                            "error": None,
                            "last_updated": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        })

        except Exception as exc:
            self._set_status(camera_status="ERROR", error=str(exc))
        finally:
            with self._lock:
                if self._camera is not None:
                    self._camera.release()
                    self._camera = None
                if self._status["camera_status"] != "ERROR":
                    self._status["camera_status"] = "STOPPED"

    def mjpeg_frames(self):
        while True:
            with self._lock:
                jpeg = self._latest_jpeg
                state = self._status["camera_status"]

            if jpeg is not None:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"
                )
            elif state in ("STOPPED", "ERROR"):
                break

            time.sleep(0.04)
