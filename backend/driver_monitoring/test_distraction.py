
from distraction import DistractionDetector

detector = DistractionDetector(
    yaw_threshold=25,
    pitch_threshold=20,
    look_away_duration=1.5
)

print("SENTRA ROVER - DISTRACTION TEST")
print("--------------------------------")

test_data = [
    (5, 2, 0.0),
    (30, 3, 0.5),
    (32, 4, 1.0),
    (35, 5, 1.5),
    (35, 5, 2.0),
    (5, 2, 2.2)
]

for yaw, pitch, timestamp in test_data:

    result = detector.update(yaw, pitch, timestamp)

    print(result)
