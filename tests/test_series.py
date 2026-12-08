import unittest
from datetime import datetime

from price_monitor_toolkit.models import PriceRecord
from price_monitor_toolkit.series import (
    all_stats,
    build_series,
    compute_stats,
    recent_average,
    series_to_csv_text,
)


def rec(product, platform, price, day):
    return PriceRecord(product, platform, price, datetime(2026, 1, day, 9, 0, 0))


class TestSeries(unittest.TestCase):
    def setUp(self):
        self.records = [
            rec("Widget", "ShopA", 100.0, 1),
            rec("Widget", "ShopA", 120.0, 3),
            rec("Widget", "ShopB", 80.0, 5),
            rec("Gadget", "ShopA", 50.0, 2),
        ]

    def test_build_series_sorted(self):
        series = build_series(list(reversed(self.records)))
        self.assertEqual([r.price for r in series["Widget"]], [100.0, 120.0, 80.0])
        self.assertEqual(len(series["Gadget"]), 1)

    def test_compute_stats(self):
        stats = compute_stats(build_series(self.records)["Widget"])
        self.assertEqual(stats.count, 3)
        self.assertEqual(stats.max_price, 120.0)
        self.assertEqual(stats.min_price, 80.0)
        self.assertAlmostEqual(stats.avg_price, 100.0)
        self.assertEqual(stats.first_price, 100.0)
        self.assertEqual(stats.last_price, 80.0)
        self.assertAlmostEqual(stats.change_pct, -20.0)

    def test_compute_stats_empty_raises(self):
        with self.assertRaises(ValueError):
            compute_stats([])

    def test_all_stats_sorted_by_product(self):
        stats = all_stats(self.records)
        self.assertEqual([s.product for s in stats], ["Gadget", "Widget"])

    def test_recent_average_excludes_latest(self):
        series = build_series(self.records)["Widget"]
        avg = recent_average(series, days=7)
        self.assertAlmostEqual(avg, 110.0)

    def test_recent_average_window(self):
        series = build_series(self.records)["Widget"]
        avg = recent_average(series, days=2)
        self.assertAlmostEqual(avg, 120.0)

    def test_recent_average_no_window(self):
        single = [rec("Widget", "ShopA", 100.0, 1)]
        self.assertIsNone(recent_average(single, days=7))
        self.assertIsNone(recent_average([], days=7))

    def test_recent_average_invalid_days(self):
        with self.assertRaises(ValueError):
            recent_average(self.records, days=0)

    def test_series_to_csv_text(self):
        text = series_to_csv_text(self.records)
        lines = text.splitlines()
        self.assertEqual(lines[0], "product,timestamp,price,platform")
        self.assertEqual(len(lines), 5)
        self.assertEqual(lines[1], "Gadget,2026-01-02T09:00:00,50.00,ShopA")
        self.assertEqual(lines[2], "Widget,2026-01-01T09:00:00,100.00,ShopA")


if __name__ == "__main__":
    unittest.main()
