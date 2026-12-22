
import pytest
from uuid import uuid4
from sqlalchemy import text

from src.database import get_engine
from monitoring.run_tracker import (
    start_run,
    finish_run,
    save_quality_metrics,
)

@pytest.fixture
def engine():
    db_engine = get_engine()

    try:
        yield db_engine
    finally:
        db_engine.dispose()

import pytest
from uuid import uuid4
from sqlalchemy import text

from src.database import get_engine
from monitoring.run_tracker import (
    start_run,
    finish_run,
    save_quality_metrics,
)

@pytest.fixture
def engine():
    db_engine = get_engine()

    try:
        yield db_engine
    finally:
        db_engine.dispose()

def test_start_run(engine):

    # TODO 1:
    # Generate a unique run_id.
    # Use the prefix "test_" and uuid4().hex.
    run_id = f"test_{uuid4().hex}"
    # TODO 2:
    # Call start_run() with:
    # engine, run_id, "pipelineguard_etl"
    start_run(engine, run_id, "pipelineguard_etl")
    # TODO 3:
    # Open a database connection.
    with engine.connect() as connection:
    # TODO 4:
    # Retrieve the status from pipeline_runs
    # using a parameterized SELECT statement.
        status = connection.execute(
            text("""
            SELECT status
            FROM pipeline_runs
            WHERE run_id = :run_id
        """),
        {"run_id": run_id}
        ).scalar_one()
    # TODO 5:
    # Assert that the status is "RUNNING".
    assert status == "RUNNING"
    # TODO 6:
    # Delete the test record inside a transaction
    # using engine.begin().
    with engine.begin() as connection:
        connection.execute(
            text("""
            DELETE FROM pipeline_runs
            WHERE run_id = :run_id
        """),
        {"run_id": run_id}
        )

def test_duplicate_run(engine):

    # TODO 1:
    # Generate a unique test run_id.
    run_id = f"test_{uuid4().hex}"

    # TODO 2:
    # Create a try block.
    try:
        # TODO 3:
        # Call start_run() twice using the same run_id.
        start_run(engine, run_id, "pipelineguard_etl")
        start_run(engine, run_id, "pipelineguard_etl")

        # TODO 4:
        # Open a database connection.
        with engine.connect() as connection:
            # TODO 5:
            # Count records matching the run_id.
            count = connection.execute(
                text("""
                SELECT COUNT(*)
                FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            ).scalar_one()

        # TODO 6:
        # Assert that the count equals 1.
        assert count == 1

    # TODO 7:
    # Use finally to delete the test record.
    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            )

def test_finish_run_success(engine):

    # TODO 1:
    # Generate a unique test run_id.
    run_id = f"test_{uuid4().hex}"

    # TODO 2:
    # Create a try block.
    try:
        # TODO 3:
        # Register the execution using start_run().
        start_run(engine, run_id, "pipelineguard_etl")

        # TODO 4:
        # Call finish_run() with status "SUCCESS".
        finish_run(engine, run_id, "SUCCESS", None)

        # TODO 5:
        # Open a database connection.
        with engine.connect() as connection:
            # TODO 6:
            # Retrieve status, finished_at,
            # duration_seconds and error_message.
            result = connection.execute(
                text("""
                SELECT status, finished_at, duration_seconds, error_message
                FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            ).one()

            status, finished_at, duration_seconds, error_message = result

            # TODO 7:
            # Assert that:
            # - status is SUCCESS
            # - finished_at is not None
            # - duration_seconds is not None
            # - duration_seconds >= 0
            # - error_message is None
            assert status == "SUCCESS"
            assert finished_at is not None
            assert duration_seconds is not None
            assert duration_seconds >= 0
            assert error_message is None

    # TODO 8:
    # Use finally to delete the test record.
    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            )
def test_finish_run_failed(engine):

    # TODO 1:
    # Generate a unique test run_id.
    run_id = f"test_{uuid4().hex}"
    # TODO 2:
    # Define an error message:
    # "Data quality validation failed"
    error_message = "Data quality validation failed"

    # TODO 3:
    # Create a try block.
    try:
        # TODO 4:
        # Register the execution using start_run().
        start_run(engine, run_id, "pipelineguard_etl")

        # TODO 5:
        # Call finish_run() with FAILED
        # and the error message.
        finish_run(engine, run_id, "FAILED", error_message)

        # TODO 6:
        # Retrieve status, finished_at,
        # duration_seconds and error_message.
        with engine.connect() as connection:
            result = connection.execute(
                text("""
                SELECT status, finished_at, duration_seconds, error_message
                FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            ).one()

            status, finished_at, duration_seconds, stored_error_message = result

            # TODO 7:
            # Assert that:
            # - status == "FAILED"
            # - finished_at is not None
            # - duration_seconds is not None
            # - duration_seconds >= 0
            # - stored error message matches
            #   the original error message.
            assert status == "FAILED"
            assert finished_at is not None
            assert duration_seconds is not None
            assert duration_seconds >= 0
            assert stored_error_message == error_message

    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            )

def test_invalid_status(engine):

    # TODO 1:
    # Generate a unique test run_id.
    run_id = f"test_{uuid4().hex}"

    # TODO 2:
    # Create a try block.
    try:
        # TODO 3:
        # Register the execution using start_run().
        start_run(engine, run_id, "pipelineguard_etl")

        # TODO 4:
        # Use pytest.raises(ValueError) to verify
        # that finish_run() rejects "COMPLETED".
        with pytest.raises(ValueError):
            finish_run(engine, run_id, "COMPLETED", None)

        # TODO 5:
        # Query the database and verify that
        # the original status remains "RUNNING".
        with engine.connect() as connection:
            status = connection.execute(
                text("""
                SELECT status
                FROM pipeline_runs
                WHERE run_id = :run_id
            """),
                {"run_id": run_id}
            ).scalar_one()

        assert status == "RUNNING"

    finally:
        # TODO 6:
        # Use finally to delete the test record.
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
            """),
                {"run_id": run_id}
            )    
def test_save_quality_metrics(engine):

    run_id = f"test_{uuid4().hex}"

    metrics = {
        "raw_count": 10000,
        "clean_count": 9573,
        "removed_count": 427,
        "removal_rate": 0.0427,
        "duplicate_count": 0,
        "missing_timestamps": 0,
        "invalid_duration": 0,
        "invalid_distance": 0,
    }

    # TODO 1:
    # Create a try block.
    try:
        # TODO 2:
        # Register the execution using start_run().
        start_run(engine, run_id, "pipelineguard_etl")

        # TODO 3:
        # Call save_quality_metrics() with
        # engine, run_id, metrics, "PASS".
        save_quality_metrics(engine, run_id, metrics, "PASS")

        # TODO 4:
        # Open a database connection.
        with engine.connect() as connection:
            # TODO 5:
            # Retrieve raw_count, clean_count,
            # removed_count, removal_rate and
            # quality_status from quality_metrics.
            result = connection.execute(
                text("""
                SELECT raw_count, clean_count, removed_count,
                       removal_rate, quality_status
                FROM quality_metrics
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            ).one()

            raw_count, clean_count, removed_count, removal_rate, quality_status = result

            # TODO 6:
            # Assert that all five values are correct.
            assert raw_count == metrics["raw_count"]
            assert clean_count == metrics["clean_count"]
            assert removed_count == metrics["removed_count"]
            assert float(removal_rate) == pytest.approx(metrics["removal_rate"])
            assert quality_status == "PASS"

    # TODO 7:
    # Use finally to delete the test records.
    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM quality_metrics
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            )
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
            """),
            {"run_id": run_id}
            )
def test_quality_metrics_idempotency(engine):

    run_id = f"test_{uuid4().hex}"

    original_metrics = {
        "raw_count": 10000,
        "clean_count": 9573,
        "removed_count": 427,
        "removal_rate": 0.0427,
        "duplicate_count": 0,
        "missing_timestamps": 0,
        "invalid_duration": 0,
        "invalid_distance": 0,
    }

    updated_metrics = {
        **original_metrics,
        "clean_count": 7500,
        "removed_count": 2500,
        "removal_rate": 0.25,
    }

    # TODO 1:
    # Create a try block.
    try:
        # TODO 2:
        # Register the execution using start_run().
        start_run(engine, run_id, "pipelineguard_etl")
        # TODO 3:
        # Save original_metrics with status "PASS".
        save_quality_metrics(engine, run_id, original_metrics, "PASS")
        # TODO 4:
        # Save updated_metrics with status "FAIL".
        # Use the same run_id.
        save_quality_metrics(engine, run_id, updated_metrics, "FAIL")

        # TODO 5:
        # Open a database connection.
        with engine.connect() as connection:
            # TODO 6:
            # Count records in quality_metrics
            # matching the run_id.
            count = connection.execute(
                text("""
                SELECT COUNT(*)
                FROM quality_metrics
                WHERE run_id = :run_id
                """),
                {"run_id": run_id}
            ).scalar_one()

            # TODO 7:
            # Retrieve clean_count, removed_count,
            # removal_rate and quality_status.
            result = connection.execute(
                text("""
                SELECT clean_count, removed_count,
                       removal_rate, quality_status
                FROM quality_metrics
                WHERE run_id = :run_id
                """),
                {"run_id": run_id}
            ).one()

            clean_count, removed_count, removal_rate, quality_status = result

            # TODO 8:
            # Assert that:
            # - count == 1
            # - clean_count == 7500
            # - removed_count == 2500
            # - removal_rate == 0.25
            # - quality_status == "FAIL"
            assert count == 1
            assert clean_count == updated_metrics["clean_count"]
            assert removed_count == updated_metrics["removed_count"]
            assert float(removal_rate) == pytest.approx(updated_metrics["removal_rate"])
            assert quality_status == "FAIL"

    # TODO 9:
    # Use finally to delete records from
    # quality_metrics and pipeline_runs.
    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                DELETE FROM quality_metrics
                WHERE run_id = :run_id
                """),
                {"run_id": run_id}
            )
            connection.execute(
                text("""
                DELETE FROM pipeline_runs
                WHERE run_id = :run_id
                """),
                {"run_id": run_id}
            )