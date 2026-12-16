
from camera_calibration import (
    get_calibration_status,
    validate_calibration
)

print("SENTRA ROVER - Camera Calibration Test")
print("-" * 45)

# Test 1: Initial calibration status
status = get_calibration_status()
print("\nTest 1 - Initial Status:")
print(status)

# Test 2: Reject invalid calibration
invalid_data = {
    "image_width": None,
    "image_height": None,
    "focal_length_pixels": None
}

valid, message = validate_calibration(invalid_data)

print("\nTest 2 - Invalid Calibration:")
print("Valid:", valid)
print("Message:", message)

# Test 3: Accept structurally valid parameters
# These are test values only, NOT real camera calibration.
test_data = {
    "image_width": 1280,
    "image_height": 720,
    "focal_length_pixels": 800
}

valid, message = validate_calibration(test_data)

print("\nTest 3 - Validation Logic:")
print("Valid:", valid)
print("Message:", message)

print("\nCalibration module test completed.")
