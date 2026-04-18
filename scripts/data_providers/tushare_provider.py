"""Tushare provider adapter.

This wraps the existing TushareClient without changing the legacy collector
module. The client is imported and instantiated lazily so importing provider
contracts never requires a token or a live Tushare connection.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .base import DataProviderName, ProviderMetadata, ProviderResult


class TushareProvider:
    """Thin adapter around the existing TushareClient."""

    name: DataProviderName = "tushare"

    def __init__(
        self,
        token: str,
        client_factory: Callable[[str], Any] | None = None,
    ) -> None:
        self._token = token
        self._client_factory = client_factory
        self._client: Any | None = None

    def _get_client(self) -> Any:
        if self._client is None:
            if self._client_factory is None:
                from tushare_collector import TushareClient

                self._client_factory = TushareClient
            self._client = self._client_factory(self._token)
        return self._client

    def collect_market_data(
        self, code: str, output_path: Path | None = None
    ) -> ProviderResult:
        """Collect a data pack through the existing TushareClient."""
        client = self._get_client()
        content = client.assemble_data_pack(code)
        path = Path(output_path) if output_path is not None else None
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

        metadata = ProviderMetadata(
            provider="tushare",
            endpoint="TushareClient.assemble_data_pack",
            unit="source-native",
            generated_at=datetime.now(timezone.utc),
        )
        return ProviderResult(
            code=code,
            metadata=metadata,
            output_path=path,
            content=content,
        )
