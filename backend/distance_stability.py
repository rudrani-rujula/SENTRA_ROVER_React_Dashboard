
"""
SENTRA ROVER - Distance Stability & Filtering Engine

Features:
- Moving average smoothing
- Sudden jump rejection
- Temporary missed-detection handling
- Independent tracking for each object ID

Experimental software module. Not safety-certified.
"""

from collections import deque
from math import isfinite


class DistanceStability:
    def __init__(
        self,
        window_size=5,
        max_jump_meters=2.0,
        max_missed_frames=5
    ):
        if window_size < 1:
            raise ValueError("window_size must be at least 1.")

        if max_jump_meters <= 0:
            raise ValueError("max_jump_meters must be positive.")

        if max_missed_frames < 0:
            raise ValueError("max_missed_frames cannot be negative.")

        self.window_size = window_size
        self.max_jump_meters = max_jump_meters
        self.max_missed_frames = max_missed_frames

        self.objects = {}

    def update(self, object_id, distance_meters):
        """Update one object's distance reading."""

        if object_id is None:
            raise ValueError("object_id is required.")

        try:
            distance = float(distance_meters)
        except (TypeError, ValueError):
            raise ValueError("Distance must be a valid number.")

        if not isfinite(distance) or distance <= 0:
            raise ValueError("Distance must be a positive finite number.")

        if object_id not in self.objects:
            self.objects[object_id] = {
                "readings": deque(maxlen=self.window_size),
                "last_stable_distance": None,
                "missed_frames": 0,
                "rejected_readings": 0,
            }

        state = self.objects[object_id]
        previous = state["last_stable_distance"]

        # Reject an unusually large jump from the previous stable value.
        if (
            previous is not None
            and abs(distance - previous) > self.max_jump_meters
        ):
            state["rejected_readings"] += 1

            return {
                "object_id": object_id,
                "raw_distance_m": round(distance, 3),
                "stable_distance_m": round(previous, 3),
                "status": "OUTLIER_REJECTED",
                "rejected_readings": state["rejected_readings"],
            }

        state["readings"].append(distance)
        stable_distance = sum(state["readings"]) / len(state["readings"])

        state["last_stable_distance"] = stable_distance
        state["missed_frames"] = 0

        return {
            "object_id": object_id,
            "raw_distance_m": round(distance, 3),
            "stable_distance_m": round(stable_distance, 3),
            "status": "STABLE" if len(state["readings"]) > 1 else "INITIALIZED",
            "rejected_readings": state["rejected_readings"],
        }

    def mark_missing(self, object_id):
        """Handle a frame in which this object was not detected."""

        if object_id not in self.objects:
            return {
                "object_id": object_id,
                "status": "UNKNOWN_OBJECT",
                "stable_distance_m": None,
            }

        state = self.objects[object_id]
        state["missed_frames"] += 1

        if state["missed_frames"] <= self.max_missed_frames:
            return {
                "object_id": object_id,
                "status": "TEMPORARILY_MISSING",
                "stable_distance_m": round(
                    state["last_stable_distance"], 3
                ),
                "missed_frames": state["missed_frames"],
            }

        return {
            "object_id": object_id,
            "status": "LOST",
            "stable_distance_m": None,
            "missed_frames": state["missed_frames"],
        }

    def remove_object(self, object_id):
        """Remove an object's tracking history."""
        self.objects.pop(object_id, None)

    def reset(self):
        """Clear all tracked objects."""
        self.objects.clear()


if __name__ == "__main__":
    engine = DistanceStability(
        window_size=5,
        max_jump_meters=2.0,
        max_missed_frames=5
    )

    print("\nSENTRA ROVER - DISTANCE STABILITY TEST")
    print("-------------------------------------")

    test_readings = [5.0, 5.2, 4.9, 5.1, 5.0, 12.0]

    for reading in test_readings:
        result = engine.update("person_1", reading)
        print(result)

    print("\nTesting missed detection:")

    for _ in range(6):
        print(engine.mark_missing("person_1"))
