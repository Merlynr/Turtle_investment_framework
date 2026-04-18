<!-- GSD:project-start source:PROJECT.md -->
## Project

**Turtle Investment Framework Web Workbench**

Turtle Investment Framework Web Workbench is a brownfield upgrade of the existing Turtle_investment_framework project into a local Web investment analysis workbench. It keeps the existing Python scripts, Claude command workflow, Markdown/HTML report generation, and valuation/report structure, while adding a lower-friction data source path and a Streamlit interface for everyday use.

The first users are local analysts and individual investors who want to run A-share fundamental analysis without requiring a paid Tushare setup on day one. The workbench should let them collect market/financial data, provide annual report inputs, add image or text evidence, and browse generated reports from one local UI.

**Core Value:** The project must make local stock fundamental analysis runnable through a friendly Web workbench with a free default data source, while preserving the existing CLI and Claude command analysis workflow.

### Constraints

- **Compatibility**: Existing CLI scripts and Claude command workflows must continue to work unless a phase explicitly migrates them.
- **Data model**: New providers should normalize into the existing `data_pack_market.md` report shape where practical.
- **Source quality**: AKShare data may have different fields, units, labels, and stability from Tushare; provider adapters must record source and mark unavailable data honestly.
- **Windows**: Paths should use `pathlib.Path`, scripts should run in PowerShell, and text files should be read/written with UTF-8.
- **Security**: `.env.sample` must never contain real tokens; user secrets remain in `.env` or process environment.
- **Scope**: v1 is a local workbench, not a hosted SaaS.
- **UI**: Streamlit is the preferred first Web layer; FastAPI/React/Vue are deferred until productization.
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Executive Recommendation
## Recommended Requirements Updates
# Core data
# Local web UI
# Existing reporting / parsing
# Existing analysis support
# Dev
## Core Stack
| Technology | Version | Purpose | Recommendation | Confidence |
|------------|---------|---------|----------------|------------|
| Python | 3.11 or 3.12 | Runtime | Prefer 3.12 on Windows because AKShare docs say Python 3.12+ is best supported; keep 3.11 compatible if current users are there. Do not require 3.13/3.14 yet. | HIGH |
| pandas | `>=2.3.3,<4.0` | DataFrame manipulation | Upgrade from `>=1.5.0`; use typed wrappers around DataFrames at provider boundaries, not raw DataFrames everywhere. | HIGH |
| pyarrow | `>=23.0.1,<24.0` | Parquet cache | Keep Parquet cache path; upgrade from `>=10.0.0` to match modern pandas/Windows wheels. | HIGH |
| pydantic | `>=2.13.2,<3.0` | Provider contracts and upload manifests | Add for typed normalized records, source metadata, and validation errors. Prefer Pydantic models over dataclass-only contracts because provider data is messy external input. | HIGH |
| python-dotenv | `>=1.2.2,<2.0` | `.env` loading | Replace the hand-rolled parser in `scripts/config.py` gradually; preserve current env-var precedence. | HIGH |
| requests | `>=2.32.0,<3.0` | HTTP support | Keep. Used directly and indirectly by data libraries. | HIGH |
## Data Provider Stack
| Library | Version | Role | Why It Fits | Caveats | Confidence |
|---------|---------|------|-------------|---------|------------|
| AKShare | `>=1.18.55,<2.0` | Default free A-share provider | Current official docs are updated 2026-04-15 and PyPI latest is 1.18.55. It requires no token and covers A-share market, financial, and derived data useful for local onboarding. | Public website scraping interfaces can break. Field names are Chinese and differ from Tushare. Treat as default, not authoritative parity. | MEDIUM |
| Tushare | `>=1.4.29,<2.0` | Optional enhanced provider | Existing repo already has a working `TushareClient`, tests, VIP endpoint support, and Tushare-shaped report assumptions. Keep it rather than rewrite. | Requires token, quotas, and optional broker URL. Do not make it mandatory for Streamlit v1. | HIGH |
| yfinance | `>=0.2.0,<0.3` | HK/US fallback | Existing collector imports it optionally. Keep only for current fallback behavior; do not expand scope while adding AKShare. | Not an A-share fundamental source. | MEDIUM |
### Provider Abstraction
| Model | Purpose |
|-------|---------|
| `StockCode` | Store user input, Tushare code (`600887.SH`), AKShare symbol (`600887`), exchange, market. |
| `SourceField` | Store value, unit, source provider, source endpoint/function, as-of date, confidence. |
| `FinancialStatementSet` | Income, balance sheet, cash flow, indicators, year span. |
| `MarketSnapshot` | Current price, market cap, PE/PB, industry, exchange. |
| `DataPack` | Structured container that can render to the existing `data_pack_market.md`. |
| `ProviderWarning` | Missing fields, unit conversions, endpoint failures, stale cache. |
## AKShare Integration Targets
| Existing report area | AKShare implementation approach | Parity expectation |
|----------------------|----------------------------------|-------------------|
| Basic info / current quote | Use AKShare A-share spot/basic endpoints, normalize Chinese column names to current internal labels. | Good enough for v1, validate field names in implementation. |
| Historical daily/weekly prices | Use `stock_zh_a_hist` as first target; resample weekly with pandas if AKShare weekly coverage differs. | Good for price history. |
| Income / balance / cash flow | Use AKShare financial report endpoints and map to internal statement fields. | Partial; expect missing parent-company and some Tushare-specific fields. |
| ROE / margins / financial indicators | Prefer AKShare indicator endpoints where available; compute derived metrics in existing code where possible. | Medium; unit and field definitions need tests. |
| Dividends, pledge, repurchase | Add only if stable endpoint coverage is verified during implementation. Otherwise emit unavailable warnings. | Partial in first AKShare phase. |
| Risk-free rate | Keep current Tushare `yc_cb` path optional; for AKShare v1 either reuse existing cached/default logic or mark unavailable. | Low until separately researched. |
## Streamlit Web UI Stack
| Library | Version | Purpose | Why | Confidence |
|---------|---------|---------|-----|------------|
| Streamlit | `>=1.56.0,<2.0` | Local web app | Current docs show native file upload, text area, camera input, multipage/navigation, caching/state, and custom components. It is the fastest local workbench layer for this repo. | HIGH |
| Pillow | `>=12.2.0,<13.0` | Image validation/metadata | Use for image open/verify, dimensions, format normalization, thumbnails, and later OCR preprocessing. | HIGH |
| markdown | `>=3.10.2,<4.0` | Markdown to HTML | `scripts/report_to_html.py` imports `markdown` but `requirements.txt` does not currently list it. Add explicitly. | HIGH |
| Need | Streamlit API | Recommendation |
|------|---------------|----------------|
| Provider selection | `st.selectbox` / `st.radio` | Default `akshare`; show `tushare` disabled or warning when `TUSHARE_TOKEN` missing. |
| Stock input | `st.text_input` | Normalize immediately and show both AKShare/Tushare forms. |
| PDF upload | `st.file_uploader(type=["pdf"])` | Save under `output/{code}/inputs/` with UTF-8 metadata JSON. |
| Text/Markdown paste | `st.text_area` | Write `supplemental_input.md`; no separate package needed. |
| Image upload | `st.file_uploader(type=["png","jpg","jpeg","webp"], accept_multiple_files=True)` | Save images and generate `image_evidence.md` from notes. |
| Camera image | `st.camera_input` | Optional later input; it returns file-like uploaded bytes like `st.file_uploader`. |
| Report browsing | `st.markdown`, `st.html` or existing HTML path links | Prefer listing generated `.md` and `.html`; do not embed arbitrary untrusted HTML without sanitization if user-uploaded content is included. |
| Long tasks | `st.status`, `st.progress`, `st.cache_data` | Use for local feedback and cache stock lists. |
## PDF, Image, Text, OCR, Clipboard
| Capability | Package / API | Add Now? | Rationale | Confidence |
|------------|---------------|----------|-----------|------------|
| PDF text extraction | `pdfplumber>=0.11.9,<0.12` | Already present, upgrade | Existing `pdf_preprocessor.py` depends on it; keep because it handles text/table-oriented extraction and avoids a new license surface. | HIGH |
| PDF rendering / page images | PyMuPDF | No | Useful, fast, current docs cover 1.27.2.2, but it has AGPL/commercial licensing implications. Do not add unless a phase explicitly needs page rendering. | HIGH |
| Image validation | `Pillow>=12.2.0,<13.0` | Yes | Lightweight, standard, works with Streamlit uploaded file buffers. | HIGH |
| OCR wrapper | `pytesseract>=0.3.13,<0.4` | Later | Good first OCR wrapper, but it requires installing the Tesseract binary and Chinese language data on Windows. Do not include in v1 requirements. | MEDIUM |
| Heavy OCR | PaddleOCR / EasyOCR | No | Too heavy for a local workbench v1; adds model downloads, GPU/CPU complexity, and Windows install risk. Revisit only after image evidence workflow is stable. | MEDIUM |
| Clipboard text | `pyperclip>=1.11.0,<2.0` | Later/CLI only | Useful for CLI clipboard text, not sufficient for browser image paste inside Streamlit. | MEDIUM |
| Clipboard image paste in browser | Streamlit custom component | Later | Streamlit custom components support bidirectional frontend/Python communication, but require Node/npm and frontend code. Start with upload; add paste after evidence model is stable. | HIGH |
## Files and Placement
| Area | Add / Modify | Recommendation |
|------|--------------|----------------|
| `requirements.txt` | Modify | Add bounded package lines above. Keep one requirements file for now. |
| `scripts/config.py` | Modify | Add `get_default_provider()` reading `DATA_PROVIDER`, keep `get_token()` for Tushare only, migrate `.env` parsing to `python-dotenv` while preserving behavior. |
| `scripts/tushare_collector.py` | Preserve | Keep public names and CLI behavior. Internally allow `TushareProvider` to wrap it. |
| `scripts/akshare_collector.py` | Add only as facade | Optional compatibility CLI: `--code`, `--output`, `--dry-run`, same output path. Prefer provider module for logic. |
| `scripts/data_providers/` | Add | Main abstraction and adapters. |
| `web/app.py` | Add | Streamlit entry point: `python -m streamlit run web/app.py`. |
| `web/services/` | Add | Pure Python services that the UI calls. |
| `output/{code}/inputs/` | Use | Uploaded PDFs, images, text snippets, metadata. Keep gitignored. |
## Alternatives Rejected
| Category | Recommended | Rejected | Why Not Now |
|----------|-------------|----------|-------------|
| Web framework | Streamlit | FastAPI + React/Vue | More flexible but much slower to deliver; unnecessary for local v1 and file/report workflows. |
| Data model | Pydantic + Markdown files | SQLAlchemy + SQLite | Database helps later for history/search, but current workflows are file-based and Claude-command-compatible. |
| Provider API | Python adapter layer | AKTools HTTP deployment | AKTools is useful for non-Python clients, but this repo is Python-first and local; HTTP adds failure modes. |
| PDF engine | pdfplumber | PyMuPDF as default | PyMuPDF is faster and powerful, but AGPL/commercial licensing is a real decision. Keep it out until needed. |
| OCR | Defer | PaddleOCR/EasyOCR now | Too much dependency weight before image evidence capture proves useful. |
| Clipboard image | Upload first | Custom paste component now | Requires frontend component build chain; not needed for the first usable UI. |
| Dependency management | `requirements.txt` | Poetry/uv migration | The repo's init scripts already use requirements. Changing package management is orthogonal. |
## Compatibility Risks
| Risk | Impact | Mitigation |
|------|--------|------------|
| AKShare endpoint drift | Data collection failures or renamed columns | Pin lower bound, add adapter-level smoke tests with small fixtures, catch exceptions per section, show source warnings. |
| AKShare/Tushare unit mismatch | Wrong valuation metrics | Store units in `SourceField`; require explicit conversions in adapter tests. |
| Pandas behavior changes | Existing tests may fail after dependency upgrade | Upgrade to pandas 2.3 first, run current tests, defer pandas 3. |
| Streamlit rerun model | Duplicate long-running collection or overwritten uploads | Use stable widget keys, explicit submit buttons/forms, and write outputs only after validation. |
| Uploaded file trust | Bad files, wrong extensions, huge PDFs | Validate magic bytes for PDFs, use Pillow verify for images, enforce size limits, keep local-only scope. |
| Windows encoding/path issues | Garbled Chinese text or failed saves | Use `pathlib.Path`, explicit `encoding="utf-8"`, sanitized filenames, and avoid shell-only flows in UI. |
| Tushare token handling | Optional provider accidentally blocks AKShare users | Do not call `get_token()` unless provider is Tushare; UI should degrade gracefully. |
## Implementation Order for Roadmap
## Sources
| Source | What It Supports | Confidence |
|--------|------------------|------------|
| AKShare official docs, updated 2026-04-15: https://akshare.akfamily.xyz/introduction.html | AKShare scope, public-data warning, Python 3.12+ best support, ongoing endpoint maintenance risk. | HIGH |
| AKShare GitHub README: https://github.com/akfamily/akshare | Python 3.9+ requirement, install command, A-share historical example, MIT license. | HIGH |
| AKShare PyPI: https://pypi.org/project/akshare/ | Latest version 1.18.55 as of 2026-04-12. | HIGH |
| Streamlit `st.file_uploader` docs: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader | Upload API, MIME/type filtering, multiple files/directory, UploadedFile as BytesIO, security caveat. | HIGH |
| Streamlit `st.text_area` docs: https://docs.streamlit.io/develop/api-reference/widgets/st.text_area | Text/Markdown paste input without extra dependency. | HIGH |
| Streamlit `st.camera_input` docs: https://docs.streamlit.io/develop/api-reference/widgets/st.camera_input | Later camera image input and Pillow-compatible buffer behavior. | HIGH |
| Streamlit custom components docs: https://docs.streamlit.io/develop/concepts/custom-components/components-v1/intro | Later clipboard paste component requires frontend/Python bidirectional component and Node/npm. | HIGH |
| Streamlit 2025 release notes: https://docs.streamlit.io/develop/quick-reference/release-notes/2025 | Streamlit 1.56 docs, Python 3.14 support, current widget/component evolution. | HIGH |
| Tushare PyPI: https://pypi.org/project/tushare/ | Latest version 1.4.29 uploaded 2026-03-25. | HIGH |
| pandas docs/PyPI: https://pandas.pydata.org/docs/dev/whatsnew/v3.0.0.html and https://pypi.org/project/pandas/ | Pandas 3 exists, but brownfield risk suggests pandas 2.3 first. | MEDIUM |
| pdfplumber PyPI: https://pypi.org/project/pdfplumber/ | Latest version 0.11.9 uploaded 2026-01-05. | HIGH |
| PyMuPDF docs: https://pymupdf.readthedocs.io/en/latest/ | Current 1.27.2.2 docs and AGPL/commercial license warning; reason to defer. | HIGH |
| Pydantic docs: https://docs.pydantic.dev/latest/ | Pydantic v2 validation model fit for external provider data. | HIGH |
| `pip index versions` on 2026-04-18 | Verified current package versions for streamlit, akshare, pandas, pydantic, pillow, pyarrow, markdown, python-dotenv, pytesseract, pyperclip, ruff. | MEDIUM |
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

| Skill | Description | Path |
|-------|-------------|------|
| turtle-analysis |  | `.claude/skills/turtle-analysis/SKILL.md` |
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
