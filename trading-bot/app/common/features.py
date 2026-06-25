from typing import Optional

import pandas as pd
from app.common.execution import dynamic_short_tp_sl_pct


FEATURE_COLUMNS = [
    "ema_gap",
    "ema20_slope",
    "ema50_slope",
    "volume_ratio",
    "green",
    "red",
    "rsi",
    "atr",
    "atr_ratio",
    "body_size",
    "upper_wick",
    "lower_wick",
    "volatility",
    "price_to_ema20",
    "price_to_ema50",
    "price_below_ema200",
    "distance_from_high_20",
    "distance_from_low_20",
    "distance_from_high_50",
    "distance_from_low_50",
    "trend_strength",
    "volume_ratio_50",
    "atr_percent",
]


def _safe_div(num: float, den: float, scale: float = 1.0) -> float:
    if den == 0:
        return 0.0
    return (num / den) * scale


def compute_feature_row(current: pd.DataFrame) -> dict:
    last = current.iloc[-1]
    last_3 = current.tail(3)

    green = int((last_3["close"] > last_3["open"]).sum())
    red = int((last_3["close"] < last_3["open"]).sum())

    high_20 = current["high"].tail(20).max()
    low_20 = current["low"].tail(20).min()
    high_50 = current["high"].tail(50).max()
    low_50 = current["low"].tail(50).min()

    ema_gap = _safe_div(abs(last["ema20"] - last["ema50"]), last["ema50"], 100)
    volume_ratio = _safe_div(last["volume"], current["volume"].tail(20).mean())

    atr_ratio = _safe_div(last["atr"], last["close"])
    atr_percent = _safe_div(last["atr"], last["close"], 100)

    return {
        "ema_gap": ema_gap,
        "ema20_slope": last["ema20"] - current.iloc[-5]["ema20"],
        "ema50_slope": last["ema50"] - current.iloc[-5]["ema50"],
        "volume_ratio": volume_ratio,
        "green": green,
        "red": red,
        "rsi": last["rsi"],
        "atr": last["atr"],
        "atr_ratio": atr_ratio,
        "body_size": abs(last["close"] - last["open"]),
        "upper_wick": last["high"] - max(last["open"], last["close"]),
        "lower_wick": min(last["open"], last["close"]) - last["low"],
        "volatility": current["close"].tail(20).std(),
        "price_to_ema20": _safe_div(last["close"] - last["ema20"], last["ema20"], 100),
        "price_to_ema50": _safe_div(last["close"] - last["ema50"], last["ema50"], 100),
        "price_below_ema200": int(last["close"] < last["ema200"]),
        "distance_from_high_20": _safe_div(high_20 - last["close"], last["close"], 100),
        "distance_from_low_20": _safe_div(last["close"] - low_20, last["close"], 100),
        "distance_from_high_50": _safe_div(high_50 - last["close"], last["close"], 100),
        "distance_from_low_50": _safe_div(last["close"] - low_50, last["close"], 100),
        "trend_strength": ema_gap,
        "volume_ratio_50": _safe_div(last["volume"], current["volume"].tail(50).mean()),
        "atr_percent": atr_percent,
    }


def compute_short_trade_target(
    df: pd.DataFrame,
    entry_idx: int,
    lookahead: int,
    tp_pct: float,
    sl_pct: float,
    atr_tp_multiplier: float | None = None,
    atr_sl_multiplier: float | None = None,
    min_tp_pct: float | None = None,
    min_sl_pct: float | None = None,
) -> Optional[int]:
    entry_price = df.iloc[entry_idx]["close"]
    entry_atr = df.iloc[entry_idx]["atr"]
    future = df.iloc[entry_idx + 1 : entry_idx + 1 + lookahead]

    if (
        atr_tp_multiplier is not None
        and atr_sl_multiplier is not None
        and min_tp_pct is not None
        and min_sl_pct is not None
    ):
        tp_pct, sl_pct = dynamic_short_tp_sl_pct(
            entry_price=entry_price,
            atr_value=entry_atr,
            atr_tp_multiplier=atr_tp_multiplier,
            atr_sl_multiplier=atr_sl_multiplier,
            min_tp_pct=min_tp_pct,
            min_sl_pct=min_sl_pct,
        )

    tp_price = entry_price * (1 - tp_pct)
    sl_price = entry_price * (1 + sl_pct)

    for _, candle in future.iterrows():
        tp_hit = candle["low"] <= tp_price
        sl_hit = candle["high"] >= sl_price

        # Conservative tie-break: if both hit in same candle, treat as SL first.
        if tp_hit and sl_hit:
            return 0
        if sl_hit:
            return 0
        if tp_hit:
            return 1

    return None
