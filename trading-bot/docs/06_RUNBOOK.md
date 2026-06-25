# AI Trader Bot Runbook

## 1) Prerequisites

- macOS/Linux shell
- Python 3.13 (or 3.11+)
- Internet access (for candle download and first dependency install)

Project root:

`/Users/deependrasinghgurjar/Documents/Personal Projects/Ai-Trader-Bot/trading-bot`

---

## 2) Environment Setup (One Time)

```bash
cd "/Users/deependrasinghgurjar/Documents/Personal Projects/Ai-Trader-Bot/trading-bot"
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

Use `./.venv/bin/python` for all project commands.

---

## 3) Full Pipeline (220k Candles)

### Step A: Download candles

```bash
./.venv/bin/python app/collector/download_historical_candles.py \
  --target-rows 220000 \
  --output data/btcusdt_220000.csv
```

### Step B: Build ML dataset

```bash
./.venv/bin/python app/ml/build_ml_dataset.py
```

### Step C: Train model

```bash
./.venv/bin/python app/ml/train_ml_model.py
```

### Step D: Run backtests

```bash
./.venv/bin/python app/backtest/rule_strategy_backtest.py
./.venv/bin/python app/ml/ml_strategy_backtest.py
./.venv/bin/python app/ml/hybrid_strategy_backtest.py
```

### Step E: Run walk-forward validation

```bash
./.venv/bin/python app/ml/walk_forward_validation.py
```

Results file:

`logs/walk_forward_ml_results.csv`

---

## 4) Fast Iteration Mode (Recommended During Tuning)

Use smaller data and smaller validation windows for quicker feedback.

### Smaller data pull

```bash
./.venv/bin/python app/collector/download_historical_candles.py \
  --target-rows 100000 \
  --output data/btcusdt_100000.csv
```

### Point system to smaller file

Edit `app/common/config.py`:

- `BTC_CANDLES_FILE = DATA_DIR / "btcusdt_100000.csv"`

### Reduce walk-forward windows

Edit `app/common/config.py`:

- `WALK_FORWARD_TRAIN_SIZE = 20000`
- `WALK_FORWARD_TEST_SIZE = 5000`
- `WALK_FORWARD_STEP_SIZE = 5000`

---

## 5) Current Cost Model (Net PnL)

Backtests now include per-side execution costs from `app/common/config.py`:

- `FEE_BPS_PER_SIDE`
- `SPREAD_BPS_PER_SIDE`
- `SLIPPAGE_BPS_PER_SIDE`

Execution math is centralized in:

`app/common/execution.py`

---

## 6) Validation Checks

Compile check:

```bash
./.venv/bin/python -m compileall app
```

Walk-forward output should include:

- `Folds`
- `Reliable Folds`
- `Avg PF`
- `Median PF`
- `Worst Drawdown`

---

## 7) Troubleshooting

### `ModuleNotFoundError` for project packages

Run from repo root:

```bash
cd "/Users/deependrasinghgurjar/Documents/Personal Projects/Ai-Trader-Bot/trading-bot"
```

### `ModuleNotFoundError` for external libs (`xgboost`, `sklearn`, etc.)

```bash
./.venv/bin/pip install -r requirements.txt
```

### Binance network/DNS errors

- Check internet/VPN/firewall.
- Retry command.
- If still failing, run later (exchange/network transient issues are common).

### Slow runtime

- Use Fast Iteration Mode.
- Run only one script at a time.
- Use full 220k run only for milestone validation.

---

## 8) Recommended Daily Workflow

1. Pull latest candles.
2. Rebuild dataset.
3. Retrain.
4. Run ML backtest.
5. Run walk-forward.
6. Compare with previous `logs/walk_forward_ml_results.csv`.
7. Only if stable, continue to paper trading stage.
