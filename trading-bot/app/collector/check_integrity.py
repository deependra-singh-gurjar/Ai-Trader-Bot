import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

print("Rows:", len(df))

print("Duplicates:",
    df["timestamp"].duplicated().sum())

df["timestamp"] = pd.to_datetime(
    df["timestamp"]
)

diffs = df["timestamp"].diff()

print(diffs.value_counts())