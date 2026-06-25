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
    INDICATOR_WARMUP,
    LOGS_DIR,
    MAX_ATR_PCT_FOR_TRADING,
    MAX_EFFECTIVE_LEVERAGE,
    MAX_TOTAL_LOSS_ABS,
    ML_DATASET_FILE,
    ML_ONLY_THRESHOLD,
    MIN_ATR_PCT_FOR_TRADING,
    MIN_SL_PCT,
    MIN_TP_PCT,
    MIN_VOLUME_RATIO_FOR_TRADING,
    SLIPPAGE_BPS_PER_SIDE,
    SPREAD_BPS_PER_SIDE,
    STARTING_CAPITAL,
    WALK_FORWARD_MIN_TRADES,
    WALK_FORWARD_STEP_SIZE,
    WALK_FORWARD_TEST_SIZE,
    WALK_FORWARD_TRAIN_SIZE,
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
from app.common.rules import market_regime_tradeable


def run_ml_backtest_window(
    market: pd.DataFrame,
    model,
    start_idx: int,
    end_idx: int,
) -> list[float]:
    trades: list[float] = []
    risk_engine = SurvivalRiskEngine(
        starting_capital=STARTING_CAPITAL,
        max_total_loss_abs=MAX_TOTAL_LOSS_ABS,
        default_risk_pct=DEFAULT_RISK_PER_TRADE_PCT,
        max_effective_leverage=MAX_EFFECTIVE_LEVERAGE,
    )
    position = None
    entry_price = None
    entry_size = 0.0
    position_tp_pct = 0.0
    position_sl_pct = 0.0

    for i in range(max(INDICATOR_WARMUP, start_idx), end_idx):
        current = market.iloc[: i + 1]
        last = current.iloc[-1]
        day_key = str(last["timestamp"]).split(" ")[0]
        risk_engine.on_new_candle(day_key)

        features = pd.DataFrame([compute_feature_row(current)])[FEATURE_COLUMNS]
        probability = model.predict_proba(features)[0][1]
        regime_ok = market_regime_tradeable(
            current=current,
            min_volume_ratio=MIN_VOLUME_RATIO_FOR_TRADING,
            min_atr_pct=MIN_ATR_PCT_FOR_TRADING,
            max_atr_pct=MAX_ATR_PCT_FOR_TRADING,
        )

        if (
            probability > ML_ONLY_THRESHOLD
            and regime_ok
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

    if position == "SHORT" and entry_price is not None and end_idx > 0:
        final_exit_price = market.iloc[end_idx - 1]["close"]
        pnl = short_trade_net_pnl(entry_price, final_exit_price) * entry_size
        trades.append(pnl)
        risk_engine.register_closed_trade(pnl)

    return trades


def main() -> None:
    dataset = pd.read_csv(ML_DATASET_FILE)
    if "source_idx" not in dataset.columns:
        raise ValueError(
            "ML dataset is missing source_idx. Rebuild via app/ml/build_ml_dataset.py."
        )
    raw = pd.read_csv(BTC_CANDLES_FILE)
    market = add_indicators(raw)

    fold_rows = []
    fold_num = 1
    train_start = 0

    while True:
        train_end = train_start + WALK_FORWARD_TRAIN_SIZE
        test_start = train_end
        test_end = test_start + WALK_FORWARD_TEST_SIZE

        if test_end > len(dataset):
            break

        train_df = dataset.iloc[train_start:train_end]
        X_train = train_df[FEATURE_COLUMNS]
        y_train = train_df["target"]

        model = build_model()
        model.fit(X_train, y_train)

        test_df = dataset.iloc[test_start:test_end]
        market_start = int(test_df.iloc[0]["source_idx"])
        market_end = int(test_df.iloc[-1]["source_idx"]) + 1

        trades = run_ml_backtest_window(
            market=market,
            model=model,
            start_idx=market_start,
            end_idx=market_end,
        )
        metrics = summarize_trade_pnls(trades)

        fold_rows.append(
            {
                "fold": fold_num,
                "train_start": train_start,
                "train_end": train_end,
                "test_start": test_start,
                "test_end": test_end,
                "market_start": market_start,
                "market_end": market_end,
                "trades": metrics["trades"],
                "wins": metrics["wins"],
                "losses": metrics["losses"],
                "win_rate": round(metrics["win_rate"], 2),
                "profit_factor": round(metrics["profit_factor"], 4),
                "expectancy": round(metrics["expectancy"], 4),
                "max_drawdown": round(metrics["max_drawdown"], 4),
                "total_profit": round(metrics["total_profit"], 4),
                "is_reliable": metrics["trades"] >= WALK_FORWARD_MIN_TRADES,
            }
        )

        fold_num += 1
        train_start += WALK_FORWARD_STEP_SIZE

    results_df = pd.DataFrame(fold_rows)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = LOGS_DIR / "walk_forward_ml_results.csv"
    results_df.to_csv(out_file, index=False)

    print("\n===== WALK-FORWARD VALIDATION (ML ONLY) =====")
    print(
        "Costs (bps/side): "
        f"fee={FEE_BPS_PER_SIDE}, spread={SPREAD_BPS_PER_SIDE}, slippage={SLIPPAGE_BPS_PER_SIDE}"
    )
    print(f"Folds: {len(results_df)}")
    print(f"Saved: {out_file}")
    print("\nPer-Fold:")
    print(
        results_df[
            [
                "fold",
                "trades",
                "win_rate",
                "profit_factor",
                "expectancy",
                "max_drawdown",
                "total_profit",
                "is_reliable",
            ]
        ]
    )

    if len(results_df) > 0:
        reliable_df = results_df[results_df["is_reliable"]]
        print("\nSummary:")
        print(f"Reliable Folds: {len(reliable_df)}/{len(results_df)}")
        print(f"Avg PF: {results_df['profit_factor'].mean():.4f}")
        print(f"Median PF: {results_df['profit_factor'].median():.4f}")
        print(f"Avg Expectancy: {results_df['expectancy'].mean():.4f}")
        print(f"Worst Drawdown: {results_df['max_drawdown'].max():.4f}")
        print(f"Total OOS Profit: {results_df['total_profit'].sum():.4f}")


if __name__ == "__main__":
    main()
