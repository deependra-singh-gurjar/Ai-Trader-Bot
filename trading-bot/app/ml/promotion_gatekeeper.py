from pathlib import Path
import sys

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.common.config import (
    GATE_MIN_RELIABLE_FOLD_RATIO,
    GATE_MIN_WF_AVG_PF,
    GATE_MIN_WF_TOTAL_PROFIT,
    LOGS_DIR,
    PAPER_MIN_DAYS,
    PAPER_MIN_TOTAL_PROFIT,
)


def evaluate_walk_forward(results_file: Path) -> dict:
    if not results_file.exists():
        return {"pass": False, "reason": f"missing file: {results_file}"}

    df = pd.read_csv(results_file)
    if len(df) == 0:
        return {"pass": False, "reason": "walk-forward file is empty"}

    avg_pf = float(df["profit_factor"].mean())
    total_profit = float(df["total_profit"].sum())
    reliable_ratio = float(df["is_reliable"].mean())

    passed = (
        avg_pf >= GATE_MIN_WF_AVG_PF
        and total_profit >= GATE_MIN_WF_TOTAL_PROFIT
        and reliable_ratio >= GATE_MIN_RELIABLE_FOLD_RATIO
    )
    return {
        "pass": passed,
        "avg_pf": avg_pf,
        "total_profit": total_profit,
        "reliable_ratio": reliable_ratio,
    }


def evaluate_paper_trading(paper_file: Path) -> dict:
    if not paper_file.exists():
        return {"pass": False, "reason": f"missing file: {paper_file}"}

    df = pd.read_csv(paper_file)
    if len(df) == 0:
        return {"pass": False, "reason": "paper log is empty"}
    if "timestamp" not in df.columns or "pnl" not in df.columns:
        return {"pass": False, "reason": "paper log must include timestamp and pnl columns"}

    ts = pd.to_datetime(df["timestamp"], errors="coerce")
    days = int(ts.dt.date.nunique())
    total_profit = float(df["pnl"].sum())
    has_fill_cols = {"expected_fill", "realized_fill"}.issubset(df.columns)

    fill_slip = None
    if has_fill_cols:
        diff = (df["realized_fill"] - df["expected_fill"]).abs()
        fill_slip = float(diff.mean())

    passed = days >= PAPER_MIN_DAYS and total_profit >= PAPER_MIN_TOTAL_PROFIT
    return {
        "pass": passed,
        "days": days,
        "total_profit": total_profit,
        "avg_fill_deviation": fill_slip,
    }


def main() -> None:
    wf_file = LOGS_DIR / "walk_forward_ml_results.csv"
    paper_file = LOGS_DIR / "paper_trades.csv"

    wf = evaluate_walk_forward(wf_file)
    paper = evaluate_paper_trading(paper_file)

    print("\n===== PROMOTION GATEKEEPER =====")
    print(f"Walk-forward pass: {wf.get('pass')}")
    for key in ("avg_pf", "total_profit", "reliable_ratio", "reason"):
        if key in wf:
            print(f"  {key}: {wf[key]}")

    print(f"\nPaper pass: {paper.get('pass')}")
    for key in ("days", "total_profit", "avg_fill_deviation", "reason"):
        if key in paper:
            print(f"  {key}: {paper[key]}")

    stage_b = bool(wf.get("pass"))
    stage_c = bool(wf.get("pass")) and bool(paper.get("pass"))
    print("\nStage Decisions:")
    print(f"  Stage B (paper eligible): {stage_b}")
    print(f"  Stage C (live micro-size eligible): {stage_c}")


if __name__ == "__main__":
    main()
