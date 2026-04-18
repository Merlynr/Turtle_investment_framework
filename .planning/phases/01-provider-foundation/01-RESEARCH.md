# Phase 1 Research: Provider Foundation

## Phase Goal

Establish the data-provider abstraction, configuration, and compatibility safeguards needed before adding AKShare as a default provider.

## Requirements Covered

- DATA-01: AKShare default collection without `TUSHARE_TOKEN`.
- DATA-02: Optional Tushare Pro through `DATA_PROVIDER=tushare` and `TUSHARE_TOKEN`.
- DATA-03: Provider selection through configuration or CLI flag.
- DATA-04: Provider output records source, endpoint/adapter, unit assumptions, timestamp, and warnings.
- DATA-07: Existing `scripts/tushare_collector.py` behavior and imports continue to work.
- COMP-03: New paths use cross-platform path handling.
- COMP-04: New Markdown, JSON, and HTML reads/writes explicitly use UTF-8.
- SAFE-01: `.env.sample` contains placeholders only and no real tokens.

## Existing System Notes

The current repository is strongly Tushare-shaped. `scripts/tushare_collector.py` defines `TushareClient`, imports `tushare as ts`, and re-exports constants/mixins used by tests and external code. Many tests patch `tushare_collector.ts` and import `TushareClient` directly, so Phase 1 must not move or rename that class.

Configuration currently lives in `scripts/config.py`, with `_load_env_file()`, `get_token()`, `get_api_url()`, `validate_stock_code()`, PDF helpers, and UTF-8 `.env` loading. This is the right place to add provider configuration helpers, but the Tushare token behavior should remain available for Tushare-specific code.

The data-pack assembly layer currently prints `*数据来源: Tushare Pro*` in Tushare assembly methods. Phase 1 does not need to rewrite data-pack assembly; it only needs a provider metadata contract so Phase 2 can generate AKShare artifacts honestly.

## Recommended Implementation Shape

Add a new provider package without changing the Tushare mixin stack:

```text
scripts/data_providers/
  __init__.py
  base.py
  tushare_provider.py
```

`base.py` should define small, testable models and protocols:

- `ProviderWarning`
- `ProviderMetadata`
- `ProviderResult`
- `MarketDataProvider`
- `DataProviderName`

The initial `MarketDataProvider` interface should be intentionally narrow for Phase 1:

```python
class MarketDataProvider(Protocol):
    name: str

    def collect_market_data(self, code: str, output_path: Path | None = None) -> ProviderResult:
        ...
```

Do not require all eventual AKShare methods in Phase 1. A broad interface would force fake methods before endpoint mapping is validated.

Add `scripts/data_providers/tushare_provider.py` as an adapter around existing `TushareClient`. It should import `TushareClient` from `tushare_collector`, call `assemble_data_pack()` or `refresh_market_sections()` in later phases, and return `ProviderResult`. For Phase 1, the wrapper can be structural and covered by mocks without changing CLI behavior.

Add config helpers in `scripts/config.py`:

- `get_data_provider(default: str = "akshare") -> str`
- `validate_data_provider(value: str) -> str`

Accepted values:

- `akshare`
- `tushare`
- `auto`

Rules:

- Missing `DATA_PROVIDER` defaults to `akshare`.
- Values are case-insensitive.
- Invalid values raise `ValueError` with accepted values.
- `get_token()` remains Tushare-specific and should not be called for AKShare provider selection.

Update `.env.sample`:

```text
# Data provider: akshare (default), tushare, or auto
DATA_PROVIDER=akshare

# Required only when DATA_PROVIDER=tushare or when using Tushare-enhanced paths
TUSHARE_TOKEN=your_token_here
```

Update `requirements.txt`:

```text
akshare>=1.18.55,<2.0
pydantic>=2.13.2,<3.0
```

If the implementer chooses dataclasses instead of pydantic, the plan must remove the pydantic requirement. The project research recommended pydantic for explicit provider metadata, but standard dataclasses are also acceptable if the plan makes fields concrete and tests them.

## Compatibility Boundaries

`scripts/tushare_collector.py` must not import AKShare in Phase 1.

Existing tests that patch these names must continue to work:

- `tushare_collector.ts`
- `tushare_collector.TushareClient`
- `tushare_collector.time.sleep`
- constants re-exported from `tushare_collector`

`scripts/data_providers/tushare_provider.py` may import from `tushare_collector`. The dependency direction is one-way:

```text
data_providers.tushare_provider -> tushare_collector
tushare_collector -/-> data_providers
```

## Validation Architecture

Phase 1 should be verified with focused tests that do not require live Tushare or AKShare calls.

### Config Tests

Add or extend `tests/test_config.py`:

- `get_data_provider()` returns `akshare` when env and `.env` do not set `DATA_PROVIDER`.
- `get_data_provider()` normalizes `TUSHARE` to `tushare`.
- `get_data_provider()` accepts `akshare`, `tushare`, and `auto`.
- Invalid provider raises `ValueError` and error text contains `akshare`, `tushare`, and `auto`.
- `get_data_provider()` does not require `TUSHARE_TOKEN`.

### Provider Model Tests

Add `tests/test_data_providers.py`:

- `ProviderMetadata` stores `provider`, `endpoint`, `unit`, `generated_at`, and `warnings`.
- `ProviderWarning` stores `code`, `message`, and optional `field`.
- `ProviderResult` stores normalized `code`, metadata, optional output path, and generated content.
- UTF-8 content can be written/read through a helper or model field without encoding errors.

### Tushare Wrapper Tests

Add tests with mocks:

- `TushareProvider` does not instantiate `TushareClient` until collection is requested.
- `TushareProvider` calls the existing `TushareClient` class when collection is requested.
- Importing `scripts.tushare_collector` does not import `akshare`.

### Safety Checks

- `.env.sample` contains `DATA_PROVIDER=akshare`.
- `.env.sample` contains `TUSHARE_TOKEN=your_token_here`.
- `.env.sample` does not contain a token-looking 40+ hex-character value.

## Plan Implications

Recommended plan split:

1. Configuration and dependencies: `requirements.txt`, `.env.sample`, `scripts/config.py`, config tests.
2. Provider model/interface package: `scripts/data_providers/base.py`, package init, model tests.
3. Tushare adapter compatibility: `scripts/data_providers/tushare_provider.py`, wrapper tests, ensure `tushare_collector.py` remains untouched except if a tiny import-safe helper is needed.

## Risks

- Adding pydantic may be heavier than needed; keep the model surface small.
- Over-designing the provider interface may force Phase 2 into incorrect AKShare assumptions.
- Accidentally reading `TUSHARE_TOKEN` for AKShare default would defeat the purpose of the project.
- Modifying Tushare collector imports can break many existing tests.

## Research Complete
