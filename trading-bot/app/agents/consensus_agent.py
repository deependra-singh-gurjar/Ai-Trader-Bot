import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

# --------------------
# Trend Agent
# --------------------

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

if last["ema_20"] > last["ema_50"]:
    trend = "UP"
else:
    trend = "DOWN"

# --------------------
# Momentum Agent
# --------------------

last_3 = df.tail(3)

green = 0
red = 0

for _, row in last_3.iterrows():

    if row["close"] > row["open"]:
        green += 1

    elif row["close"] < row["open"]:
        red += 1

if green == 3:
    momentum = "STRONG_BULLISH"

elif red == 3:
    momentum = "STRONG_BEARISH"

else:
    momentum = "MIXED"

# --------------------
# Volume Agent
# --------------------

avg_volume = (
    df["volume"]
    .tail(20)
    .mean()
)

current_volume = (
    df["volume"]
    .iloc[-1]
)

if current_volume > avg_volume:
    volume = "HIGH"
else:
    volume = "LOW"

# --------------------
# Consensus
# --------------------

if (
    trend == "UP"
    and
    momentum == "STRONG_BULLISH"
    and
    volume == "HIGH"
):
    signal = "BUY"

elif (
    trend == "DOWN"
    and
    momentum == "STRONG_BEARISH"
    and
    volume == "HIGH"
):
    signal = "SELL"

else:
    signal = "WAIT"

print("\n===== AGENTS =====")

print(f"Trend    : {trend}")
print(f"Momentum : {momentum}")
print(f"Volume   : {volume}")

print("\n===== SIGNAL =====")
print(signal)