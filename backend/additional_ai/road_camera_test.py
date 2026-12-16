
import cv2

# ==================================
# SENTRA ROVER - ROAD CAMERA TEST
# ==================================

# Android phone camera through DroidCam Wi-Fi
CAMERA_INDEX = 3
CAMERA_BACKEND = cv2.CAP_DSHOW

camera = cv2.VideoCapture(
    CAMERA_INDEX,
    CAMERA_BACKEND
)

if not camera.isOpened():
    print(f"ERROR: Road camera {CAMERA_INDEX} could not be opened.")
    raise SystemExit(1)

print("SENTRA ROVER - ANDROID ROAD CAMERA TEST")
print("Camera Index:", CAMERA_INDEX)
print("Connection: DroidCam Wi-Fi")
print("Press Q to exit")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Unable to read camera frame")
            break

        frame = cv2.resize(frame, (800, 450))

        cv2.putText(
            frame,
            "ROAD CAMERA - ANDROID PHONE",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "SENTRA ROVER - ROAD CAMERA",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
    print("Road camera closed")
