
import cv2
from ultralytics import YOLO
from pathlib import Path

# ==========================================
# SENTRA ROVER - ROAD HAZARD DETECTION
# ==========================================

CAMERA_INDEX = 3
CAMERA_BACKEND = cv2.CAP_DSHOW

CONFIDENCE = 0.35
IMAGE_SIZE = 640

# Locate existing YOLO model
BACKEND_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BACKEND_DIR / "yolo11n.pt"

# Load model
print("Loading SENTRA ROVER Hazard AI...")

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"YOLO model not found: {MODEL_PATH}"
    )

model = YOLO(str(MODEL_PATH))

print("YOLO model loaded successfully!")

# Vehicles and pedestrians
HAZARD_CLASSES = [
    "person",
    "car",
    "motorcycle",
    "bus",
    "truck",
    "bicycle",
]

# Experimental class weighting
CLASS_WEIGHTS = {
    "person": 1.0,
    "car": 0.9,
    "motorcycle": 0.95,
    "bus": 0.85,
    "truck": 0.95,
    "bicycle": 0.8,
}


def calculate_risk(box_area, frame_area, object_name):
    """
    Experimental visual proximity score.

    This is NOT a real distance measurement
    or a collision prediction.
    """

    area_ratio = box_area / frame_area

    # Estimate visual proximity from bounding-box size
    proximity_score = min(100, area_ratio * 300)

    class_weight = CLASS_WEIGHTS.get(
        object_name, 1.0
    )

    risk_score = proximity_score * class_weight

    return round(min(100, risk_score), 1)


def get_risk_level(score):

    if score >= 60:
        return "HIGH"

    elif score >= 25:
        return "MEDIUM"

    return "LOW"


# ==========================================
# OPEN ANDROID ROAD CAMERA
# ==========================================

camera = cv2.VideoCapture(
    CAMERA_INDEX,
    CAMERA_BACKEND
)

if not camera.isOpened():
    raise RuntimeError(
        "Android road camera could not be opened. "
        "Check DroidCam connection."
    )

print("SENTRA ROVER ROAD HAZARD AI STARTED")
print("Detecting vehicles and pedestrians.")
print("Press Q to exit.")

try:

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera frame unavailable")
            break

        frame_height, frame_width = frame.shape[:2]
        frame_area = frame_height * frame_width

        # Run YOLO tracking
        results = model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=CONFIDENCE,
            imgsz=IMAGE_SIZE,
            verbose=False
        )

        detected_count = 0
        highest_risk = 0

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                object_name = model.names[class_id]

                if object_name not in HAZARD_CLASSES:
                    continue

                detected_count += 1

                # Bounding box coordinates
                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                box_width = max(0, x2 - x1)
                box_height = max(0, y2 - y1)

                box_area = box_width * box_height

                # Experimental visual risk score
                risk = calculate_risk(
                    box_area,
                    frame_area,
                    object_name
                )

                highest_risk = max(
                    highest_risk,
                    risk
                )

                risk_level = get_risk_level(risk)

                # Get tracking ID if available
                track_id = None

                if box.id is not None:
                    track_id = int(box.id[0])

                # Bounding box color
                if risk_level == "HIGH":
                    color = (0, 0, 255)

                elif risk_level == "MEDIUM":
                    color = (0, 165, 255)

                else:
                    color = (0, 255, 0)

                # Draw detection box
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                # Detection label
                label = (
                    f"{object_name} "
                    f"{confidence * 100:.1f}%"
                )

                if track_id is not None:
                    label += f" ID:{track_id}"

                label += f" Risk:{risk}"

                cv2.putText(
                    frame,
                    label,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )

        # Overall visual risk level
        overall_level = get_risk_level(highest_risk)

        if overall_level == "HIGH":
            overall_color = (0, 0, 255)

        elif overall_level == "MEDIUM":
            overall_color = (0, 165, 255)

        else:
            overall_color = (0, 255, 0)

        # Display object count
        cv2.putText(
            frame,
            f"OBJECTS: {detected_count}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        # Display experimental risk score
        cv2.putText(
            frame,
            f"VISUAL RISK: {highest_risk}/100",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            overall_color,
            2
        )

        cv2.putText(
            frame,
            f"RISK LEVEL: {overall_level}",
            (20, 105),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            overall_color,
            2
        )

        cv2.putText(
            frame,
            "SENTRA ROVER - HAZARD AI",
            (20, 140),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "SENTRA ROVER - ROAD HAZARD DETECTION",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    camera.release()
    cv2.destroyAllWindows()

    print("SENTRA ROVER Hazard AI stopped.")
