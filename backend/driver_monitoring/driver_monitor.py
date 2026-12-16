
from driver_monitoring.ear import calculate_ear
from driver_monitoring.drowsiness import DrowsinessDetector
from driver_monitoring.distraction import DistractionDetector


class DriverMonitor:

    def __init__(self):

        # Initialize drowsiness detector
        self.drowsiness_detector = DrowsinessDetector(
            ear_threshold=0.25,
            closed_duration=1.5
        )

        # Initialize distraction detector
        self.distraction_detector = DistractionDetector(
            yaw_threshold=25,
            pitch_threshold=20,
            look_away_duration=1.5
        )

    def process_frame(self, eye_points, yaw, pitch, timestamp):

        # 1. Calculate EAR
        ear = calculate_ear(eye_points)

        # 2. Detect drowsiness
        drowsiness_result = self.drowsiness_detector.update(
            ear, timestamp
        )

        # 3. Detect distraction
        distraction_result = self.distraction_detector.update(
            yaw, pitch, timestamp
        )

        # 4. Determine driver status
        if drowsiness_result["drowsiness"]:
            driver_status = "DROWSY"

        elif distraction_result["distraction"]:
            driver_status = "DISTRACTED"

        else:
            driver_status = "NORMAL"

        # 5. Return complete monitoring results
        return {
            "eye_aspect_ratio": drowsiness_result["ear"],
            "drowsiness": drowsiness_result["drowsiness"],
            "drowsiness_status": drowsiness_result["status"],
            "distraction": distraction_result["distraction"],
            "driver_status": driver_status
        }
