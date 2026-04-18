"""Provider contracts for market data collection.

These models carry source provenance and warning metadata across provider
adapters without importing any concrete data-source libraries.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Literal, Protocol

from pydantic import BaseModel, Field


DataProviderName = Literal["akshare", "tushare", "auto", "yfinance"]


class ProviderWarning(BaseModel):
    """A warning emitted while normalizing provider data."""

    code: str
    message: str
    field: str | None = None


class ProviderMetadata(BaseModel):
    """Source metadata for data returned by a provider."""

    provider: DataProviderName
    endpoint: str
    unit: str | None = None
    generated_at: datetime
    warnings: list[ProviderWarning] = Field(default_factory=list)


class ProviderResult(BaseModel):
    """Normalized provider output plus optional durable artifact metadata."""

    code: str
    metadata: ProviderMetadata
    output_path: Path | None = None
    content: str | None = None


class MarketDataProvider(Protocol):
    """Minimal provider interface for market data collection."""

    name: DataProviderName

    def collect_market_data(
        self, code: str, output_path: Path | None = None
    ) -> ProviderResult:
        """Collect market data for a stock code."""
        ...
