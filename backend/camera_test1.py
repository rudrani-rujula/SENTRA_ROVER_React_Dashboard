
import cv2

print("SENTRA ROVER - CAMERA TEST")

for index in range(3):

    print(f"\nTesting camera index {index}")

    camera = cv2.VideoCapture(
        index,
        cv2.CAP_MSMF
    )

    if not camera.isOpened():
        print("Camera could not be opened")
        camera.release()
        continue

    success, frame = camera.read()

    if success:
        print("SUCCESS: Camera frame captured")

        cv2.imshow("SENTRA ROVER CAMERA TEST", frame)
        cv2.waitKey(2000)

        camera.release()
        cv2.destroyAllWindows()
        break

    else:
        print("Camera opened, but frame capture failed")
        camera.release()

else:
    print("\nNo working camera found.")
