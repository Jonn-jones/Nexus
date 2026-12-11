import csv

SAMPLES_FILE = "data/raw/samples.csv"
MOVEMENTS_FILE = "data/raw/sample_movements.csv"


def view_samples():
    with open(SAMPLES_FILE, newline="") as file:
        samples = list(csv.DictReader(file))

    print("\n===== LAB SAMPLE TRACKER =====")

    if not samples:
        print("No samples registered.")
        return

    for sample in samples:
        print(f"\nSample ID: {sample['sample_id']}")
        print(f"Type: {sample['sample_type']}")
        print(f"Received: {sample['received_at']}")
        print(f"Priority: {sample['priority']}")
        print(f"Status: {sample['final_status']}")

        with open(MOVEMENTS_FILE, newline="") as file:
            movements = list(csv.DictReader(file))

        print("Movement history:")

        for movement in movements:
            if movement["sample_id"] == sample["sample_id"]:
                print(
                    f"  {movement['department']} - "
                    f"{movement['status']}"
                )


if __name__ == "__main__":
    view_samples()