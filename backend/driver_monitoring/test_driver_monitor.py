
from driver_monitoring.driver_monitor import DriverMonitor

monitor = DriverMonitor()

# Illustrative open-eye landmarks
open_eye = [
    (10, 20), (15, 15), (25, 15),
    (30, 20), (25, 25), (15, 25)
]

# Illustrative closed-eye landmarks
closed_eye = [
    (10, 20), (15, 19), (25, 19),
    (30, 20), (25, 21), (15, 21)
]

test_frames = [
    (open_eye, 5, 2, 0.0),
    (closed_eye, 5, 2, 0.1),
    (closed_eye, 5, 2, 0.8),
    (closed_eye, 5, 2, 1.7),
    (open_eye, 30, 3, 2.0),
    (open_eye, 30, 3, 2.8),
    (open_eye, 30, 3, 3.6),
    (open_eye, 5, 2, 3.7)
]

print("SENTRA ROVER - DRIVER MONITORING")
print("--------------------------------")

for eye, yaw, pitch, timestamp in test_frames:

    result = monitor.process_frame(
        eye, yaw, pitch, timestamp
    )

    print(result)
