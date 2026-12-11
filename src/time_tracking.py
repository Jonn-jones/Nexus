import csv
from datetime import datetime

SAMPLES_FILE = "data/raw/samples.csv"
MOVEMENTS_FILE = "data/raw/sample_movements.csv"


def track_sample(sample_id):
    with open(SAMPLES_FILE, newline="") as file:
        samples = list(csv.DictReader(file))

    sample = next(
        (s for s in samples if s["sample_id"] == sample_id), None
    )

    if not sample:
        print("Sample not found.")
        return

    received = datetime.fromisoformat(sample["received_at"])
    now = datetime.now()

    total_minutes = (now - received).total_seconds() / 60
    expected = float(sample["expected_turnaround_minutes"])

    print(f"\nSAMPLE REPORT: {sample_id}")
    print("-" * 35)
    print(f"Sample type: {sample['sample_type']}")
    print(f"Total time: {total_minutes:.1f} minutes")
    print(f"Expected time: {expected} minutes")

    with open(MOVEMENTS_FILE, newline="") as file:
        movements = list(csv.DictReader(file))

    print("\nDEPARTMENT MOVEMENT:")

    for movement in movements:
        if movement["sample_id"] == sample_id:
            arrived = datetime.fromisoformat(movement["arrived_at"])
            departed = (
                datetime.fromisoformat(movement["departed_at"])
                if movement["departed_at"]
                else now
            )

            duration = (departed - arrived).total_seconds() / 60

            print(
                f"{movement['department']}: "
                f"{duration:.1f} minutes "
                f"({movement['status']})"
            )

    print("\nTURNAROUND STATUS:")

    if total_minutes > expected:
        print("DELAY ALERT: Expected turnaround time exceeded!")
    else:
        print("ON TIME: Within expected turnaround time.")


if __name__ == "__main__":
    track_sample("S001")