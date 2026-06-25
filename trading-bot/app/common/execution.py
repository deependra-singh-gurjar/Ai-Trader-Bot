from app.common.config import (
    FEE_BPS_PER_SIDE,
    SLIPPAGE_BPS_PER_SIDE,
    SPREAD_BPS_PER_SIDE,
)


def per_side_cost_rate() -> float:
    total_bps = FEE_BPS_PER_SIDE + SPREAD_BPS_PER_SIDE + SLIPPAGE_BPS_PER_SIDE
    return total_bps / 10000.0


def short_trade_net_pnl(entry_price: float, exit_price: float) -> float:
    gross_pnl = entry_price - exit_price
    cost_rate = per_side_cost_rate()

    entry_cost = entry_price * cost_rate
    exit_cost = exit_price * cost_rate

    return gross_pnl - entry_cost - exit_cost


def short_exit_price_for_candle(
    entry_price: float,
    candle_low: float,
    candle_high: float,
    tp_pct: float,
    sl_pct: float,
) -> float | None:
    tp_price = entry_price * (1 - tp_pct)
    sl_price = entry_price * (1 + sl_pct)

    tp_hit = candle_low <= tp_price
    sl_hit = candle_high >= sl_price

    # With candle-level OHLC only, intrabar path is unknown.
    # Use a conservative assumption for shorts when both levels hit.
    if tp_hit and sl_hit:
        return sl_price
    if sl_hit:
        return sl_price
    if tp_hit:
        return tp_price

    return None


def dynamic_short_tp_sl_pct(
    entry_price: float,
    atr_value: float,
    atr_tp_multiplier: float,
    atr_sl_multiplier: float,
    min_tp_pct: float,
    min_sl_pct: float,
) -> tuple[float, float]:
    if entry_price <= 0:
        return min_tp_pct, min_sl_pct

    atr_pct = atr_value / entry_price if atr_value > 0 else 0.0

    tp_pct = max(min_tp_pct, atr_pct * atr_tp_multiplier)
    sl_pct = max(min_sl_pct, atr_pct * atr_sl_multiplier)
    return tp_pct, sl_pct
