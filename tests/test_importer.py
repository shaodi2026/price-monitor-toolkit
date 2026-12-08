import unittest
from datetime import datetime

from price_monitor_toolkit.importer import (
    filter_outliers,
    load_csv_text,
    parse_price,
    parse_timestamp,
)
from price_monitor_toolkit.models import PriceRecord


class TestParsePrice(unittest.TestCase):
    def test_currency_and_thousands(self):
        self.assertEqual(parse_price("¥1,299.00"), 1299.00)
        self.assertEqual(parse_price("$89.99"), 89.99)
        self.assertEqual(parse_price(" €1,000 "), 1000.00)
        self.assertEqual(parse_price("￥42.5"), 42.5)

    def test_plain_and_plus(self):
        self.assertEqual(parse_price("123.45"), 123.45)
        self.assertEqual(parse_price("+10"), 10.0)

    def test_unparsable(self):
        self.assertIsNone(parse_price(""))
        self.assertIsNone(parse_price(None))
        self.assertIsNone(parse_price("abc"))
        self.assertIsNone(parse_price("¥"))


class TestParseTimestamp(unittest.TestCase):
    def test_iso(self):
        self.assertEqual(
            parse_timestamp("2026-01-01 09:00:00"), datetime(2026, 1, 1, 9, 0, 0)
        )

    def test_date_only_and_slash(self):
        self.assertEqual(parse_timestamp("2026-01-02"), datetime(2026, 1, 2))
        self.assertEqual(parse_timestamp("2026/01/03"), datetime(2026, 1, 3))

    def test_bad(self):
        self.assertIsNone(parse_timestamp("not-a-date"))
        self.assertIsNone(parse_timestamp(""))


class TestLoadCsvText(unittest.TestCase):
    def test_cleaning_counts(self):
        text = (
            "product,platform,price,timestamp\n"
            "Widget,ShopA,¥100.00,2026-01-01 09:00:00\n"
            "Widget,ShopA,-5,2026-01-02 09:00:00\n"
            "Widget,ShopA,0,2026-01-02 10:00:00\n"
            "Widget,ShopA,,2026-01-03 09:00:00\n"
            ",ShopA,50,2026-01-03 09:00:00\n"
            "Widget,ShopA,50,bad-time\n"
            "Widget,ShopA,110.00,2026-01-04 09:00:00\n"
        )
        result = load_csv_text(text)
        self.assertEqual(result.total_rows, 7)
        self.assertEqual(result.kept, 2)
        self.assertEqual(result.rejected_invalid_price, 2)
        self.assertEqual(result.rejected_missing, 2)
        self.assertEqual(result.rejected_bad_time, 1)
        self.assertEqual(result.rejected_outlier, 0)
        self.assertEqual(result.rejected, 5)

    def test_header_aliases(self):
        text = (
            "name,source,price,date\n"
            "Widget,ShopA,10.00,2026-01-01\n"
        )
        result = load_csv_text(text)
        self.assertEqual(result.kept, 1)
        self.assertEqual(result.records[0].product, "Widget")
        self.assertEqual(result.records[0].platform, "ShopA")

    def test_empty_input(self):
        result = load_csv_text("")
        self.assertEqual(result.total_rows, 0)
        self.assertEqual(result.kept, 0)


class TestFilterOutliers(unittest.TestCase):
    def _rec(self, price, day):
        return PriceRecord("Widget", "ShopA", price, datetime(2026, 1, day))

    def test_median_multiple_removes_extreme(self):
        records = [self._rec(p, i + 1) for i, p in enumerate([100, 101, 99, 100, 10000])]
        kept, removed = filter_outliers(records, factor=8.0)
        self.assertEqual(removed, 1)
        self.assertEqual(len(kept), 4)
        self.assertTrue(all(r.price < 1000 for r in kept))

    def test_small_group_kept_whole(self):
        records = [self._rec(100, 1), self._rec(10000, 2)]
        kept, removed = filter_outliers(records, factor=8.0)
        self.assertEqual(removed, 0)
        self.assertEqual(len(kept), 2)

    def test_invalid_factor(self):
        with self.assertRaises(ValueError):
            filter_outliers([], factor=1.0)


if __name__ == "__main__":
    unittest.main()
