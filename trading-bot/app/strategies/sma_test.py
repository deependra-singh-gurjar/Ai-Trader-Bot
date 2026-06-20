import pandas as pd

df = pd.read_csv("data/btcusdt_500.csv")

df["sma_5"] = (
    df["close"]
    .rolling(5)
    .mean()
)

print(
    df[
        ["close", "sma_5"]
    ].head(10)
)