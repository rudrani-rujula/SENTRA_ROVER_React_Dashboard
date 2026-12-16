
import cv2

for backend_name, backend in [
    ("MSMF", cv2.CAP_MSMF),
    ("DSHOW", cv2.CAP_DSHOW),
]:
    print(f"\nTesting {backend_name}")

    for index in [1, 2, 3]:
        cap = cv2.VideoCapture(index, backend)

        if not cap.isOpened():
            print(f"Index {index}: cannot open")
            cap.release()
            continue

        print(f"Index {index}: opened")

        for _ in range(10):
            ret, frame = cap.read()

        if ret and frame is not None:
            print(f"Index {index}: frame received")
            cv2.imshow(f"{index} - {backend_name}", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print(f"Index {index}: no frame received")

        cap.release()

cv2.destroyAllWindows()

