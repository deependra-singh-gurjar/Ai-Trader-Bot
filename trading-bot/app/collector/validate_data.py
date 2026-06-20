import pandas as pd

df = pd.read_csv("data/btcusdt_5m.csv")

print(f"Total rows: {len(df)}")

# Check nulls
print("\nNull values:")
print(df.isnull().sum())

# Check duplicate timestamps
duplicates = df['timestamp'].duplicated().sum()
print(f"\nDuplicate timestamps: {duplicates}")

# Convert timestamp
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Check interval consistency
diffs = df['timestamp'].diff().dropna()

print("\nUnique intervals:")
print(diffs.value_counts())