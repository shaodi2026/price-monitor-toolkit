"""Competitor price-gap analysis across platforms."""
from __future__ import annotations

from .models import PriceGap, PriceRecord


def latest_per_platform(records: list[PriceRecord]) -> dict[str, dict[str, PriceRecord]]:
    """Return ``{product: {platform: latest_record}}``."""
    latest: dict[str, dict[str, PriceRecord]] = {}
    for rec in records:
        per_platform = latest.setdefault(rec.product, {})
        current = per_platform.get(rec.platform)
        if current is None or rec.timestamp > current.timestamp:
            per_platform[rec.platform] = rec
    return latest


def analyze_price_gaps(records: list[PriceRecord]) -> list[PriceGap]:
    """Compute per-product cross-platform gaps, sorted by gap rate desc.

    Only products observed on at least two platforms are included. The
    gap uses each platform's latest price. ``gap_rate_pct`` is
    ``(max - min) / min * 100``.
    """
    latest = latest_per_platform(records)
    gaps: list[PriceGap] = []
    for product in latest:
        per_platform = latest[product]
        if len(per_platform) < 2:
            continue
        entries = sorted(per_platform.items(), key=lambda kv: kv[1].price)
        cheapest_platform, cheapest = entries[0]
        expensive_platform, expensive = entries[-1]
        gap = expensive.price - cheapest.price
        gap_rate = gap / cheapest.price * 100.0 if cheapest.price else 0.0
        gaps.append(
            PriceGap(
                product=product,
                max_price=expensive.price,
                min_price=cheapest.price,
                gap=gap,
                gap_rate_pct=gap_rate,
                cheapest_platform=cheapest_platform,
                most_expensive_platform=expensive_platform,
                platform_count=len(per_platform),
            )
        )
    gaps.sort(key=lambda g: (-g.gap_rate_pct, g.product))
    return gaps
