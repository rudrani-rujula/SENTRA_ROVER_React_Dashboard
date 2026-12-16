
import cv2
import mediapipe as mp
import time
import os
import math
import requests

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# MODEL PATH
base_dir = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(base_dir, "models", "face_landmarker.task")

# FLASK API
API_URL = "http://127.0.0.1:5000/api/driver-status"


# EYE LANDMARK POINTS
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


# DROWSINESS SETTINGS
EAR_THRESHOLD = 0.25
CLOSED_EYE_DURATION = 1.5

eyes_closed_start = None
drowsy = False
last_api_update = 0


# DISTANCE CALCULATION
def distance(p1, p2):
    return math.dist(p1, p2)


# EAR CALCULATION
def calculate_ear(eye):
    vertical_1 = distance(eye[1], eye[5])
    vertical_2 = distance(eye[2], eye[4])
    horizontal = distance(eye[0], eye[3])

    if horizontal == 0:
        return 0.0

    return (vertical_1 + vertical_2) / (2 * horizontal)


# SEND DATA TO FLASK
def send_to_flask(ear, drowsiness):
    try:
        response = requests.post(
            API_URL,
            json={
                "eye_aspect_ratio": round(ear, 3),
                "drowsiness": drowsiness
            },
            timeout=1
        )

        response.raise_for_status()

        print(
            "Flask updated:",
            "DROWSY" if drowsiness else "NORMAL",
            "EAR:",
            round(ear, 3)
        )

    except requests.RequestException as error:
        print("Flask connection error:", error)


# MEDIAPIPE FACE LANDMARKER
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

detector = vision.FaceLandmarker.create_from_options(options)


# CAMERA
camera = cv2.VideoCapture(0, cv2.CAP_MSMF)

if not camera.isOpened():
    detector.close()
    raise RuntimeError("Webcam could not be opened")


print("SENTRA ROVER - EYE MONITORING STARTED")
print("Press Q to exit")


try:
    while True:

        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        height, width, _ = frame.shape

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = time.monotonic_ns() // 1_000_000

        result = detector.detect_for_video(
            mp_image, timestamp
        )

        if result.face_landmarks:

            landmarks = result.face_landmarks[0]

            # GET EYE LANDMARKS
            def get_eye_points(indices):

                points = []

                for index in indices:

                    point = landmarks[index]

                    x = int(point.x * width)
                    y = int(point.y * height)

                    points.append((x, y))

                    cv2.circle(
                        frame,
                        (x, y),
                        3,
                        (0, 255, 0),
                        -1
                    )

                return points

            left_points = get_eye_points(LEFT_EYE)
            right_points = get_eye_points(RIGHT_EYE)

            # CALCULATE EAR
            left_ear = calculate_ear(left_points)
            right_ear = calculate_ear(right_points)

            ear = (left_ear + right_ear) / 2

            # DROWSINESS DETECTION
            current_time = time.monotonic()

            if ear < EAR_THRESHOLD:

                if eyes_closed_start is None:
                    eyes_closed_start = current_time

                elif (
                    current_time - eyes_closed_start
                    >= CLOSED_EYE_DURATION
                ):
                    drowsy = True

            else:
                eyes_closed_start = None
                drowsy = False

            # STATUS AND COLOR
            if drowsy:
                status = "DROWSINESS WARNING"
                color = (0, 0, 255)

            else:
                status = "NORMAL"
                color = (0, 255, 0)

            # SEND DATA TO FLASK EVERY 0.2 SECONDS
            if current_time - last_api_update >= 0.2:

                send_to_flask(ear, drowsy)
                last_api_update = current_time

            # DISPLAY EAR
            cv2.putText(
                frame,
                f"EAR: {ear:.3f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            # DISPLAY DROWSINESS STATUS
            cv2.putText(
                frame,
                status,
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        else:

            eyes_closed_start = None
            drowsy = False

            # REPORT MISSING FACE AS NOT DROWSY
            current_time = time.monotonic()

            if current_time - last_api_update >= 0.2:
                send_to_flask(0.0, False)
                last_api_update = current_time

            cv2.putText(
                frame,
                "NO FACE DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        # SHOW CAMERA WINDOW
        cv2.imshow(
            "SENTRA ROVER - EYE MONITORING",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break


finally:

    camera.release()
    cv2.destroyAllWindows()
    detector.close()

    print("Camera closed")
