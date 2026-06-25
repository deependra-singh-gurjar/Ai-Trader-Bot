import pandas as pd
import pandas_ta as ta
from xgboost import XGBClassifier

# ====================
# Load Dataset
# ====================

df = pd.read_csv("data/trade_dataset_v5.csv")

# ====================
# Train/Test Split
# ====================

split_idx = int(len(df) * 0.8)

train_df = df.iloc[:split_idx]

X_train = train_df.drop(columns=["target"])

y_train = train_df["target"]

# ====================
# Train Model
# ====================

model = XGBClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.03,
    scale_pos_weight=2,
    random_state=42,
)

model.fit(X_train, y_train)

feature_order = X_train.columns.tolist()

print(f"Training Rows: {len(train_df)}")
print(f"Testing Rows : {len(df) - len(train_df)}")

# ====================
# Load Raw Candles
# ====================

raw = pd.read_csv("data/btcusdt_50000.csv")

raw["ema20"] = raw["close"].ewm(span=20, adjust=False).mean()

raw["ema50"] = raw["close"].ewm(span=50, adjust=False).mean()

raw["ema200"] = raw["close"].ewm(span=200, adjust=False).mean()

raw["rsi"] = ta.rsi(raw["close"], length=14)

raw["atr"] = ta.atr(raw["high"], raw["low"], raw["close"], length=14)

# ====================
# Trade Only Last 20%
# ====================

start_index = int(len(raw) * 0.8)

position = None
entry_price = None

trades = []

for i in range(max(200, start_index), len(raw)):
    current = raw.iloc[: i + 1]

    last = current.iloc[-1]

    # ====================
    # Core Features
    # ====================

    ema_gap = (abs(last["ema20"] - last["ema50"]) / last["ema50"]) * 100

    ema20_slope = last["ema20"] - current.iloc[-5]["ema20"]

    ema50_slope = last["ema50"] - current.iloc[-5]["ema50"]

    volume_ratio = last["volume"] / current["volume"].tail(20).mean()

    last_3 = current.tail(3)

    green = (last_3["close"] > last_3["open"]).sum()

    red = (last_3["close"] < last_3["open"]).sum()

    body_size = abs(last["close"] - last["open"])

    upper_wick = last["high"] - max(last["open"], last["close"])

    lower_wick = min(last["open"], last["close"]) - last["low"]

    volatility = current["close"].tail(20).std()

    atr_ratio = last["atr"] / last["close"]

    price_to_ema20 = ((last["close"] - last["ema20"]) / last["ema20"]) * 100

    price_to_ema50 = ((last["close"] - last["ema50"]) / last["ema50"]) * 100

    # ====================
    # V5 Features
    # ====================

    high_20 = current["high"].tail(20).max()

    low_20 = current["low"].tail(20).min()

    high_50 = current["high"].tail(50).max()

    low_50 = current["low"].tail(50).min()

    distance_from_high_20 = ((high_20 - last["close"]) / last["close"]) * 100

    distance_from_low_20 = ((last["close"] - low_20) / last["close"]) * 100

    distance_from_high_50 = ((high_50 - last["close"]) / last["close"]) * 100

    distance_from_low_50 = ((last["close"] - low_50) / last["close"]) * 100

    volume_ratio_50 = last["volume"] / current["volume"].tail(50).mean()

    trend_strength = (abs(last["ema20"] - last["ema50"]) / last["ema50"]) * 100

    atr_percent = (last["atr"] / last["close"]) * 100

    # ====================
    # Prediction Features
    # ====================

    features = pd.DataFrame(
        [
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
                "price_below_ema200": int(last["close"] < last["ema200"]),
                "distance_from_high_20": distance_from_high_20,
                "distance_from_low_20": distance_from_low_20,
                "distance_from_high_50": distance_from_high_50,
                "distance_from_low_50": distance_from_low_50,
                "volume_ratio_50": volume_ratio_50,
                "trend_strength": trend_strength,
                "atr_percent": atr_percent,
            }
        ]
    )

    features = features[feature_order]

    probability = model.predict_proba(features)[0][1]

    # ====================
    # Entry
    # ====================

    if probability > 0.90 and position is None:
        position = "SHORT"

        entry_price = last["close"]

        continue

    # ====================
    # Exit
    # ====================

    if position == "SHORT":
        tp_price = entry_price * 0.997

        sl_price = entry_price * 1.0015

        if last["low"] <= tp_price:
            trades.append(entry_price - tp_price)

            position = None

        elif last["high"] >= sl_price:
            trades.append(entry_price - sl_price)

            position = None

# ====================
# Results
# ====================

wins = [x for x in trades if x > 0]

losses = [x for x in trades if x <= 0]

profit_factor = abs(sum(wins) / sum(losses)) if losses else 0

print("\n===== ML BACKTEST V5 =====")

print(f"Trades: {len(trades)}")
print(f"Wins: {len(wins)}")
print(f"Losses: {len(losses)}")

if trades:
    print(f"Win Rate: {len(wins) / len(trades) * 100:.2f}%")

    print(f"Profit Factor: {profit_factor:.2f}")

    print(f"Total Profit: {sum(trades):.2f}")
