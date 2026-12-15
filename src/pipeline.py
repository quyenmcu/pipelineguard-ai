import logging
import time
from pathlib import Path

from extract import extract, DATA_PATH
from transform import transform
from load import load

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_pipeline():
    start_time = time.perf_counter()
    stage = "initialization"

    logger.info("Pipeline started")

    try:
        stage = "extract"

        # TODO 1: Extract the raw records.
        # Log the number of extracted records.
        raw_records = extract(DATA_PATH)
        logger.info(f"Number of extracted records: {len(raw_records)}")

        stage = "transform"

        # TODO 2: Transform the raw records.
        # Log cleaned and removed record counts.
        cleaned_records = transform(raw_records)
        removed_records = len(raw_records) - len(cleaned_records)
        logger.info(f"Number of cleaned records: {len(cleaned_records)}")
        logger.info(f"Number of removed records: {removed_records}")

        stage = "load"

        # TODO 3: Load the cleaned records.
        # Log the number of loaded records.
        loaded_records = load(cleaned_records)
        logger.info(f"Number of loaded records: {loaded_records}")

        # TODO 4: Calculate total execution time.
        end_time = time.perf_counter()
        total_time = end_time - start_time
        logger.info(f"Total execution time: {total_time:.2f} seconds")

        logger.info("Pipeline completed successfully")

    except Exception:
        logger.exception(
            f"Pipeline failed at stage: {stage}"
        )
        raise


if __name__ == "__main__":
    run_pipeline()
