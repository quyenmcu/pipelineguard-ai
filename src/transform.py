import pandas as pd
from extract import extract, DATA_PATH

REQUIRED_COLUMNS = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "fare_amount",
    "total_amount"
]


def transform(df):
    df = df.copy()

    # 1. Validate required columns
    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # TODO 2: Convert pickup and dropoff timestamps
    df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'],errors='coerce')
    df['tpep_dropoff_datetime'] = pd.to_datetime(df['tpep_dropoff_datetime'],errors='coerce')
    # 3. Remove duplicate records
    df = df.drop_duplicates()

    # 4. Remove records with missing timestamps
    df = df.dropna(subset=['tpep_pickup_datetime', 'tpep_dropoff_datetime'])

    # 5. Keep records where dropoff is later than pickup
    df = df[df['tpep_dropoff_datetime'] > df['tpep_pickup_datetime']]

    # 6. Keep records with positive trip distance
    df = df[df['trip_distance'] > 0]

    # 7. Remove negative passenger counts while preserving missing values
    df = df[df['passenger_count'].isna() | (df['passenger_count'] >= 0)]

    # 8. Calculate trip duration in minutes
    df['trip_duration_minutes'] = (
        df['tpep_dropoff_datetime'] - df['tpep_pickup_datetime']
    ).dt.total_seconds() / 60

    # 9. Flag negative payments
    df['is_negative_payment'] = (
    (df['fare_amount'] < 0) |
    (df['total_amount'] < 0)
)

    # 10. Flag zero-passenger trips
    df['is_zero_passenger'] = df['passenger_count'] == 0

    return df.reset_index(drop=True)


if __name__ == "__main__":
    raw_df = extract(DATA_PATH)
    clean_df = transform(raw_df)

    print("Transformation completed!")
    print("Original records:", len(raw_df))
    print("Cleaned records:", len(clean_df))
    print("Removed records:", len(raw_df) - len(clean_df))
    print("Dataset shape:", clean_df.shape)

    print("\nTransformed records:")
    print(clean_df.head())
