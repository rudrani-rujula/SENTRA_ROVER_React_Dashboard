import cv2

print("SENTRA ROVER - CAMERA DETECTION")
print("--------------------------------")

for index in range(10):
    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW)

    if camera.isOpened():
        success, frame = camera.read()

        if success:
            height, width = frame.shape[:2]
            print(f"Camera {index}: WORKING ({width}x{height})")
        else:
            print(f"Camera {index}: OPENED BUT NO FRAME")

        camera.release()
    else:
        print(f"Camera {index}: NOT AVAILABLE")