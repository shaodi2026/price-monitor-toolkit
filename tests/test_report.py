import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from price_monitor_toolkit.models import PriceRecord
from price_monitor_toolkit.report import generate_markdown_report, write_report


def rec(product, platform, price, day):
    return PriceRecord(product, platform, price, datetime(2026, 1, day, 9, 0, 0))


class TestReport(unittest.TestCase):
    def setUp(self):
        self.records = [
            rec("Widget", "ShopA", 100.0, 1),
            rec("Widget", "ShopB", 120.0, 1),
            rec("Widget", "ShopA", 80.0, 5),
            rec("Widget", "ShopB", 110.0, 5),
        ]

    def test_report_sections(self):
        report = generate_markdown_report(self.records)
        self.assertIn("# Price Monitoring Report", report)
        self.assertIn("## Overview", report)
        self.assertIn("## Alerts", report)
        self.assertIn("## Price Gap Top 5", report)
        self.assertIn("## Trend Summary", report)
        self.assertIn("- Records: 4", report)
        self.assertIn("Widget", report)

    def test_report_custom_title_and_top_n(self):
        report = generate_markdown_report(self.records, top_n=3, title="Weekly Prices")
        self.assertIn("# Weekly Prices", report)
        self.assertIn("## Price Gap Top 3", report)

    def test_report_empty_records(self):
        report = generate_markdown_report([])
        self.assertIn("No alerts.", report)
        self.assertIn("No cross-platform price gaps.", report)
        self.assertIn("No data.", report)

    def test_report_invalid_top_n(self):
        with self.assertRaises(ValueError):
            generate_markdown_report(self.records, top_n=0)

    def test_write_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.md"
            out = write_report(self.records, path)
            self.assertEqual(out, path)
            self.assertIn("## Overview", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
