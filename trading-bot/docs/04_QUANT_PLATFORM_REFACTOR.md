# Quant Platform Refactor (Phase 1)

## Why this refactor

The prior research scripts duplicated indicator, feature, and rule logic across multiple files.
That creates model drift, inconsistent backtests, and slower iteration.

This phase establishes a shared quant core so every strategy path uses the same definitions.

## Core architecture introduced

New shared modules under `app/common/`:

- `config.py`: canonical paths and strategy/model constants.
- `indicators.py`: shared EMA/RSI/ATR computation.
- `features.py`: single feature-row builder and target generation helper.
- `rules.py`: single rule-based short signal function.
- `metrics.py`: unified trade PnL summary.
- `modeling.py`: centralized model construction.

## Scripts migrated

- `app/ml/build_ml_dataset.py`
- `app/ml/train_ml_model.py`
- `app/ml/ml_strategy_backtest.py`
- `app/ml/hybrid_strategy_backtest.py`
- `app/backtest/rule_strategy_backtest.py`

All migrated scripts now consume the shared core, reducing logic duplication and path drift.

## Canonical files

Configured in `app/common/config.py`:

- Candles: `data/btcusdt_50000.csv`
- ML dataset: `data/ml_trade_dataset.csv`
- Model: `models/trade_model.json`

## Engineering impact

- Lower maintenance cost: one place for core quant logic.
- Faster research: feature/rule updates propagate to all pipelines.
- Better scientific hygiene: consistent train/backtest definitions.
- Easier productionization: config-driven entry points.

## Next recommended phases

1. Add transaction cost and slippage model across all backtests.
2. Add experiment tracking (`run_id`, params, metrics, artifact paths).
3. Build paper-trading daemon with risk limits and kill-switch.
4. Add nightly drift monitor comparing live features vs training distribution.

## Validation status update

- Walk-forward validation is now implemented in `app/ml/walk_forward_validation.py`.
- Results are persisted to `logs/walk_forward_ml_results.csv`.
- Current tuned default for ML-only threshold is `0.80` to keep fold-level trade counts statistically usable.
- Current hybrid strategy remains underperforming due low signal frequency and requires rule redesign.
