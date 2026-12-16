from datetime import datetime, timedelta, timezone
from pathlib import Path
import logging
import pandas as pd
from airflow.exceptions import AirflowFailException
from airflow.sdk import dag, get_current_context, task

from extract import extract
from load import load
from monitoring.quality_checks import (
    calculate_metrics,
    save_quality_report,
    validate_quality,
)
from monitoring.run_tracker import finish_run, save_quality_metrics, start_run
from src.database import get_engine
from transform import transform

DATA_DIR = Path("/opt/airflow/data")

RAW_PATH = DATA_DIR / "raw/yellow_tripdata_2026-08.parquet"
EXTRACTED_PATH = DATA_DIR / "processed/extracted.parquet"
CLEANED_PATH = DATA_DIR / "processed/cleaned.parquet"

logger = logging.getLogger(__name__)
def on_pipeline_success(context):
    run_id = context["run_id"]
    engine = get_engine()
    try:
        finish_run(engine, run_id, "SUCCESS")
        # TODO 1: Log successful status update.
        logger.info(f"Pipeline run {run_id} marked as SUCCESS in the monitoring database.")
    
    except Exception:
        # TODO 2: Log the exception.
        logger.exception(f"Failed to mark pipeline run {run_id} as SUCCESS in the monitoring database.")
    finally:
        engine.dispose()


def on_pipeline_failure(context):
    run_id = context["run_id"]
    error_message = str(context.get("exception") or "Pipeline execution failed")
    engine = get_engine()
    try:
        finish_run(engine, run_id, "FAILED", error_message)
        # TODO 1: Log failed status update.
        logger.error(f"Pipeline run {run_id} marked as FAILED in the monitoring database.")
    except Exception:
        # TODO 2: Log the exception.
        logger.exception(f"Failed to mark pipeline run {run_id} as FAILED in the monitoring database.")
    finally:
        engine.dispose()


@dag(
    dag_id="pipelineguard_etl",
    start_date=datetime(2026, 12, 15, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    on_success_callback=on_pipeline_success,
    on_failure_callback=on_pipeline_failure,
    default_args={
        "owner": "pipelineguard",
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["pipelineguard", "etl", "nyc-taxi"],
)
def pipelineguard_etl():

    @task(retries=0)
    def register_run_task() -> str:
        """Register the current Airflow DAG execution in the monitoring database."""
        context = get_current_context()
        run_id = context["run_id"]
        pipeline_name = context["dag"].dag_id
        engine = get_engine()

        try:
            start_run(engine, run_id, pipeline_name)
        finally:
            engine.dispose()

        return run_id

    @task
    def extract_task():
        EXTRACTED_PATH.parent.mkdir(parents=True, exist_ok=True)
        raw_df = extract(RAW_PATH)
        raw_df.to_parquet(EXTRACTED_PATH, index=False)
        return str(EXTRACTED_PATH)

    @task
    def transform_task(file_path):
        raw_df = pd.read_parquet(file_path)
        cleaned_df = transform(raw_df)
        cleaned_df.to_parquet(CLEANED_PATH, index=False)
        return str(CLEANED_PATH)

    @task
    def quality_check_task(
        raw_path: str,
        clean_path: str,
        monitoring_run_id: str,
    ) -> str:
        raw_df = pd.read_parquet(raw_path)
        clean_df = pd.read_parquet(clean_path)

        metrics = calculate_metrics(raw_df, clean_df)
        validation_report = validate_quality(metrics)
        save_quality_report(validation_report)

        engine = get_engine()
        try:
            save_quality_metrics(
                engine,
                monitoring_run_id,
                metrics,
                validation_report["status"],
            )
        finally:
            engine.dispose()

        if validation_report["status"] == "FAIL":
            raise AirflowFailException("Data quality validation failed.")

        return clean_path

    @task
    def load_task(file_path):
        cleaned_df = pd.read_parquet(file_path)
        loaded_count = load(cleaned_df)
        return loaded_count

    run_id = register_run_task()
    extracted = extract_task()
    run_id >> extracted
    cleaned = transform_task(extracted)
    validated = quality_check_task(extracted, cleaned, run_id)
    load_task(validated)


pipelineguard_etl()
