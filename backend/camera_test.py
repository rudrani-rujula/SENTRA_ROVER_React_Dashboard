
import cv2

print("SENTRA ROVER - CAMERA TEST")

camera = cv2.VideoCapture(0, cv2.CAP_MSMF)

if not camera.isOpened():
    print("Camera could not be opened.")
    camera.release()
    raise SystemExit

print("Camera connected successfully!")
print("Press Q to close.")

while True:
    success, frame = camera.read()

    if not success:
        print("Could not read camera frame.")
        break

    frame = cv2.flip(frame, 1)

    cv2.putText(
        frame,
        "SENTRA ROVER - DRIVER MONITORING",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    cv2.imshow("SENTRA ROVER Webcam", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
print("Camera closed.")
