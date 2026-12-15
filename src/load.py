from sqlalchemy import text

from database import get_engine
from extract import extract, DATA_PATH
from transform import transform


def load(df, table_name="taxi_trips"):

    # TODO 1: Check whether the DataFrame is empty.
    # Raise ValueError if it is empty.
    if df.empty:
        raise ValueError("DataFrame is empty")

    # TODO 2: Create the database engine.

    engine = get_engine()

    try:
        with engine.begin() as connection:

            # TODO 3: Load the DataFrame into PostgreSQL
            # using df.to_sql().
            # Use connection as the con parameter.
            df.to_sql(
                name=table_name,
                con=connection,
                if_exists="replace",
                index=False,
                chunksize=1000
            )

            quoted_table = (
                connection.dialect.identifier_preparer
                .quote_identifier(table_name)
            )
            
            # TODO 4: Count the records in the SQL table.
            # Use connection.execute() and text().
            # Verify the count matches len(df).
            # Raise ValueError if it does not match.
            result = connection.execute(
                text(f'SELECT COUNT(*) FROM {quoted_table}')
            )
            loaded_count = result.scalar_one()

            if loaded_count != len(df):
                raise ValueError(
                    f"Loaded record count mismatch: expected {len(df)}, got {loaded_count}"
                )

            # TODO 5: Return the number of loaded records.
            return loaded_count
            
    finally:
        engine.dispose()


if __name__ == "__main__":

    raw_df = extract(DATA_PATH)
    clean_df = transform(raw_df)

    loaded_count = load(clean_df)

    print("Loading completed successfully!")
    print("Records loaded:", loaded_count)
