"""Core data models for price-monitor-toolkit."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PriceRecord:
    """One observed price for a product on a platform at a point in time."""

    product: str
    platform: str
    price: float
    timestamp: datetime

    def __post_init__(self) -> None:
        if not self.product or not self.product.strip():
            raise ValueError("product must be non-empty")
        if not self.platform or not self.platform.strip():
            raise ValueError("platform must be non-empty")
        if self.price <= 0:
            raise ValueError("price must be positive")


@dataclass(frozen=True)
class ProductStats:
    """Aggregated statistics for one product's price series."""

    product: str
    count: int
    max_price: float
    min_price: float
    avg_price: float
    first_price: float
    last_price: float
    change_pct: float
    first_time: datetime
    last_time: datetime


@dataclass(frozen=True)
class Alert:
    """A single alert produced by the alert rules."""

    product: str
    platform: str
    price: float
    timestamp: datetime
    rule: str
    detail: str
    reference_price: float
    change_pct: float


@dataclass(frozen=True)
class PriceGap:
    """Cross-platform price gap for one product (latest price per platform)."""

    product: str
    max_price: float
    min_price: float
    gap: float
    gap_rate_pct: float
    cheapest_platform: str
    most_expensive_platform: str
    platform_count: int


@dataclass
class ImportResult:
    """Result of a CSV import: kept records plus rejection accounting."""

    records: list[PriceRecord]
    total_rows: int
    rejected_missing: int
    rejected_invalid_price: int
    rejected_bad_time: int
    rejected_outlier: int

    @property
    def kept(self) -> int:
        return len(self.records)

    @property
    def rejected(self) -> int:
        return (
            self.rejected_missing
            + self.rejected_invalid_price
            + self.rejected_bad_time
            + self.rejected_outlier
        )
