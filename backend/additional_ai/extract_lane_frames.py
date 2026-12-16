
import cv2
import os

# SENTRA ROVER - VIDEO FRAME EXTRACTION

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_DIR = os.path.join(BASE_DIR, "road_dataset")

VIDEO_DIR = os.path.join(DATASET_DIR, "raw_videos")

OUTPUT_DIR = os.path.join(DATASET_DIR, "extracted_frames")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Extract one frame every 2 seconds
FRAME_INTERVAL = 2

video_files = [
    file for file in os.listdir(VIDEO_DIR)
    if file.lower().endswith((".mp4", ".avi", ".mov", ".mkv"))
]

if not video_files:
    print("No video files found in raw_videos.")
    raise SystemExit

for video_name in video_files:

    video_path = os.path.join(VIDEO_DIR, video_name)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("Could not open:", video_name)
        continue

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        print("Invalid video FPS:", video_name)
        cap.release()
        continue

    frame_interval = int(fps * FRAME_INTERVAL)

    frame_number = 0
    saved_count = 0

    video_label = os.path.splitext(video_name)[0]

    print("\nProcessing:", video_name)

    while True:

        success, frame = cap.read()

        if not success:
            break

        if frame_number % frame_interval == 0:

            output_name = (
                f"{video_label}_frame_{saved_count:04d}.jpg"
            )

            output_path = os.path.join(
                OUTPUT_DIR,
                output_name
            )

            cv2.imwrite(output_path, frame)

            saved_count += 1

        frame_number += 1

    cap.release()

    print("Frames saved:", saved_count)

print("\nFrame extraction completed.")
print("Check the extracted_frames folder.")
