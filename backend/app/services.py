from datetime import datetime


# ==========================================
# CURRENT DATE AND TIME
# ==========================================

def current_time():

    return datetime.now().isoformat(timespec="seconds")


# ==========================================
# CALCULATE TIME DIFFERENCE
# ==========================================

def calculate_minutes(start_time, end_time):

    if not start_time or not end_time:
        return None

    start = datetime.fromisoformat(start_time)

    end = datetime.fromisoformat(end_time)

    difference = (end - start).total_seconds() / 60

    return round(difference, 2)


# ==========================================
# SAMPLE TURNAROUND METRICS
# ==========================================

def calculate_sample_metrics(sample):

    now = current_time()

    completed_at = sample["completed_at"]

    end_time = completed_at or now

    elapsed_minutes = calculate_minutes(
        sample["received_at"],
        end_time
    )

    actual_tat = None

    if completed_at:

        actual_tat = elapsed_minutes

    is_delayed = (
        sample["final_status"] != "Rejected"
        and elapsed_minutes is not None
        and elapsed_minutes > sample["expected_turnaround_minutes"]
    )

    return {

        "elapsed_minutes": elapsed_minutes,

        "actual_turnaround_minutes": actual_tat,

        "is_delayed": is_delayed

    }