import unittest
from datetime import datetime

from price_monitor_toolkit.compare import analyze_price_gaps, latest_per_platform
from price_monitor_toolkit.models import PriceRecord


def rec(product, platform, price, day):
    return PriceRecord(product, platform, price, datetime(2026, 1, day, 9, 0, 0))


class TestCompare(unittest.TestCase):
    def setUp(self):
        self.records = [
            rec("Widget", "ShopA", 100.0, 1),
            rec("Widget", "ShopA", 90.0, 5),
            rec("Widget", "ShopB", 120.0, 1),
            rec("Widget", "ShopB", 110.0, 5),
            rec("Gadget", "ShopA", 50.0, 1),
            rec("Gadget", "ShopB", 55.0, 1),
            rec("Solo", "ShopA", 10.0, 1),
        ]

    def test_latest_per_platform(self):
        latest = latest_per_platform(self.records)
        self.assertEqual(latest["Widget"]["ShopA"].price, 90.0)
        self.assertEqual(latest["Widget"]["ShopB"].price, 110.0)

    def test_gap_values(self):
        gaps = {g.product: g for g in analyze_price_gaps(self.records)}
        widget = gaps["Widget"]
        self.assertEqual(widget.min_price, 90.0)
        self.assertEqual(widget.max_price, 110.0)
        self.assertEqual(widget.gap, 20.0)
        self.assertAlmostEqual(widget.gap_rate_pct, 20.0 / 90.0 * 100.0)
        self.assertEqual(widget.cheapest_platform, "ShopA")
        self.assertEqual(widget.most_expensive_platform, "ShopB")
        self.assertEqual(widget.platform_count, 2)

    def test_single_platform_excluded(self):
        products = [g.product for g in analyze_price_gaps(self.records)]
        self.assertNotIn("Solo", products)

    def test_sorted_by_gap_rate_desc(self):
        gaps = analyze_price_gaps(self.records)
        rates = [g.gap_rate_pct for g in gaps]
        self.assertEqual(rates, sorted(rates, reverse=True))
        self.assertEqual(gaps[0].product, "Widget")

    def test_empty(self):
        self.assertEqual(analyze_price_gaps([]), [])


if __name__ == "__main__":
    unittest.main()
