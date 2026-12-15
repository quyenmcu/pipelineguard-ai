import pandas as pd
import json
from datetime import datetime, timezone
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports" / "quality"
MAX_REMOVAL_RATE = 0.10


def calculate_metrics(raw_df, clean_df):

    # TODO 1: Count raw records
    raw_count = len(raw_df)

    # TODO 2: Count cleaned records
    clean_count = len(clean_df)

    # TODO 3: Calculate removed records
    removed_count = raw_count - clean_count

    # TODO 4: Calculate removal rate
    # Avoid division by zero
    removal_rate = removed_count / raw_count if raw_count > 0 else 0

    # TODO 5: Count duplicate records
    duplicate_count = clean_df.duplicated().sum()

    # TODO 6: Count missing pickup or dropoff timestamps
    missing_timestamps = (
    clean_df["tpep_pickup_datetime"].isna()
    | clean_df["tpep_dropoff_datetime"].isna()
    ).sum()
    # TODO 7: Count invalid trip durations
    invalid_duration = (
    clean_df["tpep_dropoff_datetime"]
    <= clean_df["tpep_pickup_datetime"]
    ).sum()

    # TODO 8: Count non-positive trip distances
    invalid_distance = (clean_df['trip_distance'] <= 0).sum()

    return {
        "raw_count": int(raw_count),
        "clean_count": int(clean_count),
        "removed_count": int(removed_count),
        "removal_rate": float(removal_rate),
        "duplicate_count": int(duplicate_count),
        "missing_timestamps": int(missing_timestamps),
        "invalid_duration": int(invalid_duration),
        "invalid_distance": int(invalid_distance),
    }

def validate_quality(metrics):
    failures = []

    # TODO 1:
    # Check whether clean_count is zero.
    # Append an error message if it is.
    if metrics["clean_count"] == 0:
        failures.append("Clean count is zero.")

    # TODO 2:
    # Check whether removal_rate exceeds
    # MAX_REMOVAL_RATE.
    if metrics["removal_rate"] > MAX_REMOVAL_RATE:
        failures.append("Removal rate exceeds maximum allowed rate.")

    # TODO 3:
    # Check whether duplicate_count is greater than 0.
    if metrics["duplicate_count"] > 0:
        failures.append("Duplicate records found.")

    # TODO 4:
    # Check whether missing_timestamps is greater than 0.
    if metrics["missing_timestamps"] > 0:
        failures.append("Missing pickup or dropoff timestamps found.")

    # TODO 5:
    # Check whether invalid_duration is greater than 0.
    if metrics["invalid_duration"] > 0:
        failures.append("Invalid trip durations found.")

    # TODO 6:
    # Check whether invalid_distance is greater than 0.
    if metrics["invalid_distance"] > 0:
        failures.append("Non-positive trip distances found.")

    # TODO 7:
    # Set status to "PASS" if failures is empty.
    # Otherwise, set status to "FAIL".
    status = "PASS" if not failures else "FAIL"

    return {
        "status": status,
        "metrics": metrics,
        "failures": failures
    }

def save_quality_report(report):

    # TODO 1:
    # Create REPORT_DIR if it does not exist.
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    # TODO 2:
    # Generate a timestamp for the filename.
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S")

    # TODO 3:
    # Create the full report file path.
    report_file_path = REPORT_DIR / f"quality_report_{timestamp}.json"

    # TODO 4:
    # Write the report dictionary to a JSON file.
    with open(report_file_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    # TODO 5:
    # Return the report file path.
    return report_file_path

if __name__ == "__main__":
    from src.extract import extract, DATA_PATH
    from src.transform import transform

    raw_df = extract(DATA_PATH)
    clean_df = transform(raw_df)

    metrics = calculate_metrics(raw_df, clean_df)

    for key, value in metrics.items():
        print(f"{key}: {value}")
    report = validate_quality(metrics)

    print("\nValidation report:")
    print("Status:", report["status"])
    print("Failures:", report["failures"])

    report_path = save_quality_report(report)
    print("Report saved to:", report_path)