"""Markdown monitoring report generation."""
from __future__ import annotations

from pathlib import Path

from .alerts import evaluate_alerts
from .compare import analyze_price_gaps
from .models import Alert, PriceGap, PriceRecord
from .series import all_stats


def generate_markdown_report(
    records: list[PriceRecord],
    alerts: list[Alert] | None = None,
    gaps: list[PriceGap] | None = None,
    top_n: int = 5,
    title: str = "Price Monitoring Report",
) -> str:
    """Build a Markdown report: overview, alerts, price-gap top, trends."""
    if top_n <= 0:
        raise ValueError("top_n must be positive")
    if alerts is None:
        alerts = evaluate_alerts(records)
    if gaps is None:
        gaps = analyze_price_gaps(records)
    stats = all_stats(records)
    products = sorted({r.product for r in records})
    platforms = sorted({r.platform for r in records})
    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append("## Overview")
    lines.append("")
    lines.append(f"- Records: {len(records)}")
    lines.append(f"- Products: {len(products)}")
    lines.append(f"- Platforms: {len(platforms)}")
    lines.append(f"- Alerts: {len(alerts)}")
    lines.append("")
    lines.append("## Alerts")
    lines.append("")
    if alerts:
        lines.append("| Product | Platform | Price | Rule | Change % | Detail |")
        lines.append("| --- | --- | ---: | --- | ---: | --- |")
        for alert in alerts:
            lines.append(
                f"| {alert.product} | {alert.platform} | {alert.price:.2f} | "
                f"{alert.rule} | {alert.change_pct:+.2f}% | {alert.detail} |"
            )
    else:
        lines.append("No alerts.")
    lines.append("")
    lines.append(f"## Price Gap Top {top_n}")
    lines.append("")
    if gaps:
        lines.append("| Product | Min | Max | Gap | Gap Rate % | Cheapest | Platforms |")
        lines.append("| --- | ---: | ---: | ---: | ---: | --- | ---: |")
        for gap in gaps[:top_n]:
            lines.append(
                f"| {gap.product} | {gap.min_price:.2f} | {gap.max_price:.2f} | "
                f"{gap.gap:.2f} | {gap.gap_rate_pct:.2f}% | {gap.cheapest_platform} | "
                f"{gap.platform_count} |"
            )
    else:
        lines.append("No cross-platform price gaps.")
    lines.append("")
    lines.append("## Trend Summary")
    lines.append("")
    if stats:
        lines.append("| Product | Count | Min | Max | Avg | First | Last | Change % |")
        lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for stat in stats:
            lines.append(
                f"| {stat.product} | {stat.count} | {stat.min_price:.2f} | "
                f"{stat.max_price:.2f} | {stat.avg_price:.2f} | {stat.first_price:.2f} | "
                f"{stat.last_price:.2f} | {stat.change_pct:+.2f}% |"
            )
    else:
        lines.append("No data.")
    lines.append("")
    return "\n".join(lines)


def write_report(
    records: list[PriceRecord],
    path: str | Path,
    alerts: list[Alert] | None = None,
    gaps: list[PriceGap] | None = None,
    top_n: int = 5,
    title: str = "Price Monitoring Report",
) -> Path:
    """Write the Markdown report to ``path`` and return the path."""
    out = Path(path)
    out.write_text(
        generate_markdown_report(records, alerts=alerts, gaps=gaps, top_n=top_n, title=title),
        encoding="utf-8",
    )
    return out
