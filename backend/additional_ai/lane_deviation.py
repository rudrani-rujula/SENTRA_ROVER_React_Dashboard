
import cv2
import numpy as np


class LaneDeviationDetector:

    def __init__(
        self,
        warning_threshold=0.75,
        departure_threshold=0.95,
        roi_start=0.65,
        minimum_pixels=20
    ):
        """
        Args:
            warning_threshold: Boundary proximity threshold.
            departure_threshold: Very-close boundary threshold.
            roi_start: Fraction of image height used for analysis.
            minimum_pixels: Minimum pixels required to detect a boundary.
        """

        self.warning_threshold = warning_threshold
        self.departure_threshold = departure_threshold
        self.roi_start = roi_start
        self.minimum_pixels = minimum_pixels

    def detect_deviation(self, lane_mask):

        # ------------------------------------------------
        # 1. Validate input
        # ------------------------------------------------

        if lane_mask is None:
            return self._unknown_status("Lane mask is missing")

        if not isinstance(lane_mask, np.ndarray):
            return self._unknown_status("Invalid lane mask format")

        if lane_mask.size == 0 or lane_mask.ndim != 2:
            return self._unknown_status("Invalid lane mask dimensions")

        height, width = lane_mask.shape

        if width < 2 or height < 2:
            return self._unknown_status("Lane mask is too small")

        # ------------------------------------------------
        # 2. Extract lower image region
        # ------------------------------------------------

        roi_top = int(height * self.roi_start)
        roi = lane_mask[roi_top:, :]

        ys, xs = np.where(roi > 0)

        if len(xs) < self.minimum_pixels:
            return self._unknown_status(
                "Insufficient lane markings detected"
            )

        # ------------------------------------------------
        # 3. Separate left and right lane markings
        # ------------------------------------------------

        image_center = width / 2

        left_pixels = xs[xs < image_center]
        right_pixels = xs[xs >= image_center]

        if (
            len(left_pixels) < self.minimum_pixels
            or len(right_pixels) < self.minimum_pixels
        ):
            return self._unknown_status(
                "Both lane boundaries could not be detected"
            )

        # Estimate approximate boundary positions.
        left_boundary = float(np.median(left_pixels))
        right_boundary = float(np.median(right_pixels))

        # ------------------------------------------------
        # 4. Calculate lane centre
        # ------------------------------------------------

        lane_width = right_boundary - left_boundary

        if lane_width <= 0:
            return self._unknown_status("Invalid lane boundary positions")

        lane_center = (left_boundary + right_boundary) / 2

        # Assume the camera is approximately centred
        # relative to the vehicle.
        vehicle_center = image_center

        # Positive offset means vehicle centre is to the
        # right of the estimated lane centre.
        offset = vehicle_center - lane_center

        normalized_offset = offset / (lane_width / 2)

        # ------------------------------------------------
        # 5. Determine lane position
        # ------------------------------------------------

        if normalized_offset < -0.15:
            position = "left"
        elif normalized_offset > 0.15:
            position = "right"
        else:
            position = "centered"

        # ------------------------------------------------
        # 6. Calculate proximity to lane boundaries
        # ------------------------------------------------

        left_distance = (
            vehicle_center - left_boundary
        ) / lane_width

        right_distance = (
            right_boundary - vehicle_center
        ) / lane_width

        nearest_boundary_distance = min(
            left_distance,
            right_distance
        )

        warning = "Safe"
        deviation = False

        if nearest_boundary_distance <= 0:
            warning = "Lane boundary crossed"
            deviation = True

        elif nearest_boundary_distance <= (
            1 - self.departure_threshold
        ):
            warning = "Critical: Very close to lane boundary"
            deviation = True

        elif nearest_boundary_distance <= (
            1 - self.warning_threshold
        ):
            warning = "Warning: Approaching lane boundary"
            deviation = True

        # ------------------------------------------------
        # 7. Return results
        # ------------------------------------------------

        return {
            "position": position,
            "warning": warning,
            "deviation": deviation,
            "offset": float(offset),
            "normalized_offset": float(normalized_offset),
            "lane_center": float(lane_center),
            "left_boundary": left_boundary,
            "right_boundary": right_boundary,
            "lane_width": float(lane_width),
            "left_distance": float(left_distance),
            "right_distance": float(right_distance)
        }

    @staticmethod
    def _unknown_status(message):

        return {
            "position": "unknown",
            "warning": message,
            "deviation": False,
            "offset": None,
            "normalized_offset": None,
            "lane_center": None,
            "left_boundary": None,
            "right_boundary": None,
            "lane_width": None,
            "left_distance": None,
            "right_distance": None
        }
