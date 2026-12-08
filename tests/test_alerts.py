import unittest
from datetime import datetime

from price_monitor_toolkit.alerts import evaluate_alerts
from price_monitor_toolkit.models import PriceRecord


def rec(product, price, day, platform="ShopA"):
    return PriceRecord(product, platform, price, datetime(2026, 1, day, 9, 0, 0))


class TestAlerts(unittest.TestCase):
    def test_price_drop_and_new_low(self):
        records = [rec("Widget", 100.0, 1), rec("Widget", 100.0, 3), rec("Widget", 80.0, 5)]
        alerts = evaluate_alerts(records, drop_threshold_pct=10.0, recent_days=7)
        rules = [a.rule for a in alerts]
        self.assertIn("price_drop", rules)
        self.assertIn("new_low", rules)
        drop = [a for a in alerts if a.rule == "price_drop"][0]
        self.assertAlmostEqual(drop.change_pct, -20.0)
        self.assertAlmostEqual(drop.reference_price, 100.0)

    def test_price_rise(self):
        records = [rec("Widget", 100.0, 1), rec("Widget", 100.0, 3), rec("Widget", 130.0, 5)]
        alerts = evaluate_alerts(records, rise_threshold_pct=10.0, recent_days=7)
        rules = [a.rule for a in alerts]
        self.assertIn("price_rise", rules)
        self.assertNotIn("price_drop", rules)

    def test_target_hit(self):
        records = [rec("Widget", 100.0, 1), rec("Widget", 95.0, 3)]
        alerts = evaluate_alerts(records, targets={"Widget": 96.0})
        rules = [a.rule for a in alerts]
        self.assertIn("target_hit", rules)

    def test_target_not_hit(self):
        records = [rec("Widget", 100.0, 1), rec("Widget", 95.0, 3)]
        alerts = evaluate_alerts(records, targets={"Widget": 90.0})
        self.assertNotIn("target_hit", [a.rule for a in alerts])

    def test_no_alert_when_stable(self):
        records = [rec("Widget", 100.0, 1), rec("Widget", 101.0, 3), rec("Widget", 100.0, 5)]
        alerts = evaluate_alerts(records, drop_threshold_pct=10.0, rise_threshold_pct=10.0)
        self.assertEqual(alerts, [])

    def test_single_record_no_history_alerts(self):
        alerts = evaluate_alerts([rec("Widget", 100.0, 1)])
        self.assertEqual(alerts, [])

    def test_alerts_sorted(self):
        records = [
            rec("Bravo", 100.0, 1), rec("Bravo", 70.0, 3),
            rec("Alpha", 100.0, 1), rec("Alpha", 70.0, 3),
        ]
        alerts = evaluate_alerts(records, drop_threshold_pct=10.0)
        keys = [(a.product, a.rule) for a in alerts]
        self.assertEqual(keys, sorted(keys))

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            evaluate_alerts([], drop_threshold_pct=-1.0)


if __name__ == "__main__":
    unittest.main()
