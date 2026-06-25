import pandas as pd
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.common.config import (
    ATR_SL_MULTIPLIER,
    ATR_TP_MULTIPLIER,
    BTC_CANDLES_FILE,
    DEFAULT_RISK_PER_TRADE_PCT,
    FEE_BPS_PER_SIDE,
    HYBRID_THRESHOLD,
    INDICATOR_WARMUP,
    MAX_ATR_PCT_FOR_TRADING,
    MAX_EFFECTIVE_LEVERAGE,
    MAX_TOTAL_LOSS_ABS,
    MIN_ATR_PCT_FOR_TRADING,
    ML_DATASET_FILE,
    MIN_SL_PCT,
    MIN_TP_PCT,
    MIN_VOLUME_RATIO_FOR_TRADING,
    RULE_GAP_THRESHOLD,
    SLIPPAGE_BPS_PER_SIDE,
    SPREAD_BPS_PER_SIDE,
    STARTING_CAPITAL,
    TRAIN_SPLIT,
)
from app.common.execution import (
    dynamic_short_tp_sl_pct,
    short_exit_price_for_candle,
    short_trade_net_pnl,
)
from app.common.features import FEATURE_COLUMNS, compute_feature_row
from app.common.indicators import add_indicators
from app.common.metrics import summarize_trade_pnls
from app.common.modeling import build_model
from app.common.risk import SurvivalRiskEngine
from app.common.rules import market_regime_tradeable, short_rule_signal


def main() -> None:
    dataset = pd.read_csv(ML_DATASET_FILE)
    split_idx = int(len(dataset) * TRAIN_SPLIT)

    train_df = dataset.iloc[:split_idx]
    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["target"]

    model = build_model()
    model.fit(X_train, y_train)

    raw = pd.read_csv(BTC_CANDLES_FILE)
    market = add_indicators(raw)

    if "source_idx" in dataset.columns and split_idx < len(dataset):
        start_index = int(dataset.iloc[split_idx]["source_idx"])
    else:
        start_index = int(len(market) * TRAIN_SPLIT)
    risk_engine = SurvivalRiskEngine(
        starting_capital=STARTING_CAPITAL,
        max_total_loss_abs=MAX_TOTAL_LOSS_ABS,
        default_risk_pct=DEFAULT_RISK_PER_TRADE_PCT,
        max_effective_leverage=MAX_EFFECTIVE_LEVERAGE,
    )

    trades: list[float] = []
    position = None
    entry_price = None
    entry_size = 0.0
    position_tp_pct = 0.0
    position_sl_pct = 0.0

    for i in range(max(INDICATOR_WARMUP, start_index), len(market)):
        current = market.iloc[: i + 1]
        last = current.iloc[-1]
        day_key = str(last["timestamp"]).split(" ")[0]
        risk_engine.on_new_candle(day_key)

        rule_ok = short_rule_signal(current=current, gap_threshold=RULE_GAP_THRESHOLD)
        regime_ok = market_regime_tradeable(
            current=current,
            min_volume_ratio=MIN_VOLUME_RATIO_FOR_TRADING,
            min_atr_pct=MIN_ATR_PCT_FOR_TRADING,
            max_atr_pct=MAX_ATR_PCT_FOR_TRADING,
        )
        features = pd.DataFrame([compute_feature_row(current)])[FEATURE_COLUMNS]
        probability = model.predict_proba(features)[0][1]

        if (
            rule_ok
            and regime_ok
            and probability > HYBRID_THRESHOLD
            and position is None
            and risk_engine.can_open_trade()
        ):
            entry_price = float(last["close"])
            position_tp_pct, position_sl_pct = dynamic_short_tp_sl_pct(
                entry_price=entry_price,
                atr_value=float(last["atr"]),
                atr_tp_multiplier=ATR_TP_MULTIPLIER,
                atr_sl_multiplier=ATR_SL_MULTIPLIER,
                min_tp_pct=MIN_TP_PCT,
                min_sl_pct=MIN_SL_PCT,
            )
            stop_price = entry_price * (1 + position_sl_pct)
            plan = risk_engine.build_position(entry_price=entry_price, stop_price=stop_price)
            if plan.size > 0:
                position = "SHORT"
                entry_size = plan.size
                continue

        if position == "SHORT":
            exit_price = short_exit_price_for_candle(
                entry_price=entry_price,
                candle_low=last["low"],
                candle_high=last["high"],
                tp_pct=position_tp_pct,
                sl_pct=position_sl_pct,
            )
            if exit_price is not None:
                pnl = short_trade_net_pnl(entry_price, exit_price) * entry_size
                trades.append(pnl)
                risk_engine.register_closed_trade(pnl)
                position = None
                entry_price = None
                entry_size = 0.0
                position_tp_pct = 0.0
                position_sl_pct = 0.0

        if risk_engine.halted:
            break

    if position == "SHORT" and entry_price is not None:
        final_exit_price = market.iloc[-1]["close"]
        pnl = short_trade_net_pnl(entry_price, final_exit_price) * entry_size
        trades.append(pnl)
        risk_engine.register_closed_trade(pnl)

    result = summarize_trade_pnls(trades)
    risk_state = risk_engine.snapshot()

    print("\n===== HYBRID BACKTEST =====")
    print(f"Threshold: {HYBRID_THRESHOLD}")
    print(
        "Costs (bps/side): "
        f"fee={FEE_BPS_PER_SIDE}, spread={SPREAD_BPS_PER_SIDE}, slippage={SLIPPAGE_BPS_PER_SIDE}"
    )
    print(f"Trades: {result['trades']}")
    print(f"Wins: {result['wins']}")
    print(f"Losses: {result['losses']}")
    if result["trades"] > 0:
        print(f"Win Rate: {result['win_rate']:.2f}%")
        print(f"Profit Factor: {result['profit_factor']:.2f}")
        print(f"Total Profit: {result['total_profit']:.2f}")
        print(f"Ending Equity: {risk_state['equity']:.2f}")
        print(f"Risk % Used: {risk_state['risk_pct'] * 100:.2f}%")
        print(
            f"Halted: {risk_state['halted']}"
            + (f" ({risk_state['halt_reason']})" if risk_state["halted"] else "")
        )


if __name__ == "__main__":
    main()
