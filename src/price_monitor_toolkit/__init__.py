"""price-monitor-toolkit: zero-dependency price monitoring utilities."""

from .alerts import evaluate_alerts
from .compare import analyze_price_gaps, latest_per_platform
from .importer import filter_outliers, load_csv, load_csv_text, parse_price, parse_timestamp
from .models import Alert, ImportResult, PriceGap, PriceRecord, ProductStats
from .report import generate_markdown_report, write_report
from .series import (
    all_stats,
    build_series,
    compute_stats,
    export_series_csv,
    recent_average,
    series_to_csv_text,
)

__version__ = "0.1.0"

__all__ = [
    "Alert",
    "ImportResult",
    "PriceGap",
    "PriceRecord",
    "ProductStats",
    "all_stats",
    "analyze_price_gaps",
    "build_series",
    "compute_stats",
    "evaluate_alerts",
    "export_series_csv",
    "filter_outliers",
    "generate_markdown_report",
    "latest_per_platform",
    "load_csv",
    "load_csv_text",
    "parse_price",
    "parse_timestamp",
    "recent_average",
    "series_to_csv_text",
    "write_report",
]
