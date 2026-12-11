import csv

SAMPLES_FILE = "data/raw/samples.csv"


def update_status(sample_id, new_status):
    allowed_statuses = ["Processing", "Pending", "Completed", "Rejected"]

    if new_status not in allowed_statuses:
        print("Invalid status.")
        return

    with open(SAMPLES_FILE, "r", newline="") as file:
        samples = list(csv.DictReader(file))

    found = False

    for sample in samples:
        if sample["sample_id"] == sample_id:
            sample["final_status"] = new_status
            found = True
            break

    if not found:
        print("Sample not found.")
        return

    with open(SAMPLES_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=samples[0].keys())
        writer.writeheader()
        writer.writerows(samples)

    print(f"Sample {sample_id} status updated to {new_status}.")


if __name__ == "__main__":
    update_status("S001", "Completed")