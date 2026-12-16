
import math


def calculate_distance(point1, point2):
    """
    Calculate Euclidean distance between two facial landmarks.
    """
    return math.hypot(
        point1[0] - point2[0],
        point1[1] - point2[1]
    )


def calculate_ear(eye_points):
    """
    Calculate Eye Aspect Ratio using six eye landmarks.

    Landmark order:
    p1, p2, p3, p4, p5, p6
    """

    if len(eye_points) != 6:
        raise ValueError("Exactly six eye landmarks are required")

    p1, p2, p3, p4, p5, p6 = eye_points

    vertical_1 = calculate_distance(p2, p6)
    vertical_2 = calculate_distance(p3, p5)

    horizontal = calculate_distance(p1, p4)

    if horizontal == 0:
        raise ValueError("Invalid eye landmarks: horizontal distance is zero")

    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)

    return round(ear, 4)
