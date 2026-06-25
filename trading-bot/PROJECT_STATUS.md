# AI Trading Bot - Current Project Status

## Project Goal

Build a profitable and maintainable BTCUSDT trading platform using:

1. Rule-Based Trading
2. Machine Learning
3. Hybrid Trading

Target is long-term positive expectancy with robust out-of-sample performance, not one-time backtest wins.

---

## Current Architecture

```text
app/
├── common/        # shared quant core
├── collector/
├── backtest/
├── ml/
├── optimizer/
├── agents/
└── database/

data/
models/
logs/
archive/
docs/
```

---

## Canonical Shared Core

Folder: `app/common/`

Modules:

- `config.py` (paths and constants)
- `indicators.py` (EMA/RSI/ATR)
- `features.py` (feature generation + target labeling)
- `rules.py` (rule signal logic)
- `metrics.py` (trading metrics)
- `modeling.py` (model factory)

Status: Active and in use by rule, ML, and walk-forward pipelines.

---

## Data Status

Current master candle dataset:

`data/btcusdt_220000.csv`

Snapshot:

- Symbol: BTCUSDT
- Timeframe: 5m
- Rows: 220,000
- Time range: `2024-05-22 22:05:00` to `2026-06-25 19:20:00` (UTC)

Current ML dataset:

`data/ml_trade_dataset.csv`

Latest build:

- Rows: 215,263
- Columns: 25 (includes `source_idx` for exact market-row alignment)
- Target distribution:
  - `0`: 142,480
  - `1`: 72,783

---

## Model Status

Training file: `app/ml/train_ml_model.py`

Model artifact:

`models/trade_model.json`

Latest holdout report (80/20 split):

- Accuracy: ~0.51
- Class 0 precision/recall: 0.66 / 0.50
- Class 1 precision/recall: 0.37 / 0.53

Important interpretation:

Accuracy is secondary; trading metrics and out-of-sample behavior are primary.
Time-ordered split is now used (no random shuffle split).

---

## Strategy Backtest Status

### Rule Strategy

File: `app/backtest/rule_strategy_backtest.py`

Latest run on 220k candles:

- Trades: 905
- Win Rate: 28.84%
- Profit Factor: 0.19
- Total Profit: -133,020.62

### ML-Only Strategy

File: `app/ml/ml_strategy_backtest.py`

Current threshold:

- `ML_ONLY_THRESHOLD = 0.80`

Latest run:

- Trades: 15
- Win Rate: 26.67%
- Profit Factor: 0.18
- Total Profit: -1,909.26

### Hybrid Strategy

File: `app/ml/hybrid_strategy_backtest.py`

Current status:

- Trade frequency too low at current settings.
- Latest run produced 0 trades.
- Requires rule redesign and/or threshold logic revision.

---

## Validation Stage (Now Active)

File: `app/ml/walk_forward_validation.py`

Output:

`logs/walk_forward_ml_results.csv`

Current window settings:

- Train window: 50,000
- Test window: 10,000
- Step: 10,000

Latest summary:

- Folds: 16
- Reliable folds: 13/16
- Average PF: 0.3897
- Median PF: 0.3616
- Average Expectancy: -119.1197
- Worst Drawdown: 4,451.7226
- Total OOS Profit: -25,581.5072

Status: Validation pipeline implemented and operational.

---

## Development Lifecycle (Current)

```text
Historical Data
        ↓
Data Validation
        ↓
Feature Engineering + Labeling
        ↓
Model Training
        ↓
Walk-Forward Validation
        ↓
Rule / ML / Hybrid Backtests
        ↓
Risk Gatekeeping
        ↓
Paper Trading
        ↓
Controlled Live Rollout
```

---

## Immediate Next Steps

1. Add walk-forward gatekeeper thresholds (auto-fail unstable models).
2. Improve hybrid entry logic for sufficient trade frequency.
3. Add regime detection and regime-conditional model usage.
4. Implement paper-trading service with decision/trade logs.
5. Add dynamic risk engine (position sizing + kill switch).
6. Tune TP/SL and threshold policy under conservative intrabar assumptions.

Current focus:

```text
Out-of-sample robustness > in-sample score
Risk control > aggressive trade frequency
Clean architecture > quick experimental patches
```
