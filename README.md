# price-monitor-toolkit

Zero-dependency Python 3.11+ toolkit for e-commerce and procurement price
monitoring: import messy price CSVs, clean them, build historical price
series, fire price alerts, compare competitor prices across platforms,
and generate Markdown monitoring reports. Standard library only — no
third-party packages to install, pin, or audit.

## Use Cases

- **E-commerce sellers** tracking competitor prices for the same SKU
  across marketplaces and reacting to drops before they lose the buy box.
- **Procurement teams** monitoring supplier price lists over time and
  flagging increases against a recent-average baseline.
- **Deal / good-price intelligence services** that collect price snapshots
  on a schedule and need drop alerts, target-price hits, and a shareable
  report instead of raw spreadsheets.
- **Data automation freelancers and agencies** who need a small, embeddable
  price-monitoring core they can wire into scheduled jobs, chat bots, or
  client dashboards without pulling in a heavy framework.
- **Analysts** who want plottable time-series CSVs (product, timestamp,
  price, platform) ready for pandas, Excel, or any charting tool.

## Feature Matrix

| Capability | Module | Key API |
| --- | --- | --- |
| CSV import (product / platform / price / timestamp) | `importer` | `load_csv`, `load_csv_text` |
| Price-format normalization (¥ / $ / € / £, thousands separators) | `importer` | `parse_price` |
| Missing / invalid row rejection with per-reason counts | `importer` | `ImportResult` |
| Extreme-outlier filtering (median-multiple method) | `importer` | `filter_outliers` |
| Historical series grouping and sorting | `series` | `build_series` |
| Max / min / average / first / last / change % statistics | `series` | `compute_stats`, `all_stats` |
| Plottable CSV export | `series` | `series_to_csv_text`, `export_series_csv` |
| Drop alert vs. recent N-day average | `alerts` | `evaluate_alerts` (`price_drop`) |
| New historical-low alert | `alerts` | `evaluate_alerts` (`new_low`) |
| Rise alert vs. recent N-day average | `alerts` | `evaluate_alerts` (`price_rise`) |
| Target-price alert | `alerts` | `evaluate_alerts` (`target_hit`) |
| Cross-platform price-gap analysis (gap, gap rate, cheapest) | `compare` | `analyze_price_gaps` |
| Markdown monitoring report (overview, alerts, gaps, trends) | `report` | `generate_markdown_report`, `write_report` |

## Installation

Requires Python 3.11 or newer. There are no runtime dependencies.

Install from a local checkout:

```bash
pip install .
```

Or run without installing, from the repository root:

```bash
PYTHONPATH=src python examples/demo.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Quick Start

```python
from price_monitor_toolkit import (
    analyze_price_gaps,
    evaluate_alerts,
    generate_markdown_report,
    load_csv,
)

result = load_csv("prices.csv")  # columns: product,platform,price,timestamp
print(result.kept, result.rejected)

alerts = evaluate_alerts(
    result.records,
    drop_threshold_pct=10.0,
    rise_threshold_pct=10.0,
    recent_days=7,
    targets={"Wireless Earbuds": 260.0},
)
gaps = analyze_price_gaps(result.records)
report = generate_markdown_report(result.records, alerts=alerts, gaps=gaps)
print(report)
```

CSV input accepts the header aliases `name`/`item` for product,
`source`/`store` for platform, and `time`/`date`/`datetime` for
timestamp. Prices may carry currency symbols and thousands separators
(for example `¥1,299.00` or `$89.99`); rows with missing fields,
non-positive or unparsable prices, or unparsable timestamps are rejected
and counted, and extreme outliers are removed per product with the
median-multiple method (default factor 8).

## Example: Real Demo Output

The following is the verbatim output of `examples/demo.py`, captured by
running `PYTHONPATH=src python examples/demo.py` against the sample data
embedded in that file (15 rows, including one negative price and one
missing price that the importer rejects):

```text
== Import ==
total=15 kept=13 rejected=2 (missing=1 invalid_price=1 bad_time=0 outlier=0)

== Product stats ==
Mechanical Keyboard: count=6 min=89.99 max=124.99 avg=106.66 first=89.99 last=124.99 change=+38.89%
USB-C Cable: count=1 min=1299.00 max=1299.00 avg=1299.00 first=1299.00 last=1299.00 change=+0.00%
Wireless Earbuds: count=6 min=249.00 max=319.00 avg=294.00 first=299.00 last=249.00 change=-16.72%

== Alerts ==
Mechanical Keyboard [price_rise] Latest price 124.99 is 26.58% above the 7-day average 98.74
Wireless Earbuds [new_low] Latest price 249.00 is a new historical low, 13.84% below the previous minimum 289.00
Wireless Earbuds [price_drop] Latest price 249.00 is 17.82% below the 7-day average 303.00
Wireless Earbuds [target_hit] Latest price 249.00 is at or below the target price 260.00

== Price gaps ==
Wireless Earbuds: min=249.00 (ShopA) max=299.00 (ShopB) gap=50.00 gap_rate=20.08%
Mechanical Keyboard: min=119.99 (ShopA) max=124.99 (ShopB) gap=5.00 gap_rate=4.17%

== Plottable CSV (first 4 lines) ==
product,timestamp,price,platform
Mechanical Keyboard,2026-01-01T09:00:00,89.99,ShopA
Mechanical Keyboard,2026-01-01T09:00:00,99.99,ShopB
Mechanical Keyboard,2026-01-05T09:00:00,94.99,ShopA

== Markdown report ==
# Price Monitoring Report

## Overview

- Records: 13
- Products: 3
- Platforms: 2
- Alerts: 4

## Alerts

| Product | Platform | Price | Rule | Change % | Detail |
| --- | --- | ---: | --- | ---: | --- |
| Mechanical Keyboard | ShopB | 124.99 | price_rise | +26.58% | Latest price 124.99 is 26.58% above the 7-day average 98.74 |
| Wireless Earbuds | ShopA | 249.00 | new_low | -13.84% | Latest price 249.00 is a new historical low, 13.84% below the previous minimum 289.00 |
| Wireless Earbuds | ShopA | 249.00 | price_drop | -17.82% | Latest price 249.00 is 17.82% below the 7-day average 303.00 |
| Wireless Earbuds | ShopA | 249.00 | target_hit | -4.23% | Latest price 249.00 is at or below the target price 260.00 |

## Price Gap Top 5

| Product | Min | Max | Gap | Gap Rate % | Cheapest | Platforms |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Wireless Earbuds | 249.00 | 299.00 | 50.00 | 20.08% | ShopA | 2 |
| Mechanical Keyboard | 119.99 | 124.99 | 5.00 | 4.17% | ShopA | 2 |

## Trend Summary

| Product | Count | Min | Max | Avg | First | Last | Change % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mechanical Keyboard | 6 | 89.99 | 124.99 | 106.66 | 89.99 | 124.99 | +38.89% |
| USB-C Cable | 1 | 1299.00 | 1299.00 | 1299.00 | 1299.00 | 1299.00 | +0.00% |
| Wireless Earbuds | 6 | 249.00 | 319.00 | 294.00 | 299.00 | 249.00 | -16.72% |
```

## Alert Rules

`evaluate_alerts` compares each product's latest record against its
history:

- `price_drop` — latest price is at least `drop_threshold_pct` below the
  average of the trailing `recent_days` window (the latest timestamp is
  excluded from its own baseline).
- `new_low` — latest price is below every earlier price for the product;
  the change is measured against the previous historical minimum.
- `price_rise` — latest price is at least `rise_threshold_pct` above the
  trailing-window average.
- `target_hit` — latest price is at or below the per-product target in
  the `targets` mapping.

Alerts are returned as `Alert` objects sorted by product and rule, each
carrying the reference price and signed change percentage so callers can
render, filter, or forward them without recomputing anything.

## Limitations

- **Input shape**: CSV only. Scraping, API polling, scheduling, and
  storage are intentionally out of scope — feed the toolkit records from
  your own collector and persist reports wherever you like.
- **Single currency per analysis**: prices are compared as plain numbers.
  Mixed-currency inputs must be converted to one currency before import;
  currency symbols are stripped, not converted.
- **Latest-record semantics**: alerts and gaps use each product's (or
  platform's) latest record. If two platforms report at the exact same
  timestamp, ordering falls back to platform name for determinism.
- **Outlier filter**: the median-multiple method needs at least 3 records
  per product; smaller groups are kept whole. Tune `outlier_factor` for
  catalogs with legitimately wide price spreads.
- **No forecasting**: statistics describe observed history (max, min,
  average, change). The toolkit does not predict future prices.
- **Timezone-naive timestamps**: timestamps are parsed as naive
  datetimes; normalize timezones upstream if your sources span regions.

## Monetization: Where This Fits

This toolkit is designed as the reusable core for paid data-automation
work, not as a standalone consumer app:

- **Price-monitoring and comparison-report services**: wrap
  `load_csv` → `evaluate_alerts` → `generate_markdown_report` in a
  scheduled job and deliver weekly competitor price-gap reports to
  e-commerce sellers or procurement teams as a retainer service.
- **Good-price intelligence tools**: use `price_drop`, `new_low`, and
  `target_hit` alerts as the signal layer for a deal-alert product
  (chat-channel posts, email digests, or a small subscription feed);
  the plottable CSV export feeds price-history charts.
- **Custom data automation gigs**: the zero-dependency, single-purpose
  modules are easy to embed in client scripts, cron jobs, and
  serverless functions where installing heavy frameworks is friction.
- **White-label reporting**: `generate_markdown_report` output converts
  cleanly to HTML/PDF with any Markdown pipeline, so the same core can
  power branded client deliverables.

Because the core is MIT-licensed and dependency-free, it can be vendored
into commercial projects without license or supply-chain overhead.

## Roadmap

- [ ] JSON and JSONL import alongside CSV.
- [ ] Per-platform alert baselines (compare a platform against its own
  history instead of the pooled product history).
- [ ] Percentage-change series export (indexed price = 100 at series
  start) for multi-product charts.
- [ ] Configurable report templates (custom sections and locales).
- [ ] Optional currency conversion hook with caller-supplied rates.
- [ ] CLI entry point (`price-monitor report prices.csv`) on top of the
  existing library API.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python examples/demo.py
```

The test suite covers the importer, series statistics, alert rules,
price-gap analysis, and report generation, plus randomized cross-checks
(`tests/test_random_reference.py`) that compare library results against
independent brute-force reference implementations over fixed-seed random
price sequences.

## License

MIT. See [LICENSE](LICENSE).
