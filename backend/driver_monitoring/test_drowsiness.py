
from drowsiness import DrowsinessDetector

detector = DrowsinessDetector(
    ear_threshold=0.25,
    closed_duration=1.5
)

print("SENTRA ROVER - DROWSINESS TEST")
print("--------------------------------")

# Simulated eye closure over time
test_data = [
    (0.20, 0.0),
    (0.18, 0.5),
    (0.19, 1.0),
    (0.17, 1.6),
    (0.30, 2.0)
]

for ear, timestamp in test_data:

    result = detector.update(ear, timestamp)

    print(result)
