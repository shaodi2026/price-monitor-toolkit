"""Historical price series: grouping, statistics and plottable CSV export."""
from __future__ import annotations

import csv
import io
from datetime import datetime, timedelta
from pathlib import Path

from .models import PriceRecord, ProductStats


def build_series(records: list[PriceRecord]) -> dict[str, list[PriceRecord]]:
    """Group records by product, each series sorted by timestamp."""
    series: dict[str, list[PriceRecord]] = {}
    for rec in records:
        series.setdefault(rec.product, []).append(rec)
    for product in series:
        series[product].sort(key=lambda r: (r.timestamp, r.platform))
    return series


def compute_stats(series_records: list[PriceRecord]) -> ProductStats:
    """Compute max/min/average/change statistics for one product series."""
    if not series_records:
        raise ValueError("series_records must be non-empty")
    ordered = sorted(series_records, key=lambda r: (r.timestamp, r.platform))
    prices = [r.price for r in ordered]
    first = ordered[0]
    last = ordered[-1]
    change_pct = (last.price - first.price) / first.price * 100.0 if first.price else 0.0
    return ProductStats(
        product=first.product,
        count=len(ordered),
        max_price=max(prices),
        min_price=min(prices),
        avg_price=sum(prices) / len(prices),
        first_price=first.price,
        last_price=last.price,
        change_pct=change_pct,
        first_time=first.timestamp,
        last_time=last.timestamp,
    )


def all_stats(records: list[PriceRecord]) -> list[ProductStats]:
    """Compute statistics for every product, sorted by product name."""
    series = build_series(records)
    return [compute_stats(series[p]) for p in sorted(series)]


def recent_average(
    series_records: list[PriceRecord],
    days: int,
    reference: datetime | None = None,
    exclude_latest: bool = True,
) -> float | None:
    """Average price over the trailing ``days`` window.

    The window ends at ``reference`` (default: the latest timestamp) and
    starts ``days`` before it. When ``exclude_latest`` is True the record
    at the reference time itself is left out, so callers can compare the
    latest price against its recent history. Returns None when the window
    contains no records.
    """
    if days <= 0:
        raise ValueError("days must be positive")
    if not series_records:
        return None
    ordered = sorted(series_records, key=lambda r: (r.timestamp, r.platform))
    ref = reference if reference is not None else ordered[-1].timestamp
    start = ref - timedelta(days=days)
    window = []
    for rec in ordered:
        if rec.timestamp < start or rec.timestamp > ref:
            continue
        if exclude_latest and rec.timestamp == ref and rec is ordered[-1]:
            continue
        if exclude_latest and rec.timestamp == ref:
            # Skip every record sharing the latest timestamp so the
            # reference price never contaminates its own baseline.
            continue
        window.append(rec)
    if not window:
        return None
    return sum(r.price for r in window) / len(window)


def series_to_csv_text(records: list[PriceRecord]) -> str:
    """Render records as plottable CSV text (product,timestamp,price,platform)."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["product", "timestamp", "price", "platform"])
    ordered = sorted(records, key=lambda r: (r.product, r.timestamp, r.platform))
    for rec in ordered:
        writer.writerow(
            [rec.product, rec.timestamp.isoformat(), f"{rec.price:.2f}", rec.platform]
        )
    return buffer.getvalue()


def export_series_csv(records: list[PriceRecord], path: str | Path) -> Path:
    """Write plottable CSV to ``path`` and return the path."""
    out = Path(path)
    out.write_text(series_to_csv_text(records), encoding="utf-8")
    return out
