import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

def get_pipeline_runs(
    engine: Engine
) -> pd.DataFrame:
    """
    Retrieve pipeline execution history
    from PostgreSQL.
    """

    # TODO 1, 2 and 3:
    # Select columns, exclude tests and sort.
    select_stmt = text("""
        SELECT
            run_id,
            pipeline_name,
            started_at,
            finished_at,
            status,
            duration_seconds,
            error_message
        FROM pipeline_runs
        WHERE LEFT(run_id, 5) <> 'test_'
        ORDER BY started_at DESC
    """)

    # TODO 4 and 5:
    # Open connection and retrieve data.
    with engine.connect() as connection:
        df = pd.read_sql(select_stmt, connection)

    # TODO 6: Return DataFrame.
    return df

def get_quality_metrics(
    engine: Engine
) -> pd.DataFrame:
    """
    Retrieve data quality measurements
    associated with pipeline executions.
    """

    # TODO 1–6:
    # Select, join, filter and sort.
    select_stmt = text("""
        SELECT
            p.run_id,
            p.pipeline_name,
            p.started_at,
            p.status,
            q.raw_count,
            q.clean_count,
            q.removed_count,
            q.removal_rate,
            q.duplicate_count,
            q.missing_timestamps,
            q.invalid_duration,
            q.invalid_distance,
            q.quality_status
        FROM pipeline_runs p
        INNER JOIN quality_metrics q
            ON p.run_id = q.run_id
        WHERE LEFT(p.run_id, 5) <> 'test_'
        ORDER BY p.started_at DESC
    """)

    # TODO 7:
    # Retrieve data from PostgreSQL.
    with engine.connect() as connection:
        df = pd.read_sql(select_stmt, connection)

    # TODO 8:
    # Return the DataFrame.
    return df

def get_pipeline_summary(
    engine: Engine
) -> dict:
    """
    Calculate pipeline health and
    data quality KPIs.
    """

    # TODO 1:
    # Retrieve pipeline execution history.
    runs_df = get_pipeline_runs(engine)

    # TODO 2:
    # Retrieve quality metrics.
    quality_df = get_quality_metrics(engine)

    # TODO 3:
    # Calculate total executions.
    total_runs = len(runs_df)
    # TODO 4:
    # Count SUCCESS, FAILED and RUNNING
    # executions separately.
    successful_runs = (
    runs_df["status"] == "SUCCESS"
    ).sum()
    failed_runs = (
        runs_df["status"] == "FAILED"
    ).sum()
    running_runs = (
        runs_df["status"] == "RUNNING"
    ).sum()

    # TODO 5:
    # Calculate success rate.
    # Avoid division by zero.
    completed_count = successful_runs + failed_runs
    success_rate = (
        successful_runs / completed_count * 100
        if completed_count > 0
        else 0
    )

    # TODO 6:
    # Calculate average execution duration
    # for completed runs.
    completed_runs = runs_df[runs_df["status"].isin(["SUCCESS", "FAILED"])]
    average_duration = (completed_runs["duration_seconds"].mean())
    if pd.isna(average_duration):
        average_duration = 0.0
    

    # TODO 7:
    # Calculate quality pass rate.
    # Handle an empty DataFrame.
    quality_pass_rate = (
        quality_df["quality_status"].eq("PASS").sum() / len(quality_df) * 100
        if not quality_df.empty
        else 0
    )

    # TODO 8:
    # Calculate average removal rate.
    # Convert it into a percentage.
    average_removal_rate = (quality_df["removal_rate"].mean() * 100)
    if pd.isna(average_removal_rate):
        average_removal_rate = 0.0
    
    # TODO 9:
    # Return all KPIs in a dictionary.

    return {
        "total_runs": int(total_runs),
        "successful_runs":int(successful_runs),
        "failed_runs": int(failed_runs),
        "running_runs": int(running_runs),
        "success_rate": float(success_rate),
        "average_duration": float(average_duration),
        "quality_pass_rate": float(quality_pass_rate),
        "average_removal_rate": float(average_removal_rate)
    }

if __name__ == "__main__":
    from src.database import get_engine
    from pprint import pprint

    engine = get_engine()

    try:
        summary = get_pipeline_summary(engine)
        pprint(summary)

    finally:
        engine.dispose()