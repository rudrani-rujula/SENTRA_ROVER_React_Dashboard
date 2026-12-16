
import cv2
import mediapipe as mp
import time
import os
import math
import requests
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# =========================================================
# SENTRA ROVER - COMBINED DRIVER MONITORING SYSTEM
# Eye Monitoring + Head Pose + Distraction Detection
# =========================================================


# ================= CONFIGURATION =================

API_URL = "http://127.0.0.1:5000/api/driver-status"

EAR_THRESHOLD = 0.25
CLOSED_EYE_DURATION = 1.5

YAW_THRESHOLD = 15
PITCH_THRESHOLD = 15

DISTRACTION_TIME = 3.0

API_UPDATE_INTERVAL = 0.2

WINDOW_NAME = "SENTRA ROVER - DRIVER MONITORING"


# ================= MODEL PATH =================

base_dir = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    base_dir,
    "models",
    "face_landmarker.task"
)

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"face_landmarker.task missing: {MODEL_PATH}"
    )


# ================= EYE LANDMARKS =================

LEFT_EYE = [33, 160, 158, 133, 153, 144]

RIGHT_EYE = [362, 385, 387, 263, 373, 380]


# ================= HEAD POSE LANDMARKS =================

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
    RIGHT_MOUTH
]


# ================= 3D FACE MODEL =================

MODEL_POINTS = np.array([
    (0.0, 0.0, 0.0),
    (0.0, -330.0, -65.0),
    (-225.0, 170.0, -135.0),
    (225.0, 170.0, -135.0),
    (-150.0, -150.0, -125.0),
    (150.0, -150.0, -125.0)
], dtype=np.float64)


# ================= STATE VARIABLES =================

eyes_closed_start = None
drowsy = False

distraction_start_time = None
is_distracted = False

last_api_update = 0


# =========================================================
# DISTANCE CALCULATION
# =========================================================

def distance(p1, p2):

    return math.dist(p1, p2)


# =========================================================
# EYE ASPECT RATIO
# =========================================================

def calculate_ear(eye):

    vertical_1 = distance(eye[1], eye[5])

    vertical_2 = distance(eye[2], eye[4])

    horizontal = distance(eye[0], eye[3])

    if horizontal == 0:
        return 0.0

    return (
        vertical_1 + vertical_2
    ) / (2.0 * horizontal)


# =========================================================
# GET EYE LANDMARKS
# =========================================================

def get_eye_points(landmarks, indices, width, height, frame):

    points = []

    for index in indices:

        point = landmarks[index]

        x = int(point.x * width)
        y = int(point.y * height)

        points.append((x, y))

        cv2.circle(
            frame,
            (x, y),
            2,
            (0, 255, 0),
            -1
        )

    return points


# =========================================================
# HEAD POSE ESTIMATION
# =========================================================

def estimate_head_pose(landmarks, frame):

    height, width = frame.shape[:2]

    image_points = []

    for index in LANDMARK_IDS:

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
        MODEL_POINTS,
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


# =========================================================
# HEAD DIRECTION CLASSIFICATION
# =========================================================

def get_head_direction(yaw, pitch):

    # Calibrated horizontal direction
    if yaw < -YAW_THRESHOLD:

        return "TURNED RIGHT"

    elif yaw > YAW_THRESHOLD:

        return "TURNED LEFT"

    # Calibrated vertical direction
    elif pitch > PITCH_THRESHOLD:

        return "LOOKING UP"

    elif pitch < -PITCH_THRESHOLD:

        return "LOOKING DOWN"

    return "LOOKING FORWARD"


# =========================================================
# SEND COMBINED DATA TO FLASK
# =========================================================

def send_to_flask(
    face_detected,
    ear,
    drowsiness,
    yaw,
    pitch,
    roll,
    direction,
    distracted,
    driver_status
):

    try:

        response = requests.post(
            API_URL,

            json={

                "face_detected": face_detected,

                "eye_aspect_ratio": round(ear, 3),

                "drowsiness": drowsiness,

                "yaw": round(yaw, 2) if yaw is not None else None,

                "pitch": round(pitch, 2) if pitch is not None else None,

                "roll": round(roll, 2) if roll is not None else None,

                "head_direction": direction,

                "distracted": distracted,

                "driver_status": driver_status

            },

            timeout=1
        )

        response.raise_for_status()

        print(
            f"FLASK UPDATED | "
            f"EAR: {ear:.3f} | "
            f"DROWSY: {drowsiness} | "
            f"HEAD: {direction} | "
            f"DISTRACTED: {distracted} | "
            f"STATUS: {driver_status}"
        )

    except requests.RequestException as error:

        print("Flask connection error:", error)


# =========================================================
# TEXT DISPLAY FUNCTION
# =========================================================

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


# =========================================================
# MEDIAPIPE FACE LANDMARKER
# =========================================================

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


# =========================================================
# CAMERA CONFIGURATION
# =========================================================

camera = cv2.VideoCapture(0, cv2.CAP_MSMF)

if not camera.isOpened():

    detector.close()

    raise RuntimeError("Webcam could not be opened")


# =========================================================
# START SYSTEM
# =========================================================

print("==========================================")
print("       SENTRA ROVER STARTED")
print("==========================================")

print("Eye monitoring: ACTIVE")
print("Head pose estimation: ACTIVE")
print("Distraction detection: ACTIVE")
print("Flask API:", API_URL)

print("Press Q to exit")


# =========================================================
# MAIN CAMERA LOOP
# =========================================================

try:

    while True:

        success, frame = camera.read()

        if not success:

            print("Camera frame could not be read")
            break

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

        timestamp = time.monotonic_ns() // 1_000_000

        result = detector.detect_for_video(
            mp_image,
            timestamp
        )


        # =================================================
        # FACE DETECTED
        # =================================================

        if result.face_landmarks:

            landmarks = result.face_landmarks[0]

            draw_text(
                frame,
                "FACE DETECTED",
                (20, 35),
                (0, 255, 0)
            )


            # =============================================
            # EYE MONITORING
            # =============================================

            left_points = get_eye_points(
                landmarks,
                LEFT_EYE,
                width,
                height,
                frame
            )

            right_points = get_eye_points(
                landmarks,
                RIGHT_EYE,
                width,
                height,
                frame
            )

            left_ear = calculate_ear(left_points)

            right_ear = calculate_ear(right_points)

            ear = (left_ear + right_ear) / 2.0


            # =============================================
            # DROWSINESS DETECTION
            # =============================================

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


            # =============================================
            # HEAD POSE ESTIMATION
            # =============================================

            pose = estimate_head_pose(
                landmarks,
                frame
            )

            yaw = None
            pitch = None
            roll = None

            direction = "UNAVAILABLE"

            if pose is not None:

                yaw, pitch, roll = pose

                direction = get_head_direction(
                    yaw,
                    pitch
                )


                # =========================================
                # DISTRACTION DETECTION
                # =========================================

                if direction == "LOOKING FORWARD":

                    distraction_start_time = None
                    is_distracted = False

                else:

                    if distraction_start_time is None:

                        distraction_start_time = current_time

                    elapsed_time = (
                        current_time - distraction_start_time
                    )

                    if elapsed_time >= DISTRACTION_TIME:

                        is_distracted = True

            else:

                # Invalid pose must not retain old timer
                distraction_start_time = None
                is_distracted = False


            # =============================================
            # COMBINED DRIVER STATUS
            # =============================================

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

            elif direction == "LOOKING FORWARD":

                driver_status = "ATTENTIVE"

                status_color = (0, 255, 0)

            else:

                driver_status = "MONITORING"

                status_color = (0, 165, 255)


            # =============================================
            # DISPLAY EAR
            # =============================================

            draw_text(
                frame,
                f"EAR: {ear:.3f}",
                (20, 75),
                (255, 255, 0)
            )


            # =============================================
            # DISPLAY EYE STATUS
            # =============================================

            eye_status = "DROWSY" if drowsy else "EYES NORMAL"

            eye_color = (0, 0, 255) if drowsy else (0, 255, 0)

            draw_text(
                frame,
                f"EYE STATUS: {eye_status}",
                (20, 110),
                eye_color
            )


            # =============================================
            # DISPLAY HEAD POSE
            # =============================================

            if pose is not None:

                draw_text(
                    frame,
                    f"YAW: {yaw:.1f} deg",
                    (20, 150),
                    (255, 255, 0)
                )

                draw_text(
                    frame,
                    f"PITCH: {pitch:.1f} deg",
                    (20, 185),
                    (255, 255, 0)
                )

                draw_text(
                    frame,
                    f"ROLL: {roll:.1f} deg",
                    (20, 220),
                    (255, 255, 0)
                )

                draw_text(
                    frame,
                    f"HEAD: {direction}",
                    (20, 255),
                    (255, 255, 255)
                )

            else:

                draw_text(
                    frame,
                    "HEAD POSE: UNAVAILABLE",
                    (20, 150),
                    (0, 0, 255)
                )


            # =============================================
            # DISTRACTION COUNTDOWN
            # =============================================

            if distraction_start_time is not None:

                elapsed_time = (
                    current_time - distraction_start_time
                )

                remaining = max(
                    0,
                    DISTRACTION_TIME - elapsed_time
                )

                if not is_distracted:

                    draw_text(
                        frame,
                        f"DISTRACTION IN: {remaining:.1f}s",
                        (20, 295),
                        (0, 165, 255)
                    )

                else:

                    draw_text(
                        frame,
                        "DISTRACTION WARNING!",
                        (20, 295),
                        (0, 0, 255)
                    )


            # =============================================
            # FINAL DRIVER STATUS
            # =============================================

            draw_text(
                frame,
                f"DRIVER: {driver_status}",
                (20, 340),
                status_color,
                0.75
            )


            # =============================================
            # SEND COMBINED DATA TO FLASK
            # =============================================

            if current_time - last_api_update >= API_UPDATE_INTERVAL:

                send_to_flask(
                    True,
                    ear,
                    drowsy,
                    yaw,
                    pitch,
                    roll,
                    direction,
                    is_distracted,
                    driver_status
                )

                last_api_update = current_time


        # =================================================
        # NO FACE DETECTED
        # =================================================

        else:

            eyes_closed_start = None
            drowsy = False

            distraction_start_time = None
            is_distracted = False

            driver_status = "UNAVAILABLE"

            draw_text(
                frame,
                "NO FACE DETECTED",
                (20, 40),
                (0, 0, 255),
                0.8
            )

            draw_text(
                frame,
                "EYE STATUS: UNAVAILABLE",
                (20, 80),
                (0, 0, 255)
            )

            draw_text(
                frame,
                "HEAD STATUS: UNAVAILABLE",
                (20, 115),
                (0, 0, 255)
            )

            draw_text(
                frame,
                "DRIVER STATUS: UNAVAILABLE",
                (20, 155),
                (0, 0, 255)
            )


            # Send missing-face state to Flask
            if current_time - last_api_update >= API_UPDATE_INTERVAL:

                send_to_flask(
                    False,
                    0.0,
                    False,
                    None,
                    None,
                    None,
                    "UNAVAILABLE",
                    False,
                    "UNAVAILABLE"
                )

                last_api_update = current_time


        # =================================================
        # CAMERA WINDOW
        # =================================================

        cv2.imshow(
            WINDOW_NAME,
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):

            break


# =========================================================
# CLEANUP
# =========================================================

finally:

    camera.release()

    cv2.destroyAllWindows()

    detector.close()

    print("==========================================")
    print("SENTRA ROVER STOPPED")
    print("Camera closed")
    print("==========================================")
