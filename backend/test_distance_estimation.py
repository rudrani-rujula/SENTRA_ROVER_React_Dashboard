
from distance_estimation import estimate_distance

print("\nSENTRA ROVER - INPUT VALIDATION TEST")
print("-" * 50)

test_cases = [
    ("car", 180, 800),
    ("unknown_object", 180, 800),
    ("car", 0, 800),
    ("car", 180, 0),
]

for name, box_width, focal_length in test_cases:
    result = estimate_distance(name, box_width, focal_length)

    print(f"\nObject: {name}")
    print(result)

print("\nVALIDATION TEST COMPLETED")
