
import numpy as np

from lane_deviation import LaneDeviationDetector


detector = LaneDeviationDetector()

height = 450
width = 800


def create_lane_mask(left_boundary, right_boundary):
    mask = np.zeros((height, width), dtype=np.uint8)

    # Simulate two lane markings.
    mask[300:450, left_boundary - 3:left_boundary + 4] = 255
    mask[300:450, right_boundary - 3:right_boundary + 4] = 255

    return mask

test_cases = [
    ("Centered", 250, 550),
    ("Vehicle right of lane centre", 200, 500),
    ("Vehicle left of lane centre", 300, 600),
]

for name, left, right in test_cases:
    mask = create_lane_mask(left, right)

    result = detector.detect_deviation(mask)

    print(f"\nTest: {name}")
    print(f"Position: {result['position']}")
    print(f"Warning: {result['warning']}")
    print(f"Offset: {result['offset']}")
