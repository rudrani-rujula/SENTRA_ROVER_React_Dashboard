
import cv2
import mediapipe as mp
import time
import os

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_dir = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(base_dir, "models", "face_landmarker.task")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "face_landmarker.task is missing from models folder"
    )

base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)

options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1
)

detector = vision.FaceLandmarker.create_from_options(
    options
)

camera = cv2.VideoCapture(0, cv2.CAP_MSMF)

if not camera.isOpened():
    detector.close()
    raise RuntimeError("Webcam could not be opened")

print("SENTRA ROVER FACE DETECTION STARTED")
print("Press Q to exit")

try:
    while True:
        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = time.monotonic_ns() // 1_000_000

        result = detector.detect_for_video(
            mp_image,
            timestamp
        )

        if result.face_landmarks:
            landmarks = result.face_landmarks[0]
            height, width, _ = frame.shape

            for point in landmarks:
                x = int(point.x * width)
                y = int(point.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    1,
                    (0, 255, 0),
                    -1
                )

            label = "FACE DETECTED"
            color = (0, 255, 0)

        else:
            label = "NO FACE DETECTED"
            color = (0, 0, 255)

        cv2.putText(
            frame,
            label,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        cv2.imshow(
            "SENTRA ROVER - DRIVER MONITORING",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
    detector.close()
    print("Camera closed")
