from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from airflow.sdk import dag, task

from extract import extract
from transform import transform
from load import load

DATA_DIR = Path("/opt/airflow/data")

RAW_PATH = DATA_DIR / "raw/yellow_tripdata_2026-08.parquet"
EXTRACTED_PATH = DATA_DIR / "processed/extracted.parquet"
CLEANED_PATH = DATA_DIR / "processed/cleaned.parquet"


@dag(
    dag_id="pipelineguard_etl",
    start_date=datetime(2026, 12, 15, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "pipelineguard",
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["pipelineguard", "etl", "nyc-taxi"],
)
def pipelineguard_etl():

    @task
    def extract_task():
        # TODO 1:
        # Create the processed directory if needed.
        # Extract raw records.
        # Save records to EXTRACTED_PATH.
        # Return the file path as a string.
        EXTRACTED_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

        raw_df = extract(RAW_PATH)
        raw_df.to_parquet(EXTRACTED_PATH, index=False)
        return str(EXTRACTED_PATH)

    @task
    def transform_task(file_path):
        # TODO 2:
        # Read the extracted Parquet file.
        # Transform the records.
        # Save records to CLEANED_PATH.
        # Return the file path as a string.
        cleaned_df = transform(pd.read_parquet(file_path))
        cleaned_df.to_parquet(CLEANED_PATH, index=False)
        return str(CLEANED_PATH)

    @task
    def load_task(file_path):
        # TODO 3:
        # Read the cleaned Parquet file.
        # Load records into PostgreSQL.
        # Return the loaded record count.
        loaded_count = load(pd.read_parquet(file_path))
        return loaded_count

    extracted = extract_task()
    cleaned = transform_task(extracted)
    load_task(cleaned)


pipelineguard_etl()
