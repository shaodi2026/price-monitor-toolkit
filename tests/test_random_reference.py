"""Randomized cross-checks against brute-force reference implementations.

A fixed-seed pseudo-random generator produces price sequences; every
library result is compared with an independent brute-force computation
written directly in this file (plain loops, no library helpers).
"""
import random
import unittest
from datetime import datetime, timedelta

from price_monitor_toolkit.alerts import evaluate_alerts
from price_monitor_toolkit.compare import analyze_price_gaps
from price_monitor_toolkit.models import PriceRecord
from price_monitor_toolkit.series import compute_stats

SEED = 20261209
BASE_TIME = datetime(2026, 1, 1, 9, 0, 0)


def make_random_records(rng, products, platforms, n_per_pair):
    records = []
    for product in products:
        base = rng.uniform(20.0, 500.0)
        for platform in platforms:
            price = base * rng.uniform(0.9, 1.1)
            for i in range(n_per_pair):
                price = max(1.0, price * rng.uniform(0.85, 1.18))
                records.append(
                    PriceRecord(
                        product=product,
                        platform=platform,
                        price=round(price, 2),
                        timestamp=BASE_TIME + timedelta(days=i),
                    )
                )
    rng.shuffle(records)
    return records


def ref_stats(records, product):
    group = sorted(
        [r for r in records if r.product == product],
        key=lambda r: (r.timestamp, r.platform),
    )
    prices = [r.price for r in group]
    return {
        "count": len(group),
        "max": max(prices),
        "min": min(prices),
        "avg": sum(prices) / len(prices),
        "first": group[0].price,
        "last": group[-1].price,
        "change_pct": (group[-1].price - group[0].price) / group[0].price * 100.0,
    }


def ref_gap(records, product):
    latest = {}
    for r in records:
        if r.product != product:
            continue
        if r.platform not in latest or r.timestamp > latest[r.platform].timestamp:
            latest[r.platform] = r
    if len(latest) < 2:
        return None
    prices = {p: r.price for p, r in latest.items()}
    cheapest = min(prices, key=lambda p: prices[p])
    expensive = max(prices, key=lambda p: prices[p])
    gap = prices[expensive] - prices[cheapest]
    return {
        "min": prices[cheapest],
        "max": prices[expensive],
        "gap": gap,
        "gap_rate": gap / prices[cheapest] * 100.0,
        "cheapest": cheapest,
        "expensive": expensive,
        "count": len(latest),
    }


def ref_alert_rules(records, product, drop_pct, rise_pct, recent_days, target):
    group = sorted(
        [r for r in records if r.product == product],
        key=lambda r: (r.timestamp, r.platform),
    )
    latest = group[-1]
    start = latest.timestamp - timedelta(days=recent_days)
    window = [
        r for r in group if start <= r.timestamp <= latest.timestamp and r.timestamp != latest.timestamp
    ]
    rules = set()
    if window:
        baseline = sum(r.price for r in window) / len(window)
        change = (latest.price - baseline) / baseline * 100.0
        if change <= -drop_pct:
            rules.add("price_drop")
        if change >= rise_pct:
            rules.add("price_rise")
    earlier = [r for r in group if r.timestamp < latest.timestamp]
    if earlier and latest.price < min(r.price for r in earlier):
        rules.add("new_low")
    if target is not None and latest.price <= target:
        rules.add("target_hit")
    return rules


class TestRandomReference(unittest.TestCase):
    def test_stats_match_reference(self):
        rng = random.Random(SEED)
        products = ["Alpha", "Bravo", "Charlie"]
        records = make_random_records(rng, products, ["ShopA", "ShopB"], 12)
        for product in products:
            group = [r for r in records if r.product == product]
            stats = compute_stats(group)
            ref = ref_stats(records, product)
            self.assertEqual(stats.count, ref["count"])
            self.assertAlmostEqual(stats.max_price, ref["max"])
            self.assertAlmostEqual(stats.min_price, ref["min"])
            self.assertAlmostEqual(stats.avg_price, ref["avg"])
            self.assertAlmostEqual(stats.first_price, ref["first"])
            self.assertAlmostEqual(stats.last_price, ref["last"])
            self.assertAlmostEqual(stats.change_pct, ref["change_pct"])

    def test_gaps_match_reference(self):
        rng = random.Random(SEED + 1)
        products = ["Alpha", "Bravo", "Charlie", "Delta"]
        records = make_random_records(rng, products, ["ShopA", "ShopB", "ShopC"], 8)
        gaps = {g.product: g for g in analyze_price_gaps(records)}
        for product in products:
            ref = ref_gap(records, product)
            self.assertIsNotNone(ref)
            gap = gaps[product]
            self.assertAlmostEqual(gap.min_price, ref["min"])
            self.assertAlmostEqual(gap.max_price, ref["max"])
            self.assertAlmostEqual(gap.gap, ref["gap"])
            self.assertAlmostEqual(gap.gap_rate_pct, ref["gap_rate"])
            self.assertEqual(gap.cheapest_platform, ref["cheapest"])
            self.assertEqual(gap.most_expensive_platform, ref["expensive"])
            self.assertEqual(gap.platform_count, ref["count"])

    def test_gap_sorting_matches_reference(self):
        rng = random.Random(SEED + 2)
        records = make_random_records(rng, ["A", "B", "C", "D", "E"], ["S1", "S2"], 10)
        gaps = analyze_price_gaps(records)
        ref_rates = sorted(
            (ref_gap(records, p)["gap_rate"] for p in ["A", "B", "C", "D", "E"]),
            reverse=True,
        )
        self.assertEqual(len(gaps), len(ref_rates))
        for gap, rate in zip(gaps, ref_rates):
            self.assertAlmostEqual(gap.gap_rate_pct, rate)

    def test_alerts_match_reference(self):
        rng = random.Random(SEED + 3)
        products = ["Alpha", "Bravo", "Charlie"]
        records = make_random_records(rng, products, ["ShopA"], 14)
        targets = {"Alpha": 150.0, "Bravo": 60.0}
        alerts = evaluate_alerts(
            records,
            drop_threshold_pct=8.0,
            rise_threshold_pct=8.0,
            recent_days=5,
            targets=targets,
        )
        actual = {}
        for alert in alerts:
            actual.setdefault(alert.product, set()).add(alert.rule)
        for product in products:
            expected = ref_alert_rules(
                records, product, 8.0, 8.0, 5, targets.get(product)
            )
            self.assertEqual(actual.get(product, set()), expected, product)

    def test_many_random_rounds(self):
        for round_idx in range(5):
            rng = random.Random(SEED + 100 + round_idx)
            products = [f"P{i}" for i in range(4)]
            records = make_random_records(rng, products, ["ShopA", "ShopB"], 9)
            for product in products:
                stats = compute_stats([r for r in records if r.product == product])
                ref = ref_stats(records, product)
                self.assertAlmostEqual(stats.avg_price, ref["avg"])
                self.assertAlmostEqual(stats.change_pct, ref["change_pct"])


if __name__ == "__main__":
    unittest.main()
