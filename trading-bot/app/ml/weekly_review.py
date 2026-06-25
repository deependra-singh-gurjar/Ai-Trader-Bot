from pathlib import Path
import sys

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.common.config import LOGS_DIR


def main() -> None:
    paper_file = LOGS_DIR / "paper_trades.csv"
    if not paper_file.exists():
        raise FileNotFoundError(f"Missing file: {paper_file}")

    df = pd.read_csv(paper_file)
    if "timestamp" not in df.columns or "pnl" not in df.columns:
        raise ValueError("paper_trades.csv must contain timestamp and pnl columns")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["week"] = df["timestamp"].dt.to_period("W").astype(str)

    out_rows = []
    for week, wk in df.groupby("week"):
        trades = wk["pnl"].tolist()
        wins = [x for x in trades if x > 0]
        losses = [x for x in trades if x <= 0]
        total_profit = float(sum(trades))
        expectancy = total_profit / len(trades) if trades else 0.0
        profit_factor = abs(sum(wins) / sum(losses)) if losses and sum(losses) != 0 else 0.0

        equity = 0.0
        peak = 0.0
        max_dd = 0.0
        for pnl in trades:
            equity += pnl
            if equity > peak:
                peak = equity
            dd = peak - equity
            if dd > max_dd:
                max_dd = dd

        violations = int(wk["violation"].sum()) if "violation" in wk.columns else 0
        out_rows.append(
            {
                "week": week,
                "trades": len(trades),
                "profit_factor": round(profit_factor, 4),
                "expectancy": round(expectancy, 4),
                "max_drawdown": round(max_dd, 4),
                "total_profit": round(total_profit, 4),
                "rule_violations": violations,
            }
        )

    out = pd.DataFrame(out_rows).sort_values("week")
    out_file = LOGS_DIR / "weekly_review.csv"
    out.to_csv(out_file, index=False)

    print("\n===== WEEKLY REVIEW =====")
    print(out)
    print(f"\nSaved: {out_file}")


if __name__ == "__main__":
    main()
