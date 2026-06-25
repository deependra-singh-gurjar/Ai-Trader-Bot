import unittest

from app.common.execution import dynamic_short_tp_sl_pct


class TestExecutionModel(unittest.TestCase):
    def test_dynamic_tp_sl_respects_floor_values(self) -> None:
        tp_pct, sl_pct = dynamic_short_tp_sl_pct(
            entry_price=100000.0,
            atr_value=20.0,
            atr_tp_multiplier=2.0,
            atr_sl_multiplier=1.2,
            min_tp_pct=0.005,
            min_sl_pct=0.003,
        )
        self.assertEqual(tp_pct, 0.005)
        self.assertEqual(sl_pct, 0.003)

    def test_dynamic_tp_sl_scales_with_atr(self) -> None:
        tp_pct, sl_pct = dynamic_short_tp_sl_pct(
            entry_price=100000.0,
            atr_value=1000.0,
            atr_tp_multiplier=2.0,
            atr_sl_multiplier=1.2,
            min_tp_pct=0.005,
            min_sl_pct=0.003,
        )
        self.assertAlmostEqual(tp_pct, 0.02)
        self.assertAlmostEqual(sl_pct, 0.012)


if __name__ == "__main__":
    unittest.main()
