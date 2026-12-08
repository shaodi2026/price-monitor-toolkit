"""End-to-end demo for price-monitor-toolkit.

Run from the repository root:

    PYTHONPATH=src python examples/demo.py
"""
from __future__ import annotations

from price_monitor_toolkit import (
    all_stats,
    analyze_price_gaps,
    evaluate_alerts,
    generate_markdown_report,
    load_csv_text,
    series_to_csv_text,
)

SAMPLE_CSV = """product,platform,price,timestamp
Wireless Earbuds,ShopA,¥299.00,2026-01-01 09:00:00
Wireless Earbuds,ShopB,¥319.00,2026-01-01 09:00:00
Wireless Earbuds,ShopA,¥289.00,2026-01-03 09:00:00
Wireless Earbuds,ShopB,¥309.00,2026-01-03 09:00:00
Wireless Earbuds,ShopA,¥249.00,2026-01-08 09:00:00
Wireless Earbuds,ShopB,¥299.00,2026-01-07 09:00:00
Mechanical Keyboard,ShopA,$89.99,2026-01-01 09:00:00
Mechanical Keyboard,ShopB,$99.99,2026-01-01 09:00:00
Mechanical Keyboard,ShopA,$94.99,2026-01-05 09:00:00
Mechanical Keyboard,ShopB,$109.99,2026-01-05 09:00:00
Mechanical Keyboard,ShopA,$119.99,2026-01-08 09:00:00
Mechanical Keyboard,ShopB,$124.99,2026-01-08 09:00:00
USB-C Cable,ShopA,"¥1,299.00",2026-01-01 09:00:00
USB-C Cable,ShopA,-5,2026-01-02 09:00:00
USB-C Cable,ShopA,,2026-01-03 09:00:00
"""


def main() -> None:
    result = load_csv_text(SAMPLE_CSV)
    print("== Import ==")
    print(
        f"total={result.total_rows} kept={result.kept} rejected={result.rejected} "
        f"(missing={result.rejected_missing} invalid_price={result.rejected_invalid_price} "
        f"bad_time={result.rejected_bad_time} outlier={result.rejected_outlier})"
    )
    print()
    print("== Product stats ==")
    for stat in all_stats(result.records):
        print(
            f"{stat.product}: count={stat.count} min={stat.min_price:.2f} "
            f"max={stat.max_price:.2f} avg={stat.avg_price:.2f} "
            f"first={stat.first_price:.2f} last={stat.last_price:.2f} "
            f"change={stat.change_pct:+.2f}%"
        )
    print()
    print("== Alerts ==")
    alerts = evaluate_alerts(
        result.records,
        drop_threshold_pct=10.0,
        rise_threshold_pct=10.0,
        recent_days=7,
        targets={"Wireless Earbuds": 260.0},
    )
    for alert in alerts:
        print(f"{alert.product} [{alert.rule}] {alert.detail}")
    print()
    print("== Price gaps ==")
    for gap in analyze_price_gaps(result.records):
        print(
            f"{gap.product}: min={gap.min_price:.2f} ({gap.cheapest_platform}) "
            f"max={gap.max_price:.2f} ({gap.most_expensive_platform}) "
            f"gap={gap.gap:.2f} gap_rate={gap.gap_rate_pct:.2f}%"
        )
    print()
    print("== Plottable CSV (first 4 lines) ==")
    csv_lines = series_to_csv_text(result.records).splitlines()
    for line in csv_lines[:4]:
        print(line)
    print()
    print("== Markdown report ==")
    print(generate_markdown_report(result.records, alerts=alerts))


if __name__ == "__main__":
    main()
