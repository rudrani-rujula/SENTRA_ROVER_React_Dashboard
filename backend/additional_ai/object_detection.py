
import cv2
from ultralytics import YOLO
from pathlib import Path

# ==========================================
# SENTRA ROVER - ROAD OBJECT DETECTION
# ==========================================

# Android DroidCam configuration
CAMERA_INDEX = 3
CAMERA_BACKEND = cv2.CAP_DSHOW

# YOLO configuration
CONFIDENCE = 0.35
IMAGE_SIZE = 640

# Locate YOLO model inside backend folder
BACKEND_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BACKEND_DIR / "yolo11n.pt"

# Load YOLO model
print("Loading SENTRA ROVER YOLO model...")

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"YOLO model not found: {MODEL_PATH}"
    )

model = YOLO(str(MODEL_PATH))

print("YOLO model loaded successfully!")

# Road objects to identify
ROAD_OBJECTS = [
    "person",
    "car",
    "motorcycle",
    "bus",
    "truck",
    "bicycle",
    "traffic light",
    "stop sign",
]

# Open Android road camera
print("Connecting to Android road camera...")

camera = cv2.VideoCapture(
    CAMERA_INDEX,
    CAMERA_BACKEND
)

if not camera.isOpened():
    raise RuntimeError(
        "Road camera could not be opened. "
        "Check DroidCam Wi-Fi connection."
    )

print("====================================")
print("SENTRA ROVER - ROAD AI STARTED")
print("Camera Index:", CAMERA_INDEX)
print("Camera Backend: DSHOW")
print("Press Q to exit")
print("====================================")

try:

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera frame unavailable")
            break

        # Run YOLO object detection
        results = model.predict(
            frame,
            conf=CONFIDENCE,
            imgsz=IMAGE_SIZE,
            verbose=False
        )

        detected_objects = []

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                object_name = model.names[class_id]

                # Ignore objects outside road classes
                if object_name not in ROAD_OBJECTS:
                    continue

                detected_objects.append(object_name)

                # Bounding box coordinates
                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                # Draw bounding box
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                # Object label
                label = (
                    f"{object_name}: "
                    f"{confidence * 100:.1f}%"
                )

                cv2.putText(
                    frame,
                    label,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

        # Display total object count
        cv2.putText(
            frame,
            f"OBJECTS DETECTED: {len(detected_objects)}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        # Display project name
        cv2.putText(
            frame,
            "SENTRA ROVER - ROAD AI",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Display camera feed
        cv2.imshow(
            "SENTRA ROVER - YOLO ROAD DETECTION",
            frame
        )

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    camera.release()
    cv2.destroyAllWindows()

    print("SENTRA ROVER Road AI camera closed.")
