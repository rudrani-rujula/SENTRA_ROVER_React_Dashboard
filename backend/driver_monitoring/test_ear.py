
from ear import calculate_ear

# Six illustrative eye landmark coordinates
eye_points = [
    (10, 20),  # p1
    (15, 15),  # p2
    (25, 15),  # p3
    (30, 20),  # p4
    (25, 25),  # p5
    (15, 25)   # p6
]

ear = calculate_ear(eye_points)

print("SENTRA ROVER - EAR TEST")
print("----------------------")
print("Eye Aspect Ratio:", ear)
