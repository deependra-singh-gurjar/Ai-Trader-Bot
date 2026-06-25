import pandas as pd
import pandas_ta as ta

TP = 0.003
SL = 0.0015

df = pd.read_csv("data/btcusdt_50000.csv")

# ====================
# Indicators
# ====================

df["ema20"] = df["close"].ewm(span=20, adjust=False).mean()
df["ema50"] = df["close"].ewm(span=50, adjust=False).mean()
df["ema200"] = df["close"].ewm(span=200, adjust=False).mean()
df["rsi"] = ta.rsi(df["close"], length=14)
df["atr"] = ta.atr(df["high"], df["low"], df["close"], length=14)

rows = []

# ====================
# Build ONLY Rule V4 Signals
# ====================

for i in range(200, len(df) - 50):
    current = df.iloc[: i + 1]
    last = current.iloc[-1]

    # ====================
    # Rule V4
    # ====================

    trend = "UP" if last["ema20"] > last["ema50"] else "DOWN"
    gap_percent = (abs(last["ema20"] - last["ema50"]) / last["ema50"]) * 100
    last_3 = current.tail(3)
    green = (last_3["close"] > last_3["open"]).sum()
    red = (last_3["close"] < last_3["open"]).sum()

    if red == 3:
        momentum = "STRONG_BEARISH"
    elif green == 3:
        momentum = "STRONG_BULLISH"
    else:
        momentum = "MIXED"

    price_to_ema20 = ((last["close"] - last["ema20"]) / last["ema20"]) * 100
    price_to_ema50 = ((last["close"] - last["ema50"]) / last["ema50"]) * 100
    distance_from_high_20 = ((last["ema20"] - last["high"]) / last["ema20"]) * 100
    distance_from_low_20 = ((last["ema20"] - last["low"]) / last["ema20"]) * 100
    distance_from_high_50 = ((last["ema50"] - last["high"]) / last["ema50"]) * 100
    distance_from_low_50 = ((last["ema50"] - last["low"]) / last["ema50"]) * 100
    atr_percent = (last["atr"] / last["close"]) * 100
    ema20_slope = last["ema20"] - current.iloc[-5]["ema20"]
    ema50_slope = last["ema50"] - current.iloc[-5]["ema50"]
    trend_strength = (abs(last["ema20"] - last["ema50"]) / last["ema50"]) * 100
    avg_volume = current["volume"].tail(20).mean()
    volume_ratio = last["volume"] / avg_volume
    volume = "HIGH" if volume_ratio > 1 else "LOW"

    sell_signal = (
        trend == "DOWN"
        and gap_percent > 0.31
        and momentum == "STRONG_BEARISH"
        and volume == "HIGH"
        and last["close"] < last["ema200"]
    )

    if not sell_signal:
        continue

    # ====================
    # Future Result
    # ====================

    entry_price = last["close"]

    tp_price = entry_price * (1 - TP)

    sl_price = entry_price * (1 + SL)

    future = df.iloc[i + 1 : i + 51]

    target = None

    for _, candle in future.iterrows():
        if candle["low"] <= tp_price:
            target = 1
            break

        if candle["high"] >= sl_price:
            target = 0
            break

    if target is None:
        continue

    rows.append(
        {
            "timestamp": last["timestamp"],
            "entry_price": entry_price,
            "gap_percent": gap_percent,
            "volume_ratio": volume_ratio,
            "rsi": last["rsi"],
            "atr": last["atr"],
            "green": green,
            "red": red,
            "target": target,
            "price_to_ema20": price_to_ema20,
            "price_to_ema50": price_to_ema50,
            "distance_from_high_20": distance_from_high_20,
            "distance_from_low_20": distance_from_low_20,
            "distance_from_high_50": distance_from_high_50,
            "distance_from_low_50": distance_from_low_50,
            "trend_strength": trend_strength,
            "atr_percent": atr_percent,
            "ema20_slope": ema20_slope,
            "ema50_slope": ema50_slope,
        }
    )

# ====================
# Save
# ====================

dataset = pd.DataFrame(rows)

dataset.to_csv("data/rule_dataset.csv", index=False)

print("\n===== RULE DATASET =====\n")

print(dataset.head())

print("\n===== TARGETS =====\n")

print(dataset["target"].value_counts())

print(f"\nSignals: {len(dataset)}")

print("\nSaved: data/rule_dataset.csv")
