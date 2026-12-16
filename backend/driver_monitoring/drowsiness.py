
import time


class DrowsinessDetector:

    def __init__(self, ear_threshold=0.25, closed_duration=1.5):

        self.ear_threshold = ear_threshold
        self.closed_duration = closed_duration

        self.eye_closed_start = None
        self.drowsy = False

    def update(self, ear, timestamp=None):

        if timestamp is None:
            timestamp = time.monotonic()

        if ear is None:
            self.reset()
            return {
                "ear": None,
                "drowsiness": False,
                "status": "NO_FACE"
            }

        if ear < self.ear_threshold:

            if self.eye_closed_start is None:
                self.eye_closed_start = timestamp

            elapsed = timestamp - self.eye_closed_start

            if elapsed >= self.closed_duration:
                self.drowsy = True

        else:
            self.reset()

        return {
            "ear": round(ear, 4),
            "drowsiness": self.drowsy,
            "status": "DROWSY" if self.drowsy else "NORMAL"
        }

    def reset(self):
        self.eye_closed_start = None
        self.drowsy = False
