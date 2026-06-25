def compute_max_drawdown(trades: list[float]) -> float:
    if not trades:
        return 0.0

    equity = 0.0
    peak = 0.0
    max_dd = 0.0

    for pnl in trades:
        equity += pnl
        if equity > peak:
            peak = equity
        drawdown = peak - equity
        if drawdown > max_dd:
            max_dd = drawdown

    return max_dd


def summarize_trade_pnls(trades: list[float]) -> dict:
    wins = [x for x in trades if x > 0]
    losses = [x for x in trades if x <= 0]

    win_rate = (len(wins) / len(trades) * 100) if trades else 0.0
    total_profit = sum(trades)
    expectancy = (total_profit / len(trades)) if trades else 0.0

    profit_factor = 0.0
    if losses:
        profit_factor = abs(sum(wins) / sum(losses))

    avg_win = (sum(wins) / len(wins)) if wins else 0.0
    avg_loss = (sum(losses) / len(losses)) if losses else 0.0
    max_drawdown = compute_max_drawdown(trades)

    return {
        "trades": len(trades),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": win_rate,
        "profit_factor": profit_factor,
        "total_profit": total_profit,
        "expectancy": expectancy,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "max_drawdown": max_drawdown,
    }
