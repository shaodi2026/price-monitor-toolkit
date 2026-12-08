"""Alert rules over price series.

Rules
-----
- ``price_drop``: latest price is at least ``drop_threshold_pct`` below
  the average of the trailing ``recent_days`` window.
- ``new_low``: latest price is below every earlier price for the product
  (a new historical low); ``change_pct`` is measured against the previous
  historical minimum.
- ``price_rise``: latest price is at least ``rise_threshold_pct`` above
  the trailing-window average.
- ``target_hit``: latest price is at or below the configured target
  price for the product.
"""
from __future__ import annotations

from .models import Alert, PriceRecord
from .series import build_series, recent_average


def _latest(records: list[PriceRecord]) -> PriceRecord:
    return sorted(records, key=lambda r: (r.timestamp, r.platform))[-1]


def evaluate_alerts(
    records: list[PriceRecord],
    drop_threshold_pct: float = 10.0,
    rise_threshold_pct: float = 10.0,
    recent_days: int = 7,
    targets: dict[str, float] | None = None,
) -> list[Alert]:
    """Evaluate all alert rules and return alerts sorted by product/rule."""
    if drop_threshold_pct < 0 or rise_threshold_pct < 0:
        raise ValueError("thresholds must be non-negative")
    targets = targets or {}
    alerts: list[Alert] = []
    series = build_series(records)
    for product in sorted(series):
        group = series[product]
        if not group:
            continue
        latest = _latest(group)
        baseline = recent_average(group, days=recent_days)
        if baseline is not None and baseline > 0:
            change = (latest.price - baseline) / baseline * 100.0
            if change <= -drop_threshold_pct:
                alerts.append(
                    Alert(
                        product=product,
                        platform=latest.platform,
                        price=latest.price,
                        timestamp=latest.timestamp,
                        rule="price_drop",
                        detail=(
                            f"Latest price {latest.price:.2f} is {abs(change):.2f}% below "
                            f"the {recent_days}-day average {baseline:.2f}"
                        ),
                        reference_price=baseline,
                        change_pct=change,
                    )
                )
            if change >= rise_threshold_pct:
                alerts.append(
                    Alert(
                        product=product,
                        platform=latest.platform,
                        price=latest.price,
                        timestamp=latest.timestamp,
                        rule="price_rise",
                        detail=(
                            f"Latest price {latest.price:.2f} is {change:.2f}% above "
                            f"the {recent_days}-day average {baseline:.2f}"
                        ),
                        reference_price=baseline,
                        change_pct=change,
                    )
                )
        earlier = [r for r in group if r.timestamp < latest.timestamp]
        if earlier:
            prev_min = min(r.price for r in earlier)
            if latest.price < prev_min:
                change = (latest.price - prev_min) / prev_min * 100.0
                alerts.append(
                    Alert(
                        product=product,
                        platform=latest.platform,
                        price=latest.price,
                        timestamp=latest.timestamp,
                        rule="new_low",
                        detail=(
                            f"Latest price {latest.price:.2f} is a new historical low, "
                            f"{abs(change):.2f}% below the previous minimum {prev_min:.2f}"
                        ),
                        reference_price=prev_min,
                        change_pct=change,
                    )
                )
        if product in targets:
            target = targets[product]
            if latest.price <= target:
                change = (latest.price - target) / target * 100.0 if target else 0.0
                alerts.append(
                    Alert(
                        product=product,
                        platform=latest.platform,
                        price=latest.price,
                        timestamp=latest.timestamp,
                        rule="target_hit",
                        detail=(
                            f"Latest price {latest.price:.2f} is at or below "
                            f"the target price {target:.2f}"
                        ),
                        reference_price=target,
                        change_pct=change,
                    )
                )
    alerts.sort(key=lambda a: (a.product, a.rule))
    return alerts
