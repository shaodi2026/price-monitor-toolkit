"""CSV import and data cleaning for price records.

Cleaning rules
--------------
- Price format normalization: currency symbols (¥ $ € £ ￥), thousands
  separators (commas), surrounding whitespace and a leading ``+`` are
  stripped before parsing as float.
- Missing values: rows with an empty product, platform, price or
  timestamp are rejected.
- Invalid prices: unparsable prices, zero and negative prices are
  rejected.
- Extreme outliers: per product, prices outside
  ``[median / factor, median * factor]`` are rejected (median-multiple
  method). Groups with fewer than 3 records are never outlier-filtered.
"""
from __future__ import annotations

import csv
import io
import statistics
from datetime import datetime
from pathlib import Path

from .models import ImportResult, PriceRecord

_CURRENCY_CHARS = "¥￥$€£"
_HEADER_ALIASES = {
    "product": "product",
    "name": "product",
    "item": "product",
    "platform": "platform",
    "source": "platform",
    "store": "platform",
    "price": "price",
    "timestamp": "timestamp",
    "time": "timestamp",
    "date": "timestamp",
    "datetime": "timestamp",
}
_TIME_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y/%m/%d",
)


def parse_price(raw: str | None) -> float | None:
    """Parse a human price string into a float, or None if unparsable."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    for ch in _CURRENCY_CHARS:
        text = text.replace(ch, "")
    text = text.replace(",", "").replace("，", "").replace(" ", "").strip()
    if text.startswith("+"):
        text = text[1:]
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_timestamp(raw: str | None) -> datetime | None:
    """Parse an ISO-like timestamp string, or None if unparsable."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        for fmt in _TIME_FORMATS:
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        return None


def filter_outliers(
    records: list[PriceRecord], factor: float = 8.0
) -> tuple[list[PriceRecord], int]:
    """Remove extreme outliers per product via the median-multiple method.

    Returns ``(kept_records, removed_count)``. A record is an outlier when
    its price is below ``median / factor`` or above ``median * factor``
    for its product group. Groups with fewer than 3 records are kept whole.
    """
    if factor <= 1:
        raise ValueError("factor must be > 1")
    groups: dict[str, list[PriceRecord]] = {}
    for rec in records:
        groups.setdefault(rec.product, []).append(rec)
    kept: list[PriceRecord] = []
    removed = 0
    for product in groups:
        group = groups[product]
        if len(group) < 3:
            kept.extend(group)
            continue
        median = statistics.median(r.price for r in group)
        low = median / factor
        high = median * factor
        for rec in group:
            if rec.price < low or rec.price > high:
                removed += 1
            else:
                kept.append(rec)
    kept.sort(key=lambda r: (r.product, r.timestamp, r.platform))
    return kept, removed


def _normalize_header(header: str) -> str:
    key = header.strip().lower()
    return _HEADER_ALIASES.get(key, key)


def load_csv_text(text: str, outlier_factor: float = 8.0) -> ImportResult:
    """Import price records from CSV text with full cleaning applied."""
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        return ImportResult([], 0, 0, 0, 0, 0)
    field_map = {name: _normalize_header(name) for name in reader.fieldnames if name}
    records: list[PriceRecord] = []
    total = 0
    rejected_missing = 0
    rejected_invalid_price = 0
    rejected_bad_time = 0
    for row in reader:
        total += 1
        normalized = {}
        for raw_key, value in row.items():
            if raw_key is None:
                continue
            normalized[field_map.get(raw_key, raw_key)] = value
        product = (normalized.get("product") or "").strip()
        platform = (normalized.get("platform") or "").strip()
        raw_price = normalized.get("price")
        raw_time = normalized.get("timestamp")
        if not product or not platform or raw_price is None or str(raw_price).strip() == "" or raw_time is None or str(raw_time).strip() == "":
            rejected_missing += 1
            continue
        price = parse_price(str(raw_price))
        if price is None or price <= 0:
            rejected_invalid_price += 1
            continue
        timestamp = parse_timestamp(str(raw_time))
        if timestamp is None:
            rejected_bad_time += 1
            continue
        records.append(
            PriceRecord(product=product, platform=platform, price=price, timestamp=timestamp)
        )
    kept, removed_outliers = filter_outliers(records, factor=outlier_factor)
    return ImportResult(
        records=kept,
        total_rows=total,
        rejected_missing=rejected_missing,
        rejected_invalid_price=rejected_invalid_price,
        rejected_bad_time=rejected_bad_time,
        rejected_outlier=removed_outliers,
    )


def load_csv(path: str | Path, outlier_factor: float = 8.0) -> ImportResult:
    """Import price records from a CSV file with full cleaning applied."""
    text = Path(path).read_text(encoding="utf-8-sig")
    return load_csv_text(text, outlier_factor=outlier_factor)
