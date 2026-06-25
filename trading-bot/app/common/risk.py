from dataclasses import dataclass

from app.common.config import (
    DAILY_STOP_R_MULTIPLE,
    DEFAULT_RISK_PER_TRADE_PCT,
    DRAWDOWN_SCALE_DOWN_TRIGGER_PCT,
    MAX_EFFECTIVE_LEVERAGE,
    MAX_RISK_PER_TRADE_PCT,
    MAX_TOTAL_LOSS_ABS,
    MIN_RISK_PER_TRADE_PCT,
    SCALE_DOWN_RISK_STEP_PCT,
    SCALE_UP_RISK_STEP_PCT,
    SCALING_EQUITY_MILESTONE_PCT,
    STARTING_CAPITAL,
)


@dataclass
class PositionPlan:
    size: float
    risk_budget: float
    effective_risk: float
    stop_distance: float


class SurvivalRiskEngine:
    def __init__(
        self,
        starting_capital: float = STARTING_CAPITAL,
        max_total_loss_abs: float = MAX_TOTAL_LOSS_ABS,
        min_risk_pct: float = MIN_RISK_PER_TRADE_PCT,
        max_risk_pct: float = MAX_RISK_PER_TRADE_PCT,
        default_risk_pct: float = DEFAULT_RISK_PER_TRADE_PCT,
        daily_stop_r_multiple: float = DAILY_STOP_R_MULTIPLE,
        max_effective_leverage: float = MAX_EFFECTIVE_LEVERAGE,
        scaling_equity_milestone_pct: float = SCALING_EQUITY_MILESTONE_PCT,
        scale_up_risk_step_pct: float = SCALE_UP_RISK_STEP_PCT,
        drawdown_scale_down_trigger_pct: float = DRAWDOWN_SCALE_DOWN_TRIGGER_PCT,
        scale_down_risk_step_pct: float = SCALE_DOWN_RISK_STEP_PCT,
    ) -> None:
        self.starting_capital = float(starting_capital)
        self.max_total_loss_abs = float(max_total_loss_abs)
        self.min_risk_pct = float(min_risk_pct)
        self.max_risk_pct = float(max_risk_pct)
        self.risk_pct = max(min(float(default_risk_pct), self.max_risk_pct), self.min_risk_pct)
        self.daily_stop_r_multiple = float(daily_stop_r_multiple)
        self.max_effective_leverage = float(max_effective_leverage)
        self.scaling_equity_milestone_pct = float(scaling_equity_milestone_pct)
        self.scale_up_risk_step_pct = float(scale_up_risk_step_pct)
        self.drawdown_scale_down_trigger_pct = float(drawdown_scale_down_trigger_pct)
        self.scale_down_risk_step_pct = float(scale_down_risk_step_pct)

        self.equity = float(starting_capital)
        self.peak_equity = float(starting_capital)
        self.total_realized_pnl = 0.0
        self.max_drawdown_abs = 0.0
        self.halted = False
        self.halt_reason = ""

        self.current_day = None
        self.day_realized_pnl = 0.0
        self.day_risk_unit = self.equity * self.risk_pct

        self.next_scale_equity = self.starting_capital * (1.0 + self.scaling_equity_milestone_pct)

    def on_new_candle(self, day_key: str) -> None:
        if self.current_day == day_key:
            return
        self.current_day = day_key
        self.day_realized_pnl = 0.0
        self.day_risk_unit = self.equity * self.risk_pct

    def can_open_trade(self) -> bool:
        if self.halted:
            return False
        return self.day_realized_pnl > -(self.daily_stop_r_multiple * self.day_risk_unit)

    def build_position(self, entry_price: float, stop_price: float) -> PositionPlan:
        stop_distance = abs(stop_price - entry_price)
        if stop_distance <= 0 or entry_price <= 0 or self.equity <= 0:
            return PositionPlan(size=0.0, risk_budget=0.0, effective_risk=0.0, stop_distance=stop_distance)

        risk_budget = self.equity * self.risk_pct
        size_by_risk = risk_budget / stop_distance

        max_notional = self.equity * self.max_effective_leverage
        size_by_leverage = max_notional / entry_price

        size = min(size_by_risk, size_by_leverage)
        if size < 0:
            size = 0.0

        effective_risk = size * stop_distance
        return PositionPlan(
            size=size,
            risk_budget=risk_budget,
            effective_risk=effective_risk,
            stop_distance=stop_distance,
        )

    def register_closed_trade(self, pnl: float) -> None:
        self.total_realized_pnl += pnl
        self.day_realized_pnl += pnl
        self.equity = self.starting_capital + self.total_realized_pnl

        if self.equity > self.peak_equity:
            self.peak_equity = self.equity

        drawdown_abs = self.peak_equity - self.equity
        if drawdown_abs > self.max_drawdown_abs:
            self.max_drawdown_abs = drawdown_abs

        if self.total_realized_pnl <= -self.max_total_loss_abs:
            self.halted = True
            self.halt_reason = "global_max_loss_reached"

        self._update_dynamic_risk_pct()

    def _update_dynamic_risk_pct(self) -> None:
        if self.peak_equity > 0:
            dd_pct = (self.peak_equity - self.equity) / self.peak_equity
        else:
            dd_pct = 0.0

        if dd_pct >= self.drawdown_scale_down_trigger_pct:
            self.risk_pct = max(self.min_risk_pct, self.risk_pct - self.scale_down_risk_step_pct)
            return

        while self.equity >= self.next_scale_equity:
            self.risk_pct = min(self.max_risk_pct, self.risk_pct + self.scale_up_risk_step_pct)
            self.next_scale_equity *= 1.0 + self.scaling_equity_milestone_pct

    def snapshot(self) -> dict:
        dd_pct = ((self.peak_equity - self.equity) / self.peak_equity) if self.peak_equity else 0.0
        return {
            "equity": self.equity,
            "risk_pct": self.risk_pct,
            "total_realized_pnl": self.total_realized_pnl,
            "max_drawdown_abs": self.max_drawdown_abs,
            "drawdown_pct": dd_pct * 100.0,
            "halted": self.halted,
            "halt_reason": self.halt_reason,
        }
