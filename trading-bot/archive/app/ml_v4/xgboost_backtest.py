import pandas as pd
import pandas_ta as ta

from xgboost import XGBClassifier

# ====================
# Load Dataset
# ====================

df = pd.read_csv(
    "data/trade_dataset.csv"
)

# ====================
# Train Model
# ====================

X = df.drop(
    columns=["target"]
)

y = df["target"]

model = XGBClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.03,
    scale_pos_weight=2,
    random_state=42
)

model.fit(X, y)

# ====================
# Backtest
# ====================

position = None
entry_price = None

trades = []

raw = pd.read_csv(
    "data/btcusdt_50000.csv"
)

raw["ema20"] = (
    raw["close"]
    .ewm(span=20, adjust=False)
    .mean()
)

raw["ema50"] = (
    raw["close"]
    .ewm(span=50, adjust=False)
    .mean()
)

raw["ema200"] = (
    raw["close"]
    .ewm(span=200, adjust=False)
    .mean()
)

raw["rsi"] = ta.rsi(
    raw["close"],
    length=14
)

raw["atr"] = ta.atr(
    raw["high"],
    raw["low"],
    raw["close"],
    length=14
)

# ====================
# Replay
# ====================

for i in range(200, len(raw)):

    current = raw.iloc[:i+1]

    last = current.iloc[-1]

    # ====================
    # Features
    # ====================

    ema_gap = (
        abs(
            last["ema20"]
            -
            last["ema50"]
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

    volatility = (
        current["close"]
        .tail(20)
        .std()
    )

    atr_ratio = (
        last["atr"]
        /
        last["close"]
    )

    price_to_ema20 = (
        (
            last["close"]
            -
            last["ema20"]
        )
        /
        last["ema20"]
    ) * 100

    price_to_ema50 = (
        (
            last["close"]
            -
            last["ema50"]
        )
        /
        last["ema50"]
    ) * 100

    features = pd.DataFrame([
        {
            "ema_gap": ema_gap,
            "ema20_slope": ema20_slope,
            "ema50_slope": ema50_slope,
            "volume_ratio": volume_ratio,
            "green": green,
            "red": red,
            "rsi": last["rsi"],
            "atr": last["atr"],
            "atr_ratio": atr_ratio,
            "body_size": body_size,
            "upper_wick": upper_wick,
            "lower_wick": lower_wick,
            "volatility": volatility,
            "price_to_ema20": price_to_ema20,
            "price_to_ema50": price_to_ema50,
            "price_below_ema200":
                int(
                    last["close"]
                    <
                    last["ema200"]
                )
        }
    ])

    probability = (
        model.predict_proba(features)
    )[0][1]

    # ====================
    # Entry
    # ====================

    if (
        probability > 0.80
        and
        position is None
    ):

        position = "SHORT"

        entry_price = last["close"]

        continue

    # ====================
    # Exit
    # ====================

    if position == "SHORT":

        tp_price = (
            entry_price * 0.997
        )

        sl_price = (
            entry_price * 1.0015
        )

        if last["low"] <= tp_price:

            profit = (
                entry_price
                - tp_price
            )

            trades.append(profit)

            position = None

        elif last["high"] >= sl_price:

            profit = (
                entry_price
                - sl_price
            )

            trades.append(profit)

            position = None

# ====================
# Results
# ====================

wins = [
    x for x in trades
    if x > 0
]

losses = [
    x for x in trades
    if x <= 0
]

print("\n===== RESULTS =====")

print(
    f"Trades: {len(trades)}"
)

print(
    f"Wins: {len(wins)}"
)

print(
    f"Losses: {len(losses)}"
)

if len(trades):

    print(
        f"Win Rate: "
        f"{len(wins)/len(trades)*100:.2f}%"
    )

    print(
        f"Profit: "
        f"{sum(trades):.2f}"
    )