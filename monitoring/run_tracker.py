from sqlalchemy import text
from sqlalchemy.engine import Engine


def start_run(
    engine: Engine,
    run_id: str,
    pipeline_name: str
) -> str:
    """
    Register a new pipeline execution.
    """

    # TODO 1: Validate run_id and pipeline_name.
    # Raise ValueError if either is empty.
    if not run_id or not run_id.strip():
     raise ValueError("run_id cannot be empty")

    if not pipeline_name or not pipeline_name.strip():
        raise ValueError("pipeline_name cannot be empty")

    # TODO 2: Create a parameterized INSERT
    # statement using text().
    insert_stmt = text("""
        INSERT INTO pipeline_runs (run_id, pipeline_name, status)
        VALUES (:run_id, :pipeline_name, 'RUNNING')
        ON CONFLICT (run_id) DO NOTHING
    """)

    # TODO 3: Open a transaction
    # using engine.begin().
    with engine.begin() as conn:
    # TODO 4: Execute the SQL statement.
        conn.execute(insert_stmt, {"run_id": run_id, "pipeline_name": pipeline_name})

    # TODO 5: Return run_id.
    return run_id

def finish_run(
    engine: Engine,
    run_id: str,
    status: str,
    error_message: str | None = None
) -> None:
    """
    Update a pipeline execution when it finishes.
    """
    # TODO 1: Validate run_id.
    # Raise ValueError if empty or whitespace.
    if not run_id or not run_id.strip():
        raise ValueError("run_id cannot be empty")
    # TODO 2: Validate status.
    # Only SUCCESS and FAILED are allowed.
    if status not in ("SUCCESS", "FAILED"):
        raise ValueError("status must be either 'SUCCESS' or 'FAILED'")
    # TODO 3: Create a parameterized UPDATE
    # statement using text().
    text_stmt = text("""
        UPDATE pipeline_runs
        SET status = :status,
            error_message = :error_message,
            finished_at = CURRENT_TIMESTAMP,
            duration_seconds = EXTRACT(
            EPOCH FROM (CURRENT_TIMESTAMP - started_at)
        )
        WHERE run_id = :run_id AND status = 'RUNNING'
    """)
    # TODO 4: Open a database transaction
    # using engine.begin().
    with engine.begin() as conn:
    # TODO 5: Execute the UPDATE statement.
        result = conn.execute(text_stmt, {
            "run_id": run_id,
            "status": status,
            "error_message": error_message
        })

    # TODO 6: Check whether a record was updated.
    # Raise ValueError if no matching RUNNING run exists.
    if result.rowcount == 0:
        raise ValueError(f"No RUNNING run found with run_id: {run_id}")

def save_quality_metrics(
    engine: Engine,
    run_id: str,
    metrics: dict,
    quality_status: str
) -> None:
    """
    Save data quality measurements associated
    with a pipeline execution.
    """

    # TODO 1: Validate run_id.
    # Reject empty or whitespace-only strings.
    if not run_id or not run_id.strip():
        raise ValueError("run_id cannot be empty")

    # TODO 2: Validate quality_status.
    # Only PASS and FAIL are allowed.
    if quality_status not in ("PASS", "FAIL"):
        raise ValueError("quality_status must be either 'PASS' or 'FAIL'")

    # TODO 3: Check that all required metrics
    # exist in the metrics dictionary.
    expected_metrics = [
        "raw_count",
        "clean_count",
        "removed_count",
        "removal_rate",
        "duplicate_count",
        "missing_timestamps",
        "invalid_duration",
        "invalid_distance",
    ]

    for metric in expected_metrics:
        if metric not in metrics:
            raise ValueError(f"Missing required metric: {metric}")

    # TODO 4: Create a parameterized INSERT
    # statement using text().
    insert_stmt = text("""
        INSERT INTO quality_metrics (
            run_id,
            raw_count,
            clean_count,
            removed_count,
            removal_rate,
            duplicate_count,
            missing_timestamps,
            invalid_duration,
            invalid_distance,
            quality_status
        )
        VALUES (
            :run_id,
            :raw_count,
            :clean_count,
            :removed_count,
            :removal_rate,
            :duplicate_count,
            :missing_timestamps,
            :invalid_duration,
            :invalid_distance,
            :quality_status
        )
        ON CONFLICT (run_id) DO UPDATE SET
            raw_count = EXCLUDED.raw_count,
            clean_count = EXCLUDED.clean_count,
            removed_count = EXCLUDED.removed_count,
            removal_rate = EXCLUDED.removal_rate,
            duplicate_count = EXCLUDED.duplicate_count,
            missing_timestamps = EXCLUDED.missing_timestamps,
            invalid_duration = EXCLUDED.invalid_duration,
            invalid_distance = EXCLUDED.invalid_distance,
            quality_status = EXCLUDED.quality_status,
            created_at = CURRENT_TIMESTAMP
    """)

    # Prepare parameters before execution.
    params = {
        "run_id": run_id,
        "quality_status": quality_status,
        **{
            metric: (
                float(metrics[metric])
                if metric == "removal_rate"
                else int(metrics[metric])
            )
            for metric in expected_metrics
        },
    }

    # TODO 5 and 6: Execute within a transaction.
    with engine.begin() as conn:
        conn.execute(insert_stmt, params)
    

if __name__ == "__main__":
    from src.database import get_engine
    from uuid import uuid4

    engine = get_engine()

    try:
        run_id = f"test_{uuid4().hex}"

        start_run(engine, run_id, "pipelineguard_etl")

        metrics = {
            "raw_count": 10000,
            "clean_count": 9573,
            "removed_count": 427,
            "removal_rate": 0.0427,
            "duplicate_count": 0,
            "missing_timestamps": 0,
            "invalid_duration": 0,
            "invalid_distance": 0
        }

        # First insertion
        save_quality_metrics(
            engine, run_id, metrics, "PASS"
        )
        print("First quality metrics saved")

        # Simulate changed metrics during a retry
        metrics["clean_count"] = 7500
        metrics["removed_count"] = 2500
        metrics["removal_rate"] = 0.25

        # Second insertion with the same run_id
        save_quality_metrics(
            engine, run_id, metrics, "FAIL"
        )
        print("Quality metrics updated successfully")

        with engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT clean_count,
                           removal_rate,
                           quality_status
                    FROM quality_metrics
                    WHERE run_id = :run_id
                """),
                {"run_id": run_id}
            ).fetchall()

        print(f"Number of records: {len(result)}")
        print(f"Stored metrics: {result}")

        assert len(result) == 1
        assert result[0].clean_count == 7500
        assert result[0].removal_rate == 0.25
        assert result[0].quality_status == "FAIL"

        finish_run(
            engine,
            run_id,
            "FAILED",
            "Simulated quality failure"
        )

        print("Idempotency test passed")

    finally:
        engine.dispose()