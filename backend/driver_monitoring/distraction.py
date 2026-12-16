
import time


class DistractionDetector:

    def __init__(
        self,
        yaw_threshold=25,
        pitch_threshold=20,
        look_away_duration=1.5
    ):
        # Initial example thresholds; calibrate with camera data
        self.yaw_threshold = yaw_threshold
        self.pitch_threshold = pitch_threshold
        self.look_away_duration = look_away_duration

        self.look_away_start = None
        self.distracted = False

    def update(self, yaw, pitch, timestamp=None):

        if timestamp is None:
            timestamp = time.monotonic()

        # Check whether the driver is looking away
        looking_away = (
            abs(yaw) > self.yaw_threshold
            or abs(pitch) > self.pitch_threshold
        )

        if looking_away:

            if self.look_away_start is None:
                self.look_away_start = timestamp

            elapsed = timestamp - self.look_away_start

            if elapsed >= self.look_away_duration:
                self.distracted = True

        else:
            self.look_away_start = None
            self.distracted = False

        return {
            "yaw": yaw,
            "pitch": pitch,
            "distraction": self.distracted,
            "status": "DISTRACTED" if self.distracted else "NORMAL"
        }
