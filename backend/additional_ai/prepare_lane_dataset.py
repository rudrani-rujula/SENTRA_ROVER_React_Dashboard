
import os
import random
import shutil

# SENTRA ROVER - DATASET PREPARATION

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "road_dataset")

SOURCE_DIR = os.path.join(DATASET_DIR, "selected_images")

SPLITS = {
    "train": 0.70,
    "validation": 0.20,
    "test": 0.10
}

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")

random.seed(42)

# Create required folders
for split in SPLITS:
    os.makedirs(
        os.path.join(DATASET_DIR, "images", split),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(DATASET_DIR, "annotations", split),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(DATASET_DIR, "masks", split),
        exist_ok=True
    )

if not os.path.isdir(SOURCE_DIR):
    print("Create this folder first:", SOURCE_DIR)
    raise SystemExit

images = [
    name for name in os.listdir(SOURCE_DIR)
    if name.lower().endswith(IMAGE_EXTENSIONS)
]

if not images:
    print("No reviewed images found in selected_images.")
    raise SystemExit

random.shuffle(images)

total = len(images)

train_end = int(total * 0.70)
validation_end = train_end + int(total * 0.20)

groups = {
    "train": images[:train_end],
    "validation": images[train_end:validation_end],
    "test": images[validation_end:]
}

for split, filenames in groups.items():

    destination = os.path.join(
        DATASET_DIR, "images", split
    )

    for filename in filenames:

        source_path = os.path.join(SOURCE_DIR, filename)
        destination_path = os.path.join(destination, filename)

        shutil.copy2(source_path, destination_path)

    print(f"{split}: {len(filenames)} images")

print("\nDataset image split completed.")
print("Original images remain unchanged.")
print("Annotations and masks still need to be created.")
