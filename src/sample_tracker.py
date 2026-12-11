
import csv
import os
from datetime import datetime

SAMPLES_FILE = "data/raw/samples.csv"
MOVEMENTS_FILE = "data/raw/sample_movements.csv"


def register_sample(sample_id, sample_type, priority, expected_minutes):
    """Register a new laboratory sample."""

    if os.path.exists(SAMPLES_FILE):
        with open(SAMPLES_FILE, "r", newline="") as file:
            samples = list(csv.DictReader(file))

        if any(sample["sample_id"] == sample_id for sample in samples):
            print("Error: Sample ID already exists.")
            return

    sample = {
        "sample_id": sample_id,
        "sample_type": sample_type,
        "received_at": datetime.now().isoformat(timespec="seconds"),
        "priority": priority,
        "expected_turnaround_minutes": expected_minutes,
        "final_status": "In Progress"
    }

    with open(SAMPLES_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=sample.keys())
        writer.writerow(sample)

    print(f"Sample {sample_id} registered successfully.")


def record_movement(sample_id, department):
    """Record a sample arriving at a laboratory department."""

    with open(SAMPLES_FILE, "r", newline="") as file:
        samples = list(csv.DictReader(file))

    if not any(sample["sample_id"] == sample_id for sample in samples):
        print("Error: Sample does not exist.")
        return

    with open(MOVEMENTS_FILE, "r", newline="") as file:
        movements = list(csv.DictReader(file))

    # Close the previous department visit.
    for movement in reversed(movements):
        if movement["sample_id"] == sample_id and not movement["departed_at"]:
            movement["departed_at"] = datetime.now().isoformat(timespec="seconds")
            movement["status"] = "Completed"
            break

    new_movement = {
        "movement_id": str(len(movements) + 1),
        "sample_id": sample_id,
        "department": department,
        "arrived_at": datetime.now().isoformat(timespec="seconds"),
        "departed_at": "",
        "status": "Processing",
        "notes": ""
    }

    with open(MOVEMENTS_FILE, "w", newline="") as file:
        fieldnames = [
            "movement_id", "sample_id", "department",
            "arrived_at", "departed_at", "status", "notes"
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movements)
        writer.writerow(new_movement)

    print(f"Sample {sample_id} moved to {department}.")


if __name__ == "__main__":
    register_sample("S001", "Blood", "High", 120)
    record_movement("S001", "Reception")
    record_movement("S001", "Hematology")
