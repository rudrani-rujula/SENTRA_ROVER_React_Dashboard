
import cv2

cap = cv2.VideoCapture(3, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Cannot open DroidCam camera")
    exit()

print("DroidCam connected! Press Q to exit.")

while True:
    ret, frame = cap.read()

    if not ret:
        print("Frame not received")
        break

    cv2.imshow("SENTRA ROVER - Road Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
