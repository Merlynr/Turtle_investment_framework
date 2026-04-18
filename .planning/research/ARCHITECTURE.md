# Architecture Patterns

**Domain:** Brownfield Python stock analysis framework becoming a local Streamlit workbench
**Project:** Turtle Investment Framework Web Workbench
**Researched:** 2026-04-18
**Overall confidence:** HIGH for brownfield structure, MEDIUM for AKShare parity details until adapter implementation validates endpoint coverage

## Executive Recommendation

Structure the system as an additive local workbench around the existing file artifacts and commands, not as a rewrite of the current Tushare collector. The stable contract should remain the generated files under `output/{code}_{company}/`, especially `data_pack_market.md`, `data_pack_report.md`, `qualitative_report.md`, final Turtle analysis markdown, and optional HTML reports.

Add a thin application/service layer that can be called by Streamlit and CLI wrappers. Behind that layer, introduce provider adapters for AKShare, Tushare, and yfinance. The provider boundary should return normalized data plus source metadata; Markdown assembly should remain a separate component. This keeps `scripts/tushare_collector.py`, `.claude/commands/business-analysis.md`, and `.claude/commands/turtle-analysis.md` compatible while letting AKShare become the default data path.

Do not make Streamlit call Tushare, AKShare, PDF parsing, or report conversion logic directly. Streamlit should collect user intent and files, then call workbench services. Services should own validation, path creation, task logging, subprocess wrapping where needed, and durable output writes.

## Current Brownfield Shape

| Existing Area | Current Responsibility | Architecture Implication |
|---------------|------------------------|--------------------------|
| `scripts/tushare_collector.py` | CLI facade, Tushare API setup, retry/rate limit, cache, assembly entry point | Keep as public compatibility entry point; move new provider selection into a new wrapper instead of breaking imports. |
| `scripts/tushare_modules/assembly.py` | Builds `data_pack_market.md`, refreshes selected sections, computes warnings | Treat output markdown shape as stable; progressively extract assembly from Tushare assumptions. |
| `scripts/tushare_modules/financials.py` | Tushare-shaped section methods for basic info, market data, financials, indicators, HK/US variants | Do not force AKShare into this class directly unless using a compatibility adapter; provider normalization should hide field differences. |
| `scripts/screener_core.py` | Independent Tushare-specific two-tier screener with Parquet cache | Leave separate for v1; later introduce provider-backed screener only after data-pack path is stable. |
| `scripts/config.py` | `.env` loading, Tushare token, stock code validation, PDF validation | Extend carefully; split provider settings later, but preserve current token behavior and errors. |
| `scripts/pdf_preprocessor.py` | PDF validation, extraction, section JSON generation | Use through service wrapper and existing CLI; do not duplicate parsing in Streamlit. |
| `scripts/report_to_html.py` | Markdown-to-HTML dashboard generation | Wrap as a task step callable from UI; preserve CLI. |
| `.claude/commands/*.md` | Agent workflows that rely on specific output files and CLI commands | Compatibility contract: same files, same default paths, same command behavior. |

## Recommended Architecture

```text
Streamlit UI
  |
  v
Workbench services
  |-- input/evidence service
  |-- data collection service
  |-- report browsing service
  |-- task/log service
  |
  v
Domain layer
  |-- provider registry
  |-- provider adapters: AKShare, Tushare, yfinance
  |-- canonical data models and source manifest
  |-- data-pack assembler
  |
  v
Existing scripts and artifacts
  |-- tushare_collector.py remains supported
  |-- pdf_preprocessor.py remains supported
  |-- report_to_html.py remains supported
  |-- .claude command workflows remain supported
  |
  v
output/{code}_{company}/ durable workspace
```

The key dependency direction is UI -> services -> domain -> providers/scripts -> output files. No lower layer should import Streamlit. Existing scripts may import new domain services after migration, but new services should initially wrap existing scripts to reduce risk.

## Component Boundaries

| Component | Responsibility | Owns | Must Not Own |
|-----------|----------------|------|--------------|
| `streamlit_app.py` / UI pages | Local user input, provider choice, file upload, progress display, report browsing | Widgets, session state, presentation | Data fetching, PDF parsing, markdown assembly, token handling internals |
| `scripts/workbench/services.py` | Orchestrates user actions into durable tasks | `collect_data_pack`, `save_inputs`, `build_image_evidence`, `run_pdf_preprocess`, `render_html` | Provider endpoint details |
| `scripts/workbench/tasks.py` | Task IDs, status files, log capture, subprocess execution | `output/{code}_{company}/tasks/*.jsonl`, command stdout/stderr | Business logic |
| `scripts/workbench/paths.py` | Canonical output path creation | `output/{code}_{company}/`, safe filenames, Windows path handling | UI state |
| `scripts/providers/base.py` | Provider protocol and canonical return models | Interfaces, typed result objects, source metadata | Provider-specific API imports |
| `scripts/providers/akshare_provider.py` | Default A-share data provider | AKShare endpoint calls, AKShare field mapping | Markdown report writing |
| `scripts/providers/tushare_provider.py` | Optional enhanced provider | Existing Tushare client integration, token-only behavior | Streamlit UI concerns |
| `scripts/providers/yfinance_provider.py` | Supplemental fallback provider | HK/US or market-price fallback where appropriate | A-share fundamental parity claims |
| `scripts/data_pack/assembler.py` | Converts canonical data and source manifest to `data_pack_market.md` | Section order, unavailable markers, source annotations | API calls |
| Existing `scripts/tushare_collector.py` | Backward-compatible CLI | Current args and imports | Streamlit-only behavior |

## Provider Boundary

Use a provider protocol that exposes business capabilities, not raw vendor endpoint names. Vendor endpoint names belong inside adapters.

Recommended capability surface:

```python
class MarketDataProvider(Protocol):
    provider_id: str

    def supports(self, normalized_code: str) -> ProviderSupport: ...
    def get_basic_info(self, code: str) -> ProviderFrame: ...
    def get_market_snapshot(self, code: str) -> ProviderFrame: ...
    def get_price_history(self, code: str, years: int = 10) -> ProviderFrame: ...
    def get_income_statement(self, code: str) -> ProviderFrame: ...
    def get_balance_sheet(self, code: str) -> ProviderFrame: ...
    def get_cashflow(self, code: str) -> ProviderFrame: ...
    def get_dividends(self, code: str) -> ProviderFrame: ...
    def get_holders(self, code: str) -> ProviderFrame: ...
    def get_segments(self, code: str) -> ProviderFrame: ...
    def get_financial_indicators(self, code: str) -> ProviderFrame: ...
    def get_risk_free_rate(self) -> ProviderFrame: ...
```

Each `ProviderFrame` should carry:

| Field | Purpose |
|-------|---------|
| `data: pandas.DataFrame` | Normalized rows where possible |
| `source_provider` | `akshare`, `tushare`, `yfinance`, or `manual` |
| `source_endpoint` | Actual vendor function/API used |
| `fetched_at` | Timestamp for evidence and refresh behavior |
| `unit` | Currency/unit before and after normalization |
| `confidence` | `HIGH`, `MEDIUM`, `LOW` |
| `missing_fields` | Fields expected by assembler but unavailable |
| `warnings` | Unit conversion, fallback, stale data, empty data |

For v1, the Tushare provider can wrap the existing `TushareClient` and may return already assembled Markdown for compatibility. The AKShare provider should not pretend to have Tushare parity; it should fill available sections and mark unavailable fields explicitly in the manifest and markdown.

## Data Flow

### Data Collection Flow

```text
User enters code/provider in Streamlit or CLI
  -> validate_stock_code-compatible normalization
  -> workbench paths create output/{code}_{company}/
  -> provider registry selects AKShare by default, Tushare if requested/tokened, yfinance as fallback only
  -> provider adapter fetches frames
  -> normalization maps vendor fields to canonical names
  -> data-pack assembler writes data_pack_market.md
  -> source_manifest.json records endpoints, missing fields, warnings
  -> task log records command, status, duration, error if any
```

### Input Evidence Flow

```text
User uploads PDF/text/markdown/images
  -> input service saves originals under output/{code}_{company}/inputs/
  -> text/markdown copied into supplemental_inputs.md
  -> image uploads copied under inputs/images/
  -> labels/notes serialized into image_evidence.md and image_evidence.json
  -> PDF path passed to existing pdf_preprocessor.py when preprocessing is requested
  -> data_pack_report.md remains downstream Agent-produced or degraded if absent
```

### Report Browsing Flow

```text
Streamlit scans output/{code}_{company}/
  -> report service classifies known artifacts
  -> markdown displayed directly
  -> HTML generated only when requested via report_to_html.py wrapper
  -> downloads served from local files
```

### Claude Command Compatibility Flow

```text
/business-analysis
  -> can keep calling scripts/tushare_collector.py unchanged
  -> later may call scripts/collect_data.py --provider tushare|akshare
  -> must still produce output/{code}_{company}/data_pack_market.md

/turtle-analysis
  -> refresh-market compatibility must remain for Tushare
  -> provider-agnostic refresh can be added later for AKShare
  -> must still read qualitative_report.md, data_pack_market.md, optional data_pack_report.md
```

## File Layout

Recommended additive layout:

```text
streamlit_app.py
scripts/
  collect_data.py                  # new provider-aware CLI; does not replace tushare_collector.py yet
  workbench/
    __init__.py
    paths.py
    services.py
    tasks.py
    evidence.py
    reports.py
  providers/
    __init__.py
    base.py
    registry.py
    akshare_provider.py
    tushare_provider.py
    yfinance_provider.py
    normalization.py
  data_pack/
    __init__.py
    assembler.py
    sections.py
    source_manifest.py
  tushare_collector.py             # keep existing facade and public imports
  tushare_modules/                 # keep current mixin modules
output/
  {code}_{company}/
    data_pack_market.md
    source_manifest.json
    supplemental_inputs.md
    image_evidence.md
    image_evidence.json
    inputs/
      annual_report.pdf
      images/
    tasks/
      {task_id}.jsonl
    qualitative_report.md
    data_pack_report.md
    *_analysis_report.md
```

Keep `.claude/commands/` unchanged until a specific compatibility phase updates command text. Command changes should be small and should preserve the old Tushare command examples.

## Build Order Implications

1. **Stabilize shared paths and task logging first.**
   This gives Streamlit and CLI the same output contract and makes failures diagnosable. It is low risk because it can wrap existing commands without changing provider logic.

2. **Add provider interfaces and Tushare adapter second.**
   Start with an adapter that calls existing `TushareClient` so tests can prove the abstraction preserves current behavior. This prevents AKShare work from changing the known-good Tushare flow.

3. **Add AKShare adapter third, with explicit missing-field handling.**
   AKShare should be default for A-share collection only after its output produces a usable `data_pack_market.md` and a source manifest that flags unavailable sections. Do not block v1 on perfect parity.

4. **Add provider-aware CLI before Streamlit orchestration.**
   A new `scripts/collect_data.py --provider akshare|tushare|auto` gives both UI and PowerShell users a stable command target and enables test coverage without driving a browser.

5. **Build Streamlit UI around services.**
   Start with stock input, provider selection, file uploads, task logs, and report browsing. Avoid embedding collector code in Streamlit callbacks.

6. **Integrate PDF/text/image evidence.**
   Save durable files first, then wire PDF preprocessing, then expose generated artifacts in report browsing.

7. **Update Claude commands last.**
   Once provider-aware CLI behavior is stable, update `/business-analysis` to mention AKShare default and Tushare optional mode. Keep `/turtle-analysis` refresh semantics conservative because existing refresh-market is section-specific and Tushare-shaped.

## Integration Points With Existing Scripts

| Existing Script/Command | Integration Strategy | Compatibility Risk |
|-------------------------|----------------------|--------------------|
| `scripts/tushare_collector.py` | Keep current args; optionally delegate internally to `scripts.collect_data` only after parity tests. | High if imports like `from tushare_collector import TushareClient` break; preserve facade exports. |
| `scripts/tushare_modules/*` | Leave in place; extract reusable formatting/assembly gradually. | Medium because mixins assume `_safe_call` and Tushare field names. |
| `scripts/screener_core.py` | Keep as Tushare-only v1; expose from UI as an optional Tushare screener later. | High if forced through AKShare too early; screener uses endpoint-specific field supersets. |
| `scripts/pdf_preprocessor.py` | Call via service wrapper or direct import `run_pipeline`; preserve CLI for Claude command. | Medium because PDF extraction can be slow and should write logs/status. |
| `scripts/report_to_html.py` | Use as optional report conversion task. | Low; artifact-based boundary is clean. |
| `.claude/commands/business-analysis.md` | Keep file names and output paths; later switch collection command to provider-aware CLI. | High if output paths or artifact names change. |
| `.claude/commands/turtle-analysis.md` | Preserve refresh-market behavior for Tushare; add AKShare refresh only after source-aware section refresh exists. | Medium-high because current refresh parses markdown sections by numeric headings. |

## Patterns to Follow

### Pattern 1: Artifact-First Integration

**What:** Existing and new entry points communicate through durable files under `output/{code}_{company}/`.

**When:** Any workflow crossing UI, CLI, PDF preprocessing, Claude commands, and report conversion.

**Example:**

```python
workspace = WorkbenchPaths.for_stock(code, company_name)
result = data_service.collect_market_pack(
    code=code,
    provider_id="akshare",
    output_path=workspace.data_pack_market,
)
workspace.source_manifest.write_json(result.manifest)
```

### Pattern 2: Provider Adapter + Canonical Manifest

**What:** Provider adapters normalize data and always disclose source, endpoint, unit, and missing fields.

**When:** Every external data source call.

**Example:**

```python
frame = provider.get_income_statement(code)
manifest.add(
    section="income",
    provider=frame.source_provider,
    endpoint=frame.source_endpoint,
    missing_fields=frame.missing_fields,
    confidence=frame.confidence,
)
```

### Pattern 3: Thin UI, Service-Owned Work

**What:** Streamlit only gathers inputs and displays results; services execute work.

**When:** Data collection, uploads, PDF preprocessing, HTML rendering, task logging.

**Example:**

```python
if submitted:
    task = workbench.collect_data_pack(request)
    st.session_state["last_task_id"] = task.id
```

Streamlit official docs confirm current support for multi-file upload through `st.file_uploader`, session state across reruns, forms to avoid immediate reruns, and caching primitives for expensive data/resource loading. Use those features at the UI boundary, not in provider or domain modules.

## Anti-Patterns to Avoid

### Anti-Pattern 1: Editing Tushare Mixins Into Multi-Provider Mixins

**What:** Adding `if provider == "akshare"` branches throughout `financials.py` and `assembly.py`.

**Why bad:** The current mixins are Tushare-shaped, store intermediate frames in `self._store`, and rely on endpoint names. Adding AKShare branches there will spread provider differences across the whole codebase.

**Instead:** Put AKShare mapping inside `akshare_provider.py` and have assembly consume canonical frames or provider-produced section results.

### Anti-Pattern 2: Streamlit as Orchestrator and Domain Layer

**What:** UI callbacks directly call AKShare/Tushare, write markdown, save PDFs, and run subprocesses.

**Why bad:** Streamlit reruns the script on interaction; long-running work and mutable globals become hard to reason about.

**Instead:** Streamlit submits a request to `workbench.services`, and task state is persisted to `tasks/*.jsonl`.

### Anti-Pattern 3: Silent Provider Fallback

**What:** AKShare misses fields, yfinance fills some values, and the final markdown looks equivalent to a Tushare data pack.

**Why bad:** Downstream valuation and Agent analysis can over-trust incomplete data.

**Instead:** Add source lines per section and a `source_manifest.json` with missing fields, fallback reason, and confidence.

### Anti-Pattern 4: Replacing Existing CLI Commands

**What:** Renaming/removing `scripts/tushare_collector.py` or changing default output paths.

**Why bad:** `.claude/commands` and likely tests/imports depend on the current entry point and file names.

**Instead:** Add `scripts/collect_data.py`; migrate callers only after compatibility tests pass.

## Brownfield Compatibility Risks

| Risk | Why It Matters | Mitigation |
|------|----------------|------------|
| `TushareClient` public imports | `tushare_collector.py` explicitly re-exports mixins/constants for tests and external code. | Preserve facade exports; do not move class without import shims. |
| Markdown section parsing | `refresh_market_sections` parses `## N.` headings and refreshes fixed sections. | Keep section numbers stable; add tests around AKShare/Tushare generated headings. |
| Tushare-shaped field names | Derived metrics and screener expect names like `n_income_attr_p`, `total_assets`, `roe_waa`. | Canonical normalization should use existing names where practical. |
| Encoding/mojibake sensitivity | Several files show garbled Chinese in current terminal output, while recent work emphasizes UTF-8. | Use explicit `encoding="utf-8"` everywhere; avoid locale-dependent subprocess output parsing. |
| Tushare token behavior | Current `get_token()` raises when token missing. AKShare default must not require this. | Provider registry should only call `get_token()` when Tushare is selected. |
| Streamlit reruns | Streamlit reruns scripts on interaction, which can duplicate long jobs if logic is in UI body. | Use forms, session state, task IDs, and service idempotency. |
| Uploaded files are in-memory objects | Streamlit upload objects must be persisted before downstream scripts can consume paths. | Save uploads to `inputs/` immediately and pass filesystem paths to services. |
| AKShare endpoint volatility | AKShare upstream notes interfaces may be removed due to uncontrollable factors. | Wrap each endpoint, record source, add smoke tests, and degrade missing sections explicitly. |

## Scalability Considerations

| Concern | Local v1 | Larger Local Usage | Hosted/SaaS Future |
|---------|----------|--------------------|--------------------|
| Task execution | Synchronous service call with task log is acceptable. | Use background thread/process and task polling. | Queue workers and database-backed task state. |
| State | Filesystem under `output/`. | Add indexes for report browsing. | Object storage plus database metadata. |
| Caching | Existing Parquet cache and provider-specific cache dirs. | Centralize cache policy per provider. | Shared cache with tenant isolation. |
| Secrets | `.env` and process environment. | Same, plus UI validation. | Secret manager; never user-shared globals. |
| Data quality | Source manifest and markdown warnings. | Provider comparison reports. | Audit trail and reproducibility controls. |

## Recommended Phase Structure

1. **Workbench foundation**
   - Add `scripts/workbench/paths.py`, `tasks.py`, and `services.py`.
   - Wrap existing Tushare collection, PDF preprocessing, and HTML conversion.
   - Outcome: common orchestration without provider behavior changes.

2. **Provider abstraction with Tushare compatibility**
   - Add provider protocol, registry, and Tushare adapter.
   - Add `scripts/collect_data.py --provider tushare`.
   - Outcome: proves abstraction can preserve existing `data_pack_market.md`.

3. **AKShare default provider**
   - Add AKShare adapter and normalization for A-share table-stakes sections.
   - Write `source_manifest.json` and mark unavailable fields.
   - Outcome: no-token default collection path.

4. **Streamlit local workbench**
   - Add UI for stock input, provider selection, upload inputs, task execution, logs, and report browsing.
   - Outcome: analyst can operate common workflows locally.

5. **Evidence handling**
   - Add PDF/text/markdown/image upload persistence and `image_evidence.md`.
   - Wire PDF preprocessing as an optional task.
   - Outcome: durable evidence artifacts for Agent workflows.

6. **Command documentation compatibility update**
   - Update `.claude/commands` to mention provider-aware CLI while retaining Tushare examples.
   - Outcome: old and new workflows are documented.

7. **Optional screener/provider convergence**
   - Only after data-pack provider work is stable, evaluate whether screener needs provider abstraction.
   - Outcome: avoids mixing high-risk batch screening with initial workbench UX.

## Testing and Verification Strategy

| Layer | Tests |
|-------|-------|
| Paths/tasks | Unit tests for Windows paths, UTF-8 log writes, repeated task creation. |
| Provider registry | Selecting `auto`, `akshare`, `tushare`; Tushare token not required for AKShare selection. |
| Tushare adapter | Golden-smoke test that existing CLI and provider-aware CLI both write `data_pack_market.md`. |
| AKShare adapter | Contract tests with mocked AKShare frames for missing fields, units, and source manifest entries. |
| Assembler | Section order and headings remain compatible with refresh parser and Claude command expectations. |
| Streamlit services | Service tests without browser; UI smoke test later. |
| Evidence | Uploaded images generate stable markdown/json; PDF validation failures are logged, not swallowed. |

## Sources

- `.planning/PROJECT.md` - project goals, validated workflows, active requirements, constraints.
- `scripts/tushare_collector.py` - current collector facade, CLI contract, retry/cache behavior, public re-exports.
- `scripts/tushare_modules/assembly.py` - data-pack assembly, section refresh, warnings.
- `scripts/tushare_modules/financials.py` - Tushare-shaped financial section methods and yfinance fallback usage.
- `scripts/screener_core.py` - separate Tushare-specific screener pipeline and cache design.
- `scripts/config.py` - current `.env`, token, stock code, and PDF validation behavior.
- `.claude/commands/business-analysis.md` - current business-analysis artifact and workflow contract.
- `.claude/commands/turtle-analysis.md` - current Turtle-analysis prerequisite and refresh contract.
- Streamlit official docs: file uploader supports multiple files and per-widget upload limits: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- Streamlit official docs: session state, caching, and state primitives: https://docs.streamlit.io/develop/api-reference/caching-and-state
- Streamlit official docs: fragments and rerun behavior: https://docs.streamlit.io/develop/concepts/architecture/fragments
- Streamlit official docs: forms defer reruns until submit: https://docs.streamlit.io/develop/concepts/architecture/forms
- AKShare official GitHub README: Python 3.9+ requirement, simple data fetching, docs/install, and warning that some data interfaces may be removed: https://github.com/akfamily/akshare

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Brownfield component boundaries | HIGH | Based on required source files and existing command contracts. |
| Data flow recommendation | HIGH | Artifact-first flow follows existing `.claude/commands` and script outputs. |
| Streamlit integration approach | HIGH | Verified against current official Streamlit docs. |
| Provider abstraction | MEDIUM-HIGH | Strong architecture fit, but AKShare field parity requires implementation validation. |
| AKShare completeness | MEDIUM | Official AKShare docs/GitHub confirm capability and volatility, but endpoint-by-endpoint mapping is phase-specific work. |
| Screener convergence | MEDIUM | Existing screener is deeply Tushare-specific; defer provider convergence until core workbench is stable. |
