import cv2
import threading
import time
from pathlib import Path
from ultralytics import YOLO

from distance_estimation import estimate_distance
from camera_calibration import get_calibration_status
from distance_stability import DistanceStability


class RoadCameraService:
    """Camera 2 + YOLO object tracking and experimental distance estimation."""

    CAMERA_INDEX = 3
    CAMERA_BACKEND = cv2.CAP_DSHOW
    CONFIDENCE = 0.35
    IMAGE_SIZE = 640

    TRACKER_CONFIG = "bytetrack.yaml"

    STABILITY_WINDOW = 5
    MAX_DISTANCE_JUMP = 2.0
    MAX_MISSED_FRAMES = 5

    ROAD_OBJECTS = {
        "person",
        "car",
        "motorcycle",
        "bus",
        "truck",
        "bicycle",
        "traffic light",
        "stop sign",
    }

    def __init__(self):
        self._lock = threading.RLock()
        self._stop_event = threading.Event()

        self._thread = None
        self._camera = None
        self._model = None
        self._latest_jpeg = None

        # Independent distance history for tracked objects.
        self._distance_stability = DistanceStability(
            window_size=self.STABILITY_WINDOW,
            max_jump_meters=self.MAX_DISTANCE_JUMP,
            max_missed_frames=self.MAX_MISSED_FRAMES,
        )

        self._tracked_object_ids = set()

        self._status = {
            "camera_status": "STOPPED",
            "error": None,
            "detected_objects": [],
            "object_count": 0,
            "tracked_object_count": 0,
            "calibration_status": "NOT_CALIBRATED",
            "tracking_status": "NOT_STARTED",
            "last_updated": None,
        }

        self.model_path = (
            Path(__file__).resolve().parent / "yolo11n.pt"
        )

    # ---------------------------------------------------------
    # STATUS MANAGEMENT
    # ---------------------------------------------------------

    def _set_status(self, **updates):
        with self._lock:
            self._status.update(updates)
            self._status["last_updated"] = time.strftime(
                "%Y-%m-%dT%H:%M:%S"
            )

    def get_status(self):
        with self._lock:
            return dict(self._status)

    # ---------------------------------------------------------
    # DISTANCE STABILITY MANAGEMENT
    # ---------------------------------------------------------

    def _reset_distance_tracking(self):
        self._distance_stability.reset()
        self._tracked_object_ids.clear()

    def _mark_missing_objects(self, visible_ids):
        """
        Update tracking history for objects missing from
        the current frame.
        """

        for object_id in list(self._tracked_object_ids):

            if object_id in visible_ids:
                continue

            result = self._distance_stability.mark_missing(
                object_id
            )

            if result["status"] == "LOST":
                self._distance_stability.remove_object(
                    object_id
                )

                self._tracked_object_ids.discard(
                    object_id
                )

    # ---------------------------------------------------------
    # CAMERA CONTROL
    # ---------------------------------------------------------

    def start(self):
        with self._lock:

            if self._thread and self._thread.is_alive():
                return dict(self._status)

            self._stop_event.clear()
            self._latest_jpeg = None

            self._reset_distance_tracking()

            self._status.update({
                "camera_status": "STARTING",
                "error": None,
                "detected_objects": [],
                "object_count": 0,
                "tracked_object_count": 0,
                "tracking_status": "STARTING",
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

            self._reset_distance_tracking()

            self._status.update({
                "camera_status": "STOPPED",
                "error": None,
                "detected_objects": [],
                "object_count": 0,
                "tracked_object_count": 0,
                "tracking_status": "STOPPED",
            })

            return dict(self._status)

    # ---------------------------------------------------------
    # CAMERA CALIBRATION AND DISTANCE ESTIMATION
    # ---------------------------------------------------------

    @staticmethod
    def _distance_for_object(
        object_name,
        box_width,
        frame_width,
        frame_height,
    ):
        """
        Return an experimental distance estimate only when
        saved calibration exists and frame resolution matches.
        """

        calibration_status = get_calibration_status()

        if not calibration_status.get("calibrated"):
            return {
                "success": False,
                "status": "NOT_CALIBRATED",
                "error": calibration_status.get(
                    "message",
                    "Camera calibration is pending.",
                ),
            }

        calibration = calibration_status.get(
            "calibration",
            {},
        )

        calibrated_width = calibration.get("image_width")
        calibrated_height = calibration.get("image_height")
        focal_length = calibration.get(
            "focal_length_pixels"
        )

        if (
            calibrated_width != frame_width
            or calibrated_height != frame_height
        ):
            return {
                "success": False,
                "status": "RESOLUTION_MISMATCH",
                "error": (
                    "Current camera resolution does not match "
                    "the saved calibration resolution."
                ),
            }

        result = estimate_distance(
            object_name=object_name,
            bounding_box_width_pixels=box_width,
            focal_length_pixels=focal_length,
        )

        if result.get("success"):
            result["status"] = "EXPERIMENTAL"
        else:
            result["status"] = "CALIBRATION_INVALID"

        return result

    # ---------------------------------------------------------
    # OBJECT TRACKING AND DISTANCE FILTERING
    # ---------------------------------------------------------

    def _process_detections(
        self,
        results,
        frame,
        frame_width,
        frame_height,
    ):
        detected = []
        visible_ids = set()

        frame_area = max(
            1,
            frame_width * frame_height,
        )

        for result in results:

            boxes = result.boxes

            if boxes is None:
                continue

            for box in boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                object_name = self._model.names[class_id]

                if object_name not in self.ROAD_OBJECTS:
                    continue

                coords = box.xyxy[0].tolist()

                x1, y1, x2, y2 = map(int, coords)

                box_width = max(0, x2 - x1)
                box_height = max(0, y2 - y1)

                box_area = box_width * box_height

                frame_coverage_percent = round(
                    (box_area / frame_area) * 100,
                    2,
                )

                # -------------------------------------------------
                # OBJECT TRACKING ID
                # -------------------------------------------------

                track_id = None

                if box.id is not None:
                    track_id = int(box.id[0])
                    visible_ids.add(track_id)

                # -------------------------------------------------
                # APPARENT OBJECT SIZE
                # -------------------------------------------------

                if frame_coverage_percent >= 8:
                    apparent_size = "LARGE IN FRAME"

                elif frame_coverage_percent >= 2:
                    apparent_size = "MEDIUM IN FRAME"

                else:
                    apparent_size = "SMALL IN FRAME"

                # -------------------------------------------------
                # RAW DISTANCE ESTIMATION
                # -------------------------------------------------

                distance_result = self._distance_for_object(
                    object_name=object_name,
                    box_width=box_width,
                    frame_width=frame_width,
                    frame_height=frame_height,
                )

                raw_distance = None
                stable_distance = None

                distance_status = distance_result.get(
                    "status",
                    "NOT_CALIBRATED",
                )

                filter_status = "UNAVAILABLE"

                if distance_result.get("success"):

                    raw_distance = distance_result.get(
                        "estimated_distance_meters"
                    )

                    # -------------------------------------------------
                    # DISTANCE STABILITY
                    # -------------------------------------------------

                    if track_id is not None:

                        stability_result = (
                            self._distance_stability.update(
                                track_id,
                                raw_distance,
                            )
                        )

                        self._tracked_object_ids.add(
                            track_id
                        )

                        stable_distance = (
                            stability_result.get(
                                "stable_distance_m"
                            )
                        )

                        filter_status = stability_result.get(
                            "status",
                            "UNKNOWN",
                        )

                        if filter_status == "OUTLIER_REJECTED":
                            distance_status = (
                                "EXPERIMENTAL_OUTLIER_REJECTED"
                            )
                        else:
                            distance_status = (
                                "EXPERIMENTAL_STABILIZED"
                            )

                    else:
                        # Never combine readings from objects
                        # that do not have a persistent tracking ID.
                        filter_status = "TRACK_ID_UNAVAILABLE"

                        distance_status = (
                            "EXPERIMENTAL_UNTRACKED"
                        )

                # -------------------------------------------------
                # OBJECT INFORMATION
                # -------------------------------------------------

                detected.append({

                    "name": object_name,

                    "track_id": track_id,

                    "confidence": round(
                        confidence,
                        4,
                    ),

                    "confidence_percent": round(
                        confidence * 100,
                        1,
                    ),

                    "box": [
                        x1,
                        y1,
                        x2,
                        y2,
                    ],

                    "frame_coverage_percent": (
                        frame_coverage_percent
                    ),

                    "apparent_size": apparent_size,

                    # Existing frontend field.
                    # Uses stable value when tracking is available.
                    "estimated_distance_meters": (
                        stable_distance
                        if stable_distance is not None
                        else raw_distance
                    ),

                    "raw_estimated_distance_meters": (
                        raw_distance
                    ),

                    "stable_estimated_distance_meters": (
                        stable_distance
                    ),

                    "distance_status": distance_status,

                    "distance_filter_status": filter_status,

                    "distance_method": (
                        distance_result.get("method")
                        if distance_result.get("success")
                        else "MONOCULAR_KNOWN_WIDTH"
                    ),

                    "distance_note": (
                        None
                        if distance_result.get("success")
                        else distance_result.get("error")
                    ),

                })

                # -------------------------------------------------
                # DRAW BOUNDING BOX
                # -------------------------------------------------

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2,
                )

                if track_id is not None:
                    label = (
                        f"ID {track_id} | {object_name}: "
                        f"{confidence * 100:.1f}%"
                    )
                else:
                    label = (
                        f"{object_name}: "
                        f"{confidence * 100:.1f}%"
                    )

                if stable_distance is not None:
                    label += f" | {stable_distance:.2f}m"

                cv2.putText(
                    frame,
                    label,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 0),
                    2,
                )

        # Handle objects not detected in this frame.
        self._mark_missing_objects(visible_ids)

        return detected

    # ---------------------------------------------------------
    # MAIN CAMERA LOOP
    # ---------------------------------------------------------

    def _run(self):

        try:

            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"YOLO model not found: {self.model_path}"
                )

            if self._model is None:
                self._model = YOLO(
                    str(self.model_path)
                )

            # Create a fresh predictor for a new camera session.
            self._model.predictor = None

            camera = cv2.VideoCapture(
                self.CAMERA_INDEX,
                self.CAMERA_BACKEND,
            )

            with self._lock:
                self._camera = camera

            if not camera.isOpened():
                raise RuntimeError(
                    "Road camera could not be opened. "
                    "Check DroidCam and camera index 3."
                )

            self._set_status(
                camera_status="RUNNING",
                error=None,
                tracking_status="ACTIVE",
            )

            while not self._stop_event.is_set():

                success, frame = camera.read()

                if not success:
                    raise RuntimeError(
                        "Road camera frame unavailable."
                    )

                frame_height, frame_width = frame.shape[:2]

                calibration_status = get_calibration_status()

                # -------------------------------------------------
                # YOLO BYTE TRACK
                # -------------------------------------------------

                results = self._model.track(
                    frame,
                    conf=self.CONFIDENCE,
                    imgsz=self.IMAGE_SIZE,
                    tracker=self.TRACKER_CONFIG,
                    persist=True,
                    verbose=False,
                )

                # -------------------------------------------------
                # PROCESS DETECTIONS
                # -------------------------------------------------

                detected = self._process_detections(
                    results=results,
                    frame=frame,
                    frame_width=frame_width,
                    frame_height=frame_height,
                )

                # -------------------------------------------------
                # FRAME INFORMATION
                # -------------------------------------------------

                cv2.putText(
                    frame,
                    f"OBJECTS DETECTED: {len(detected)}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2,
                )

                cv2.putText(
                    frame,
                    "SENTRA ROVER - ROAD AI",
                    (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                )

                # -------------------------------------------------
                # JPEG STREAM
                # -------------------------------------------------

                encoded_ok, encoded = cv2.imencode(
                    ".jpg",
                    frame,
                )

                if encoded_ok:

                    with self._lock:

                        self._latest_jpeg = encoded.tobytes()

                        self._status.update({

                            "camera_status": "RUNNING",

                            "detected_objects": detected,

                            "object_count": len(detected),

                            "tracked_object_count": len(
                                self._tracked_object_ids
                            ),

                            "tracking_status": "ACTIVE",

                            "calibration_status": (
                                calibration_status.get(
                                    "status",
                                    "NOT_CALIBRATED",
                                )
                            ),

                            "error": None,

                            "last_updated": time.strftime(
                                "%Y-%m-%dT%H:%M:%S"
                            ),

                        })

        except Exception as exc:

            self._set_status(
                camera_status="ERROR",
                error=str(exc),
                tracking_status="ERROR",
            )

        finally:

            with self._lock:

                if self._camera is not None:
                    self._camera.release()
                    self._camera = None

                if self._status["camera_status"] != "ERROR":
                    self._status["camera_status"] = "STOPPED"

                    self._status["tracking_status"] = "STOPPED"

    # ---------------------------------------------------------
    # MJPEG STREAM
    # ---------------------------------------------------------

    def mjpeg_frames(self):

        while True:

            with self._lock:

                jpeg = self._latest_jpeg

                state = self._status["camera_status"]

            if jpeg is not None:

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + jpeg
                    + b"\r\n"
                )

            elif state in ("STOPPED", "ERROR"):
                break

            time.sleep(0.04)