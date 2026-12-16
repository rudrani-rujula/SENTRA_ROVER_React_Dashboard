import cv2
import numpy as np

# ==================================================
# SENTRA ROVER - ADVANCED LANE DETECTION V2
# Forward-facing windshield / dashcam camera
# ==================================================

CAMERA_INDEX = 3
CAMERA_BACKEND = cv2.CAP_DSHOW

FRAME_WIDTH = 800
FRAME_HEIGHT = 450

# Camera orientation:
# 0 = normal, 1 = rotate clockwise,
# 2 = rotate 180 degrees, 3 = rotate counter-clockwise
CAMERA_ROTATION = 0

# Lane detection settings
ROI_TOP = 0.48
WINDOWS = 9
WINDOW_MARGIN = 75
MIN_PIXELS = 25

# Expected lane width in pixels at the bottom of the image.
# This is a broad sanity range, not a camera calibration.
MIN_LANE_WIDTH = 140
MAX_LANE_WIDTH = 700

# Temporal smoothing
SMOOTHING = 0.25
MAX_MISSING_FRAMES = 5

previous_left_fit = None
previous_right_fit = None

left_missing_frames = 0
right_missing_frames = 0


# ==================================================
# CAMERA FRAME ORIENTATION
# ==================================================

def correct_camera_orientation(frame):

    if CAMERA_ROTATION == 1:
        frame = cv2.rotate(
            frame, cv2.ROTATE_90_CLOCKWISE
        )

    elif CAMERA_ROTATION == 2:
        frame = cv2.rotate(
            frame, cv2.ROTATE_180
        )

    elif CAMERA_ROTATION == 3:
        frame = cv2.rotate(
            frame, cv2.ROTATE_90_COUNTERCLOCKWISE
        )

    return frame


# ==================================================
# ROAD REGION MASK
# ==================================================

def region_of_interest(image):

    height, width = image.shape[:2]

    mask = np.zeros_like(image)

    polygon = np.array([[
        (int(width * 0.03), height - 1),
        (int(width * 0.25), int(height * ROI_TOP)),
        (int(width * 0.75), int(height * ROI_TOP)),
        (int(width * 0.97), height - 1)
    ]], dtype=np.int32)

    cv2.fillPoly(mask, polygon, 255)

    return cv2.bitwise_and(image, mask)


# ==================================================
# WHITE AND YELLOW LANE MARKING DETECTION
# ==================================================

def detect_lane_markings(frame):

    hsv = cv2.cvtColor(
        frame, cv2.COLOR_BGR2HSV
    )

    # White lane markings
    white_lower = np.array([0, 0, 155])
    white_upper = np.array([180, 100, 255])

    white_mask = cv2.inRange(
        hsv, white_lower, white_upper
    )

    # Yellow lane markings
    yellow_lower = np.array([12, 65, 75])
    yellow_upper = np.array([42, 255, 255])

    yellow_mask = cv2.inRange(
        hsv, yellow_lower, yellow_upper
    )

    color_mask = cv2.bitwise_or(
        white_mask, yellow_mask
    )

    # Detect vertical/diagonal edges
    gray = cv2.cvtColor(
        frame, cv2.COLOR_BGR2GRAY
    )

    gray = cv2.GaussianBlur(
        gray, (5, 5), 0
    )

    sobel_x = cv2.Sobel(
        gray,
        cv2.CV_64F,
        1,
        0,
        ksize=3
    )

    abs_sobel = np.absolute(sobel_x)

    max_value = np.max(abs_sobel)

    if max_value > 0:
        scaled_sobel = np.uint8(
            255 * abs_sobel / max_value
        )
    else:
        scaled_sobel = np.zeros_like(gray)

    gradient_mask = cv2.inRange(
        scaled_sobel, 25, 255
    )

    # Canny edges
    edges = cv2.Canny(
        gray, 50, 150
    )

    combined = cv2.bitwise_or(
        color_mask, gradient_mask
    )

    combined = cv2.bitwise_or(
        combined, edges
    )

    # Remove isolated noise and connect small gaps
    kernel = np.ones((3, 3), np.uint8)

    combined = cv2.morphologyEx(
        combined,
        cv2.MORPH_CLOSE,
        kernel
    )

    combined = region_of_interest(
        combined
    )

    return combined, edges


# ==================================================
# SLIDING WINDOW POLYNOMIAL FITTING
# ==================================================

def find_lane_pixels(binary):

    height, width = binary.shape

    histogram = np.sum(
        binary[height // 2:, :],
        axis=0
    )

    midpoint = width // 2

    left_base = np.argmax(
        histogram[:midpoint]
    )

    right_base = midpoint + np.argmax(
        histogram[midpoint:]
    )

    nonzero_y, nonzero_x = binary.nonzero()

    window_height = height // WINDOWS

    left_current = left_base
    right_current = right_base

    left_indices = []
    right_indices = []

    for window in range(WINDOWS):

        y_low = height - (window + 1) * window_height
        y_high = height - window * window_height

        left_low = left_current - WINDOW_MARGIN
        left_high = left_current + WINDOW_MARGIN

        right_low = right_current - WINDOW_MARGIN
        right_high = right_current + WINDOW_MARGIN

        good_left = (
            (nonzero_y >= y_low)
            & (nonzero_y < y_high)
            & (nonzero_x >= left_low)
            & (nonzero_x < left_high)
        ).nonzero()[0]

        good_right = (
            (nonzero_y >= y_low)
            & (nonzero_y < y_high)
            & (nonzero_x >= right_low)
            & (nonzero_x < right_high)
        ).nonzero()[0]

        left_indices.append(good_left)
        right_indices.append(good_right)

        if len(good_left) > MIN_PIXELS:
            left_current = int(
                np.mean(nonzero_x[good_left])
            )

        if len(good_right) > MIN_PIXELS:
            right_current = int(
                np.mean(nonzero_x[good_right])
            )

    left_indices = np.concatenate(left_indices)
    right_indices = np.concatenate(right_indices)

    left_x = nonzero_x[left_indices]
    left_y = nonzero_y[left_indices]

    right_x = nonzero_x[right_indices]
    right_y = nonzero_y[right_indices]

    return (
        left_x, left_y,
        right_x, right_y
    )


def fit_lane_polynomial(frame, binary):

    height, width = binary.shape

    (
        left_x, left_y,
        right_x, right_y
    ) = find_lane_pixels(binary)

    left_fit = None
    right_fit = None

    # Fit x = a*y^2 + b*y + c
    if len(left_x) >= 100:
        try:
            left_fit = np.polyfit(
                left_y, left_x, 2
            )
        except (ValueError, np.linalg.LinAlgError):
            left_fit = None

    if len(right_x) >= 100:
        try:
            right_fit = np.polyfit(
                right_y, right_x, 2
            )
        except (ValueError, np.linalg.LinAlgError):
            right_fit = None

    # Validate bottom positions and lane width
    y_bottom = height - 1

    if left_fit is not None:
        left_bottom = np.polyval(
            left_fit, y_bottom
        )

        if left_bottom >= width * 0.65 or left_bottom < 0:
            left_fit = None

    if right_fit is not None:
        right_bottom = np.polyval(
            right_fit, y_bottom
        )

        if right_bottom <= width * 0.35 or right_bottom >= width:
            right_fit = None

    # If both sides are found, check their separation
    if left_fit is not None and right_fit is not None:

        left_bottom = np.polyval(
            left_fit, y_bottom
        )

        right_bottom = np.polyval(
            right_fit, y_bottom
        )

        lane_width = right_bottom - left_bottom

        if not (
            MIN_LANE_WIDTH <= lane_width <= MAX_LANE_WIDTH
        ):
            # Reject the less reliable side
            if len(left_x) < len(right_x):
                left_fit = None
            else:
                right_fit = None

    return left_fit, right_fit


# ==================================================
# TEMPORAL SMOOTHING
# ==================================================

def smooth_fit(current_fit, previous_fit):

    if current_fit is None:
        return previous_fit

    if previous_fit is None:
        return current_fit

    return (
        SMOOTHING * current_fit
        + (1.0 - SMOOTHING) * previous_fit
    )


# ==================================================
# DRAW CURVED LANE BOUNDARIES
# ==================================================

def draw_lane_overlay(
    frame,
    left_fit,
    right_fit,
    left_detected,
    right_detected
):

    height, width = frame.shape[:2]

    output = frame.copy()
    overlay = np.zeros_like(frame)

    plot_y = np.linspace(
        int(height * ROI_TOP),
        height - 1,
        50
    )

    left_points = None
    right_points = None

    if left_fit is not None:
        left_x = np.polyval(
            left_fit, plot_y
        )

        left_points = np.column_stack((
            np.clip(left_x, 0, width - 1),
            plot_y
        )).astype(np.int32)

        cv2.polylines(
            overlay,
            [left_points],
            False,
            (0, 255, 0) if left_detected else (0, 165, 255),
            5
        )

    if right_fit is not None:
        right_x = np.polyval(
            right_fit, plot_y
        )

        right_points = np.column_stack((
            np.clip(right_x, 0, width - 1),
            plot_y
        )).astype(np.int32)

        cv2.polylines(
            overlay,
            [right_points],
            False,
            (0, 255, 0) if right_detected else (0, 165, 255),
            5
        )

    # Fill lane area only when both boundaries
    # were detected in the current frame.
    if (
        left_detected
        and right_detected
        and left_points is not None
        and right_points is not None
    ):

        polygon = np.vstack((
            left_points,
            right_points[::-1]
        ))

        cv2.fillPoly(
            overlay,
            [polygon],
            (0, 100, 0)
        )

    output = cv2.addWeighted(
        output, 1.0,
        overlay, 0.30,
        0
    )

    return output


# ==================================================
# LANE CENTRE AND CAMERA OFFSET ESTIMATION
# ==================================================

def calculate_lane_offset(
    frame,
    left_fit,
    right_fit
):

    height, width = frame.shape[:2]

    if left_fit is None or right_fit is None:
        return None

    y_bottom = height - 1

    left_x = np.polyval(
        left_fit, y_bottom
    )

    right_x = np.polyval(
        right_fit, y_bottom
    )

    lane_center = (
        left_x + right_x
    ) / 2

    image_center = width / 2

    # Positive: estimated lane centre is right
    # of the image centre.
    offset = lane_center - image_center

    return offset


# ==================================================
# MAIN LANE DETECTION FUNCTION
# ==================================================

def detect_lane_lines(frame):

    global previous_left_fit
    global previous_right_fit
    global left_missing_frames
    global right_missing_frames

    binary, edges = detect_lane_markings(
        frame
    )

    current_left, current_right = fit_lane_polynomial(
        frame, binary
    )

    left_detected = current_left is not None
    right_detected = current_right is not None

    # Update left lane history
    if left_detected:
        previous_left_fit = smooth_fit(
            current_left, previous_left_fit
        )
        left_missing_frames = 0
    else:
        left_missing_frames += 1

        if left_missing_frames > MAX_MISSING_FRAMES:
            previous_left_fit = None

    # Update right lane history
    if right_detected:
        previous_right_fit = smooth_fit(
            current_right, previous_right_fit
        )
        right_missing_frames = 0
    else:
        right_missing_frames += 1

        if right_missing_frames > MAX_MISSING_FRAMES:
            previous_right_fit = None

    # Use recent history briefly, but report missing
    # boundaries as missing rather than confirmed.
    left_fit = previous_left_fit
    right_fit = previous_right_fit

    output = draw_lane_overlay(
        frame,
        left_fit,
        right_fit,
        left_detected,
        right_detected
    )

    offset = None

    if left_detected and right_detected:
        offset = calculate_lane_offset(
            frame,
            current_left,
            current_right
        )

    if left_detected and right_detected:
        status = "BOTH BOUNDARIES DETECTED"
    elif left_detected or right_detected:
        status = "PARTIAL LANE DETECTION"
    else:
        status = "LANE UNCERTAIN - DRIVE CAREFULLY"

    return output, edges, binary, status, offset


# ==================================================
# MAIN CAMERA LOOP
# ==================================================

camera = cv2.VideoCapture(
    CAMERA_INDEX,
    CAMERA_BACKEND
)

if not camera.isOpened():
    raise RuntimeError(
        f"Road camera {CAMERA_INDEX} could not be opened. "
        "Check DroidCam and camera index."
    )

camera.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    FRAME_WIDTH
)

camera.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    FRAME_HEIGHT
)

print("======================================")
print("SENTRA ROVER - DASHCAM LANE DETECTION")
print("Camera index:", CAMERA_INDEX)
print("Press Q to exit")
print("======================================")

try:

    while True:

        success, frame = camera.read()

        if not success:
            print("Unable to read camera frame.")
            break

        frame = correct_camera_orientation(frame)

        frame = cv2.resize(
            frame,
            (FRAME_WIDTH, FRAME_HEIGHT)
        )

        (
            lane_output,
            edge_output,
            binary_output,
            status,
            offset
        ) = detect_lane_lines(frame)

        cv2.putText(
            lane_output,
            "SENTRA ROVER - DASHCAM AI",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )

        cv2.putText(
            lane_output,
            status,
            (20, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        if offset is not None:

            cv2.putText(
                lane_output,
                f"Lane centre offset: {offset:.1f} px",
                (20, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

        else:

            cv2.putText(
                lane_output,
                "Offset: unavailable",
                (20, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 165, 255),
                2
            )

        cv2.imshow(
            "SENTRA ROVER - LANE DETECTION",
            lane_output
        )

        cv2.imshow(
            "LANE EDGE DETECTION",
            edge_output
        )

        cv2.imshow(
            "LANE BINARY MASK",
            binary_output
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    camera.release()
    cv2.destroyAllWindows()

    print("SENTRA ROVER lane detection stopped.")