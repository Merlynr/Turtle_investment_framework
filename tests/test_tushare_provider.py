"""Tests for the Tushare provider adapter."""

import importlib
import sys

from scripts.data_providers import TushareProvider


class FakeTushareClient:
    created_tokens = []

    def __init__(self, token):
        self.created_tokens.append(token)

    def assemble_data_pack(self, code):
        return f"# {code}\n数据来源: Tushare Pro\n鏁版嵁鏉ユ簮: Tushare Pro"


def test_tushare_provider_instantiates_client_lazily(tmp_path):
    FakeTushareClient.created_tokens = []
    provider = TushareProvider(token="fake-token", client_factory=FakeTushareClient)

    assert FakeTushareClient.created_tokens == []

    output_path = tmp_path / "data_pack_market.md"
    result = provider.collect_market_data("600887.SH", output_path=output_path)

    assert FakeTushareClient.created_tokens == ["fake-token"]
    assert result.code == "600887.SH"
    assert result.metadata.provider == "tushare"
    assert result.metadata.endpoint == "TushareClient.assemble_data_pack"
    assert result.output_path == output_path
    assert output_path.read_text(encoding="utf-8") == result.content


def test_tushare_provider_reuses_client_after_first_collection(tmp_path):
    FakeTushareClient.created_tokens = []
    provider = TushareProvider(token="fake-token", client_factory=FakeTushareClient)

    provider.collect_market_data("600887.SH", output_path=tmp_path / "first.md")
    provider.collect_market_data("000858.SZ", output_path=tmp_path / "second.md")

    assert FakeTushareClient.created_tokens == ["fake-token"]


def test_importing_tushare_collector_does_not_import_akshare():
    sys.modules.pop("akshare", None)
    module = importlib.import_module("tushare_collector")
    importlib.reload(module)

    assert "akshare" not in sys.modules
