import unittest

from app.common.risk import SurvivalRiskEngine


class TestSurvivalRiskEngine(unittest.TestCase):
    def test_global_kill_switch_triggers_at_max_loss(self) -> None:
        engine = SurvivalRiskEngine(starting_capital=500.0, max_total_loss_abs=50.0)
        engine.on_new_candle("2026-01-01")
        engine.register_closed_trade(-30.0)
        self.assertFalse(engine.halted)
        engine.register_closed_trade(-20.0)
        self.assertTrue(engine.halted)
        self.assertEqual(engine.halt_reason, "global_max_loss_reached")

    def test_position_risk_does_not_exceed_budget(self) -> None:
        engine = SurvivalRiskEngine(
            starting_capital=500.0,
            default_risk_pct=0.01,
            min_risk_pct=0.005,
            max_risk_pct=0.01,
            max_effective_leverage=2.0,
        )
        plan = engine.build_position(entry_price=100000.0, stop_price=100500.0)
        self.assertGreater(plan.size, 0.0)
        self.assertLessEqual(plan.effective_risk, plan.risk_budget + 1e-9)

    def test_daily_stop_blocks_new_trade_after_minus_2r(self) -> None:
        engine = SurvivalRiskEngine(starting_capital=500.0, default_risk_pct=0.01, daily_stop_r_multiple=2.0)
        engine.on_new_candle("2026-01-01")
        self.assertTrue(engine.can_open_trade())
        # At 1% risk and 500 equity, one R is 5.0. Lose 10.1 => below -2R.
        engine.register_closed_trade(-10.1)
        self.assertFalse(engine.can_open_trade())
        engine.on_new_candle("2026-01-02")
        self.assertTrue(engine.can_open_trade())


if __name__ == "__main__":
    unittest.main()
