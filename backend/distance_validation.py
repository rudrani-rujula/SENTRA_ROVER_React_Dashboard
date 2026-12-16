
"""
SENTRA ROVER - Real-World Distance Validation Module

Compares camera-estimated distances with manually measured
distances and calculates measurement error.

This module does not change the camera or YOLO service.
"""

import csv
import math
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "distance_validation_data.csv"

CSV_FIELDS = [
    "timestamp",
    "object_class",
    "actual_distance_m",
    "estimated_distance_m",
    "absolute_error_m",
    "percentage_error",
    "notes",
]


def ensure_data_file():
    """Create the CSV file with headers if it does not exist."""
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            writer.writeheader()


def add_validation_sample(
    actual_distance_m,
    estimated_distance_m,
    object_class="person",
    notes=""
):
    """
    Save one comparison between actual and estimated distance.

    Both distances must be positive numbers, measured in metres.
    """

    try:
        actual = float(actual_distance_m)
        estimated = float(estimated_distance_m)
    except (TypeError, ValueError):
        raise ValueError("Distances must be valid numbers.")

    if not math.isfinite(actual) or not math.isfinite(estimated):
        raise ValueError("Distances must be finite numbers.")

    if actual <= 0 or estimated <= 0:
        raise ValueError("Distances must be greater than zero.")

    absolute_error = abs(estimated - actual)
    percentage_error = (absolute_error / actual) * 100

    sample = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "object_class": str(object_class).strip() or "unknown",
        "actual_distance_m": round(actual, 4),
        "estimated_distance_m": round(estimated, 4),
        "absolute_error_m": round(absolute_error, 4),
        "percentage_error": round(percentage_error, 2),
        "notes": str(notes).strip(),
    }

    ensure_data_file()

    with DATA_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writerow(sample)

    return {
        "success": True,
        "message": "Validation sample saved.",
        "sample": sample,
    }


def get_validation_samples():
    """Read all saved validation samples."""
    ensure_data_file()

    with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def calculate_validation_metrics():
    """Calculate error metrics from all saved samples."""

    samples = get_validation_samples()

    if not samples:
        return {
            "success": True,
            "status": "NO_DATA",
            "sample_count": 0,
            "message": "No validation samples have been recorded yet.",
        }

    actual_values = [
        float(sample["actual_distance_m"]) for sample in samples
    ]

    estimated_values = [
        float(sample["estimated_distance_m"]) for sample in samples
    ]

    errors = [
        estimated - actual
        for actual, estimated in zip(actual_values, estimated_values)
    ]

    absolute_errors = [abs(error) for error in errors]

    mae = sum(absolute_errors) / len(absolute_errors)

    rmse = math.sqrt(
        sum(error ** 2 for error in errors) / len(errors)
    )

    mean_percentage_error = sum(
        (abs(error) / actual) * 100
        for error, actual in zip(errors, actual_values)
    ) / len(errors)

    mean_bias = sum(errors) / len(errors)

    return {
        "success": True,
        "status": "METRICS_AVAILABLE",
        "sample_count": len(samples),
        "mean_absolute_error_m": round(mae, 4),
        "root_mean_squared_error_m": round(rmse, 4),
        "mean_absolute_percentage_error": round(
            mean_percentage_error, 2
        ),
        "mean_bias_m": round(mean_bias, 4),
        "message": (
            "Metrics describe the recorded samples only. "
            "They do not certify real-world safety or accuracy."
        ),
    }


if __name__ == "__main__":
    print("\nSENTRA ROVER - DISTANCE VALIDATION")
    print("----------------------------------")

    print("1. Add a measured sample")
    print("2. View validation metrics")

    choice = input("\nChoose 1 or 2: ").strip()

    if choice == "1":
        try:
            actual = input("Actual measured distance (metres): ")
            estimated = input("Camera estimated distance (metres): ")
            object_class = input("Object class (person/car/etc.): ")
            notes = input("Notes (optional): ")

            result = add_validation_sample(
                actual,
                estimated,
                object_class or "person",
                notes,
            )

            print("\n", result["message"])
            print(result["sample"])

        except ValueError as error:
            print("\nInput error:", error)

    elif choice == "2":
        print("\n", calculate_validation_metrics())

    else:
        print("\nInvalid choice.")
