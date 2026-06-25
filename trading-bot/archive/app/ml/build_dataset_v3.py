import pandas as pd
import pandas_ta as ta

# ====================
# Load Data
# ====================

df = pd.read_csv(
    "data/btcusdt_50000.csv"
)

# ====================
# Indicators
# ====================

df["ema20"] = (
    df["close"]
    .ewm(span=20, adjust=False)
    .mean()
)

df["ema50"] = (
    df["close"]
    .ewm(span=50, adjust=False)
    .mean()
)

df["ema200"] = (
    df["close"]
    .ewm(span=200, adjust=False)
    .mean()
)

df["rsi"] = ta.rsi(
    df["close"],
    length=14
)

df["atr"] = ta.atr(
    df["high"],
    df["low"],
    df["close"],
    length=14
)

# ====================
# Dataset Build
# ====================

rows = []

for i in range(200, len(df) - 5):

    current = df.iloc[: i + 1]

    last = current.iloc[-1]

    # ====================
    # EMA Features
    # ====================

    ema_gap = (
        abs(
            last["ema20"]
            - last["ema50"]
        )
        /
        last["ema50"]
    ) * 100

    ema20_slope = (
        last["ema20"]
        -
        current.iloc[-5]["ema20"]
    )

    ema50_slope = (
        last["ema50"]
        -
        current.iloc[-5]["ema50"]
    )

    # ====================
    # Volume Features
    # ====================

    avg_volume = (
        current["volume"]
        .tail(20)
        .mean()
    )

    volume_ratio = (
        last["volume"]
        /
        avg_volume
    )

    # ====================
    # Momentum Features
    # ====================

    last_3 = current.tail(3)

    green = (
        last_3["close"]
        >
        last_3["open"]
    ).sum()

    red = (
        last_3["close"]
        <
        last_3["open"]
    ).sum()

    # ====================
    # Candle Structure
    # ====================

    body_size = abs(
        last["close"]
        -
        last["open"]
    )

    upper_wick = (
        last["high"]
        -
        max(
            last["open"],
            last["close"]
        )
    )

    lower_wick = (
        min(
            last["open"],
            last["close"]
        )
        -
        last["low"]
    )

    # ====================
    # Volatility
    # ====================

    volatility = (
        current["close"]
        .tail(20)
        .std()
    )

    # ====================
    # Future Target
    # ====================

    future = df.iloc[
        i + 1 : i + 6
    ]

    target = 0

    # Will price drop 0.4%
    # within next 5 candles?

    if (
        future["low"].min()
        <=
        last["close"] * 0.996
    ):
        target = 1

    # ====================
    # Row
    # ====================

    atr_ratio = (
        last["atr"]
        /
        last["close"]
    )

    price_to_ema20 = (
        (
            last["close"]
            - last["ema20"]
        )
        /
        last["ema20"]
    ) * 100

    price_to_ema50 = (
        (
            last["close"]
            - last["ema50"]
        )
        /
        last["ema50"]
    ) * 100

    rows.append(
        {
            "ema_gap": ema_gap,
            "ema20_slope": ema20_slope,
            "ema50_slope": ema50_slope,
            "volume_ratio": volume_ratio,
            "green": green,
            "red": red,
            "rsi": last["rsi"],
            "atr": last["atr"],
            "body_size": body_size,
            "upper_wick": upper_wick,
            "lower_wick": lower_wick,
            "volatility": volatility,
            "atr_ratio": atr_ratio,
            "price_to_ema20": price_to_ema20,
            "price_to_ema50": price_to_ema50,
            "price_below_ema200":
                int(
                    last["close"]
                    <
                    last["ema200"]
                ),
            "target": target
        }
    )

# ====================
# Save Dataset
# ====================

dataset = pd.DataFrame(rows)

dataset = dataset.dropna()

dataset.to_csv(
    "data/ml_dataset_v3.csv",
    index=False
)

print("\n===== DATASET =====\n")

print(dataset.head())

print("\n===== TARGETS =====\n")

print(
    dataset["target"]
    .value_counts()
)

print(
    f"\nRows: {len(dataset)}"
)

print(
    "\nSaved: data/ml_dataset_v3.csv"
)