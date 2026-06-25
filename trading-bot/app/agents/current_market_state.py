import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

df["ema_20"] = (
    df["close"]
    .ewm(span=20, adjust=False)
    .mean()
)

df["ema_50"] = (
    df["close"]
    .ewm(span=50, adjust=False)
    .mean()
)

last = df.iloc[-1]

print("\n===== CURRENT MARKET STATE =====")

print(f"Close Price : {last['close']:.2f}")
print(f"EMA20       : {last['ema_20']:.2f}")
print(f"EMA50       : {last['ema_50']:.2f}")

if last["ema_20"] > last["ema_50"]:
    print("Trend       : UP")
else:
    print("Trend       : DOWN")