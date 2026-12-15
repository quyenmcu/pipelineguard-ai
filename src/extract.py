import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "yellow_tripdata_2026-08.parquet"


def extract(file_path, limit=10000):
    """
    Extract records from a Parquet file.

    Args:
        file_path: Path to the source dataset.
        limit: Maximum number of records.

    Returns:
        A Pandas DataFrame.
    """

    # TODO 1: Check whether the file exists.
    # Raise FileNotFoundError if it does not exist.
    if not Path(file_path).exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    # TODO 2: Read the Parquet file into a DataFrame.
    df = pd.read_parquet(file_path)
    # TODO 3: Select the first 'limit' records.
    df = df.head(limit)
    # TODO 4: Return the DataFrame.
    return df

if __name__ == "__main__":
    df = extract(DATA_PATH)
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Extraction must return a DataFrame")

    print("Extraction completed successfully!")
    print("Dataset shape:", df.shape)
    print("\nFirst five records:")
    print(df.head())

    print("\nColumn names:")
    print(df.columns.tolist())
