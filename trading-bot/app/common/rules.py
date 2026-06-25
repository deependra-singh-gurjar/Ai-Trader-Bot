import pandas as pd


def short_rule_signal(
    current: pd.DataFrame,
    gap_threshold: float,
    rsi_threshold: float | None = None,
) -> bool:
    last = current.iloc[-1]
    last_3 = current.tail(3)

    trend_down = last["ema20"] < last["ema50"]
    gap_percent = (abs(last["ema20"] - last["ema50"]) / last["ema50"]) * 100
    bearish_momentum = int((last_3["close"] < last_3["open"]).sum()) == 3
    high_volume = last["volume"] > current["volume"].tail(20).mean()
    below_ema200 = last["close"] < last["ema200"]

    if rsi_threshold is None:
        rsi_ok = True
    else:
        rsi_ok = last["rsi"] < rsi_threshold

    return (
        trend_down
        and gap_percent > gap_threshold
        and bearish_momentum
        and high_volume
        and below_ema200
        and rsi_ok
    )


def market_regime_tradeable(
    current: pd.DataFrame,
    min_volume_ratio: float,
    min_atr_pct: float,
    max_atr_pct: float,
) -> bool:
    last = current.iloc[-1]
    avg_volume = current["volume"].tail(20).mean()
    volume_ratio = (last["volume"] / avg_volume) if avg_volume else 0.0

    atr_pct = ((last["atr"] / last["close"]) * 100) if last["close"] else 0.0

    return (
        volume_ratio >= min_volume_ratio
        and atr_pct >= min_atr_pct
        and atr_pct <= max_atr_pct
    )
