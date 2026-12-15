import pandas as pd
import pytest

from monitoring.quality_checks import (
    calculate_metrics,
    validate_quality,
)

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "tpep_pickup_datetime": pd.to_datetime([
            "2026-08-01 10:00:00",
            "2026-08-01 11:00:00",
            "2026-08-01 12:00:00",
        ]),
        "tpep_dropoff_datetime": pd.to_datetime([
            "2026-08-01 10:20:00",
            "2026-08-01 11:30:00",
            "2026-08-01 12:15:00",
        ]),
        "trip_distance": [5.0, 8.0, 3.0],
    })
def test_valid_dataset(sample_data):
    raw_df = sample_data.copy()
    clean_df = sample_data.copy()

    metrics = calculate_metrics(raw_df, clean_df)
    report = validate_quality(metrics)

    assert report["status"] == "PASS"
    assert report["failures"] == []
    assert metrics["removal_rate"] == 0

def test_excessive_removal_rate(sample_data):

    # TODO 1: Copy sample_data into raw_df.
    raw_df = sample_data.copy()

    # TODO 2: Keep only one record in clean_df.
    clean_df = raw_df.head(1)

    # TODO 3: Calculate metrics.
    metrics = calculate_metrics(raw_df, clean_df)

    # TODO 4: Validate quality.
    report = validate_quality(metrics)
    # TODO 5: Assert that the status is FAIL.
    assert report["status"] == "FAIL"

def test_empty_dataset(sample_data):

    # TODO 1: Create an empty raw DataFrame
    # while preserving its columns.
    raw_df = sample_data.iloc[:0].copy()

    # TODO 2: Create an empty clean DataFrame.
    clean_df = raw_df.copy()

    # TODO 3: Calculate metrics.
    metrics = calculate_metrics(raw_df, clean_df)

    # TODO 4: Validate quality.
    report = validate_quality(metrics)

    # TODO 5: Assert that the status is FAIL.
    assert report["status"] == "FAIL"

def test_missing_timestamps(sample_data):

    # TODO 1: Copy sample_data into raw_df.
    raw_df = sample_data.copy()
    # TODO 2: Copy sample_data into clean_df.
    clean_df = sample_data.copy()

    # TODO 3: Set one pickup timestamp to NaT.
    clean_df.loc[0, "tpep_pickup_datetime"] = pd.NaT

    # TODO 4: Calculate metrics.
    metrics = calculate_metrics(raw_df, clean_df)

    # TODO 5: Validate quality.
    report = validate_quality(metrics)

    # TODO 6: Assert status is FAIL.
    assert report["status"] == "FAIL"

    # TODO 7: Assert missing_timestamps equals 1.
    assert metrics["missing_timestamps"] == 1

def test_invalid_duration(sample_data):

    # TODO 1: Create raw_df and clean_df.   
    raw_df = sample_data.copy()
    clean_df = sample_data.copy()

    # TODO 2: Make the first dropoff timestamp
    # earlier than its pickup timestamp.
    clean_df.loc[0, "tpep_dropoff_datetime"] = clean_df.loc[0, "tpep_pickup_datetime"] - pd.Timedelta(minutes=10)

    # TODO 3: Calculate metrics.
    metrics = calculate_metrics(raw_df, clean_df)

    # TODO 4: Validate quality.
    report = validate_quality(metrics)

    # TODO 5: Assert status is FAIL.
    assert report["status"] == "FAIL"

    # TODO 6: Assert invalid_duration equals 1.
    assert metrics["invalid_duration"] == 1

def test_invalid_distance(sample_data):

    # TODO 1: Create raw_df and clean_df.
    raw_df = sample_data.copy()
    clean_df = sample_data.copy()

    # TODO 2: Change the first trip distance to -5.
    clean_df.loc[0, "trip_distance"] = -5.0

    # TODO 3: Calculate metrics.
    metrics = calculate_metrics(raw_df, clean_df)
    # TODO 4: Validate quality.
    report = validate_quality(metrics)
    # TODO 5: Assert status is FAIL.
    assert report["status"] == "FAIL"
    # TODO 6: Assert invalid_distance equals 1.
    assert metrics["invalid_distance"] == 1