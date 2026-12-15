from extract import extract, DATA_PATH

df = extract(DATA_PATH)

print("Dataset shape:")
print(df.shape)

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:")
print(df.duplicated().sum())

print("\nNumerical statistics:")
print(df.describe())

print("\nData quality checks:")

print("Invalid trip duration:",
      (df["tpep_dropoff_datetime"] <=
       df["tpep_pickup_datetime"]).sum())

print("Zero trip distance:",
      (df["trip_distance"] == 0).sum())

print("Negative trip distance:",
      (df["trip_distance"] < 0).sum())

print("Negative passenger count:",
      (df["passenger_count"] < 0).sum())

print("Negative fare amount:",
      (df["fare_amount"] < 0).sum())

print("Negative total amount:",
      (df["total_amount"] < 0).sum())

print("Zero passenger count:",
      (df["passenger_count"] == 0).sum())