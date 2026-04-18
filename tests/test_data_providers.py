"""Tests for provider model contracts."""

from datetime import datetime, timezone
from pathlib import Path

from scripts.data_providers import (
    MarketDataProvider,
    ProviderMetadata,
    ProviderResult,
    ProviderWarning,
)


def test_provider_warning_fields():
    warning = ProviderWarning(
        code="MISSING_FIELD",
        message="field unavailable",
        field="roe",
    )

    assert warning.code == "MISSING_FIELD"
    assert warning.message == "field unavailable"
    assert warning.field == "roe"


def test_provider_metadata_fields():
    warning = ProviderWarning(code="UNIT_ASSUMPTION", message="unit normalized")
    generated_at = datetime(2026, 4, 18, tzinfo=timezone.utc)

    metadata = ProviderMetadata(
        provider="akshare",
        endpoint="stock_financial_report_sina",
        unit="yuan",
        generated_at=generated_at,
        warnings=[warning],
    )

    assert metadata.provider == "akshare"
    assert metadata.endpoint == "stock_financial_report_sina"
    assert metadata.unit == "yuan"
    assert metadata.generated_at == generated_at
    assert metadata.warnings == [warning]


def test_provider_result_path_and_utf8_content(tmp_path):
    generated_at = datetime(2026, 4, 18, tzinfo=timezone.utc)
    metadata = ProviderMetadata(
        provider="akshare",
        endpoint="test-endpoint",
        unit="source-native",
        generated_at=generated_at,
    )
    output_path = tmp_path / "data_pack_market.md"
    content = "数据来源: AKShare\n鏁版嵁鏉ユ簮: AKShare"

    result = ProviderResult(
        code="600887.SH",
        metadata=metadata,
        output_path=output_path,
        content=content,
    )
    result.output_path.write_text(result.content, encoding="utf-8")

    assert isinstance(result.output_path, Path)
    assert output_path.read_text(encoding="utf-8") == content


def test_market_data_provider_is_importable():
    assert MarketDataProvider is not None
