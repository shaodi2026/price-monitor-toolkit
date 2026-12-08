# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-09

### Added

- CSV import with price-format normalization (currency symbols, thousands
  separators), missing/invalid row rejection and median-multiple outlier
  filtering.
- Historical price series grouping with max/min/average/change statistics
  and plottable CSV export.
- Alert rules: price drop vs. recent average, new historical low, price
  rise vs. recent average, and target-price hits.
- Competitor price-gap analysis using the latest price per platform.
- Markdown monitoring report generation (overview, alerts, price-gap top
  list, trend summary).
- Runnable end-to-end demo in `examples/demo.py`.
