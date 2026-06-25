# AI Trader Bot

Quant research and backtesting platform for BTC/USDT short strategies.

## Repository structure

```text
app/
  common/        # Shared quant core (config, indicators, features, rules, metrics, model builder)
  collector/     # Market data download and validation scripts
  backtest/      # Rule-based backtests
  ml/            # ML dataset build, training, ML-only and hybrid backtests
  optimizer/     # Parameter search tools
archive/         # Legacy experiments and snapshots
docs/            # Product and engineering documents
data/            # Local datasets (ignored by git)
models/          # Local model artifacts (ignored by git)
logs/            # Runtime logs (ignored by git)
```

## Setup

```bash
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

## Canonical workflow

```bash
./venv/bin/python app/ml/build_ml_dataset.py
./venv/bin/python app/ml/train_ml_model.py
./venv/bin/python app/ml/walk_forward_validation.py
./venv/bin/python app/backtest/rule_strategy_backtest.py
./venv/bin/python app/ml/ml_strategy_backtest.py
./venv/bin/python app/ml/hybrid_strategy_backtest.py
```

Use the venv interpreter for all runs. System Python on this machine may miss required packages.

## Core config

All canonical paths and strategy constants are defined in `app/common/config.py`.
Update values there instead of hardcoding script-level constants.
