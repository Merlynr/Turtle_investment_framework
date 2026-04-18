# Feature Landscape

**Domain:** Local web investment analysis workbench on an existing Python fundamental-analysis framework
**Project:** Turtle Investment Framework Web Workbench
**Researched:** 2026-04-18
**Overall confidence:** HIGH for v1 scope, MEDIUM for later OCR/multimodal sequencing

## Executive Recommendation

v1 should be a local operator console, not a new analysis engine. The table-stakes feature set is: select a stock, choose data provider, collect/normalize market data, upload or reuse an annual-report PDF, paste supplemental text or Markdown, upload image evidence with notes, generate durable input artifacts, run the existing analysis/report scripts, and browse Markdown/HTML outputs. This is the minimum product that makes the project easier to use without breaking the existing CLI and Claude workflows.

The differentiators should be evidence discipline and workflow compatibility: source-labeled AKShare/Tushare data, durable `image_evidence.md`, visible degraded-mode warnings, and one-click report browsing that maps back to the existing `output/{code}_{company}/` structure. These are more valuable than adding generic portfolio dashboards or SaaS features because the core user pain is friction and auditability in a local research workflow.

Defer Ctrl+V image paste, OCR, multimodal extraction, multi-user deployment, and full AKShare/Tushare parity. Streamlit supports file uploads, multi-line text input, and custom components, but clipboard paste requires custom browser-side work rather than a simple built-in widget. OCR/multimodal recognition should only be added after raw image evidence is persisted and referenced by reports.

## Table Stakes

Features users expect. Missing = v1 feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Local Streamlit app launch | The milestone explicitly calls for a local Web UI; users should not need to remember individual scripts for daily use. | Low | Provide a PowerShell-first command, likely `.venv\Scripts\streamlit.exe run app.py` or a wrapper. Keep CLI untouched. |
| Stock input and normalization | Existing workflows validate and normalize A-share/HK/US codes; the web entry point must not make stock-code behavior worse. | Low | Reuse `scripts/config.py` validation and output folder naming. |
| Data provider selection | v1 goal is AKShare default with optional Tushare. Users need a visible selector and source status. | Medium | Selector options: `AKShare (default)`, `Tushare Pro`, and possibly `auto`. Do not hide provider fallbacks. |
| AKShare default A-share collection path | Removes paid-token onboarding friction, which is the central v1 value proposition. | High | Normalize into the existing `data_pack_market.md` shape. Missing Tushare-only fields should be explicit `N/A` with source notes. |
| Optional Tushare path | Existing code, tests, reports, and Claude workflows are Tushare-shaped. Removing it would be a regression. | Low/Medium | Wrap existing `scripts/tushare_collector.py`; token remains optional and read from `.env` or environment. |
| Provider provenance in generated data | AKShare and Tushare fields may differ in meaning, unit, timing, and availability. | Medium | Every generated data pack should record provider, collection time, stock code normalization, and unavailable fields. |
| PDF upload for annual reports | The current business-analysis flow is PDF-first; a web workbench without PDF input misses the main workflow. | Medium | Streamlit `st.file_uploader` supports file type filtering, uploaded file objects, and 200 MB default upload limit. Persist PDF under `output/{code}_{company}/`. |
| Reuse existing local PDF | The Claude workflow already checks for matching annual-report PDFs before downloading. The UI should preserve this low-friction behavior. | Medium | Show detected PDFs by fiscal year and allow upload override. |
| Run existing PDF preprocessing | Existing `scripts/pdf_preprocessor.py` extracts 7 target sections and writes `pdf_sections.json`; the UI should invoke it rather than reimplement PDF parsing. | Medium | Surface section found count and degraded-mode warnings for scanned/encrypted/garbled PDFs. |
| Text/Markdown paste input | Users asked for paste support and Streamlit has a native multi-line text area. | Low | Save to a durable supplemental input file, for example `supplemental_notes.md`, with timestamp and source label. |
| Image upload evidence | Users asked for image upload before paste/OCR; Streamlit file upload supports image MIME/extensions and multiple files. | Medium | Accept `.png`, `.jpg`, `.jpeg`, maybe `.webp`; store in per-stock evidence folder. |
| Per-image labels and notes | An image without context is weak evidence. Labels make later OCR/multimodal work tractable. | Medium | Capture title, source, date/context, analyst note, and optional report dimension tags. |
| Durable `image_evidence.md` generation | Explicit active requirement and key bridge to existing Markdown/Claude workflows. | Medium | Include relative file paths, thumbnails/links when possible, labels, notes, and "not OCR extracted yet" status. |
| Report browser for Markdown and HTML | Existing scripts emit Markdown and optional HTML. The workbench should make outputs discoverable. | Medium | List reports in `output/`, preview Markdown, and link/open generated HTML. Use existing `scripts/report_to_html.py` for conversion. |
| Run analysis steps without replacing Claude commands | Core constraint: Streamlit is additive, not a rewrite of `/business-analysis` and `/turtle-analysis`. | Medium/High | UI can prepare inputs and call deterministic scripts. LLM/Claude steps should remain clearly handed off unless there is a supported CLI bridge. |
| Degraded-mode status and warnings | Existing workflows continue with partial data. The UI must make partial inputs visible to prevent false confidence. | Medium | Show missing PDF, missing provider fields, stale data, failed extraction, or WebSearch fallback as explicit warnings. |
| Windows PowerShell-first command examples | Project context says Windows is primary and UTF-8 handling matters. | Low | All instructions and subprocess calls should use `pathlib.Path`, UTF-8 read/write, and `.venv\Scripts\python.exe`. |

## Differentiators

Features that set the product apart. Not strictly required for a working v1, but valuable and aligned with the domain.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Evidence-first workbench layout | Turns the UI into an audit trail instead of a form wrapper. | Medium | Organize by stock folder: market data, annual report, text notes, image evidence, generated reports. |
| Source confidence badges | Prevents AKShare/Tushare/WebSearch/PDF conflicts from being hidden. | Medium | Badges: `PDF primary`, `AKShare`, `Tushare`, `manual note`, `image evidence`, `unavailable`. |
| Provider coverage matrix per stock | Makes AKShare gaps explicit and prevents chasing full parity too early. | Medium | Show which `data_pack_market.md` sections are complete, partial, unavailable, or filled by Tushare. |
| One-click "prepare Claude workflow bundle" | Preserves CLI/Claude compatibility while making web inputs useful. | Medium | Produce or validate the files expected by `.claude/commands/business-analysis.md`: `data_pack_market.md`, annual PDF, `data_pack_report.md`, supplemental notes, `image_evidence.md`. |
| Report lineage panel | Helps analysts know which inputs produced which report. | Medium | Store a lightweight run manifest with provider, files, timestamps, commands, and output paths. |
| Manual evidence tagging by analysis dimension | Gives image/text evidence a direct relationship to D1-D6 qualitative analysis. | Medium | Tags: business model, moat, external environment, management/governance, MD&A, holding structure, valuation. |
| Stale-data detection | Investment workflows become misleading when price/market data are old. | Medium | Use existing refresh concepts from `turtle-analysis` and screener cache TTLs; warn when market data is older than configured threshold. |
| Side-by-side Markdown/HTML preview | Existing HTML dashboard is a strength; make it visible in the UI. | Low/Medium | Keep generation through `scripts/report_to_html.py`; avoid building a second renderer. |
| Run manifest export | Makes results reproducible and easier to debug. | Low/Medium | `run_manifest.json` can record commands, Python version, provider, source files, warnings, and output files. |
| Batch report gallery | Useful after several local analyses without becoming a portfolio product. | Medium | Browse existing `output/` folders and filter by stock code/date. Do not add portfolio accounting. |

## Anti-Features

Features to explicitly NOT build for v1.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Public multi-user SaaS | Out of scope and requires auth, tenant isolation, secrets management, upload scanning, rate limiting, and deployment hardening. | Keep v1 local-only. Revisit after provider abstraction and local workflow are stable. |
| Account system, login, billing, tenant roles | No value for a local analyst workbench and high implementation/security cost. | Use local filesystem state and environment secrets. |
| Replacing Claude slash-command workflows | Existing `.claude/commands` are important operating modes. Replacing them would create a large regression surface. | Prepare compatible artifacts and document handoff commands. |
| Full AKShare/Tushare parity in v1 | AKShare data shape and availability differ; forcing parity will delay the core workbench. | Build a provider adapter with honest unavailable-field markers and a coverage matrix. |
| Ctrl+V image paste in first UI phase | Streamlit's native path is upload widgets; clipboard paste needs custom browser component work. | Start with image upload and metadata. Add paste later via Streamlit custom component if still needed. |
| OCR in first Web UI phase | OCR adds accuracy, language, layout, and trust problems. Premature OCR can pollute reports with unverified extraction. | Persist images and notes first; later add OCR as a separate extraction step with confidence and human review. |
| Multimodal image reasoning in first Web UI phase | Requires model/provider decisions, prompt contracts, cost handling, and evidence-grounding rules. | Treat as a later differentiator after `image_evidence.md` and report lineage are stable. |
| Automatic investment advice or buy/sell automation | The framework produces analysis, but automated advice increases risk and changes product obligations. | Keep outputs as research reports with explicit evidence, assumptions, and degraded-mode notes. |
| Portfolio tracking, broker integration, trading | Not part of the stated local analysis workbench and would dilute v1. | Defer indefinitely unless a later milestone specifically targets portfolio workflows. |
| Real-time quotes and intraday charting | The current framework is fundamental-analysis oriented; real-time data adds provider and UI complexity. | Use latest available market data and stale-data warnings. |
| Collaborative annotations | Local v1 has one operator and no account model. | Store durable local Markdown notes. |
| Custom React/FastAPI frontend | Streamlit is the selected v1 layer for speed and lower integration cost. | Stay with Streamlit until productization requires a richer frontend. |

## Feature Dependencies

```text
Provider abstraction -> AKShare default provider
Provider abstraction -> Optional Tushare provider preserved
Provider abstraction -> Provider coverage matrix

Stock input/normalization -> Output folder selection
Output folder selection -> PDF upload/reuse
Output folder selection -> Text/Markdown supplemental notes
Output folder selection -> Image upload evidence
Output folder selection -> Report browser

PDF upload/reuse -> PDF preprocessing -> data_pack_report.md handoff/degraded-mode warnings
AKShare/Tushare collection -> data_pack_market.md -> business-analysis handoff
Text/Markdown paste -> supplemental_notes.md -> Claude workflow bundle
Image upload + labels/notes -> image_evidence.md -> later OCR/multimodal extraction

Existing report Markdown -> report_to_html.py -> HTML preview/browser
Run command wrappers -> Run manifest -> Report lineage panel

Image evidence persistence -> Ctrl+V image paste
Image evidence persistence -> OCR extraction
OCR extraction + confidence schema -> Multimodal image evidence synthesis
Local single-user workbench stability -> SaaS/auth/collaboration
```

## MVP Recommendation

Prioritize:

1. **Local Streamlit shell with stock input, provider selector, and output-folder awareness**. This creates the workbench frame without changing analysis semantics.
2. **Provider abstraction with AKShare default and Tushare optional**. This is the main onboarding improvement and must land before higher-level UI polish.
3. **Durable input capture: PDF upload/reuse, text/Markdown paste, image upload with notes, and `image_evidence.md`**. These are the user-requested input modes and bridge directly into existing workflows.
4. **Report browser and workflow handoff**. Let users see existing Markdown/HTML outputs and know exactly what to run next in Claude/CLI.
5. **Warnings and provenance**. Every partial or provider-dependent result should be visible rather than silently accepted.

Defer:

- **Ctrl+V image paste:** implement after upload evidence is stable, likely through Streamlit custom components.
- **OCR/multimodal image extraction:** implement after evidence files, confidence schema, and human-review UX are defined.
- **Hosted deployment/auth/collaboration:** revisit only after local v1 proves useful.
- **Full data-provider parity:** replace with a coverage matrix and explicit unavailable markers.

## Suggested Phase Shape for Requirements

1. **Workbench foundation**
   - Streamlit app entry point
   - Stock code input/normalization
   - Output folder discovery/creation
   - Basic status panel

2. **Data provider path**
   - Provider interface
   - AKShare A-share adapter
   - Tushare adapter wrapper
   - Source provenance and unavailable-field handling

3. **Input evidence capture**
   - PDF upload/reuse
   - PDF preprocessing invocation/status
   - Text/Markdown paste to durable file
   - Image upload, metadata form, and `image_evidence.md`

4. **Workflow and report integration**
   - Generate/validate files expected by Claude commands
   - Report gallery for Markdown/HTML
   - HTML conversion through existing script
   - Run manifest and degraded-mode warnings

5. **Later evidence intelligence**
   - Ctrl+V image paste component
   - OCR extraction with confidence and review
   - Multimodal image evidence synthesis

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| v1 table stakes | HIGH | Directly supported by `.planning/PROJECT.md`, README, Claude workflows, and existing scripts. |
| Streamlit upload/text feasibility | HIGH | Official Streamlit docs support file upload, multiple file upload, MIME/type filtering, size limits, and text areas. |
| Ctrl+V paste deferral | HIGH | Official Streamlit path for non-built-in browser behavior is custom components; no native clipboard-image widget was found in official docs. |
| OCR/multimodal deferral | MEDIUM | Project context explicitly defers it; exact later implementation depends on OCR/model choice and evidence-review requirements. |
| AKShare feature coverage | MEDIUM | This file focuses on features, not provider field parity. Requirements should reserve a dedicated provider mapping phase. |

## Sources

- Local: `.planning/PROJECT.md` - project scope, active requirements, out-of-scope items, and decisions.
- Local: `README.md` - current PDF-first analysis, report outputs, screener, Tushare data pack, and test coverage.
- Local: `.claude/commands/business-analysis.md` - existing business-analysis workflow, PDF-first assumptions, degraded modes, and output expectations.
- Local: `.claude/commands/turtle-analysis.md` - dependency on business-analysis outputs and market refresh flow.
- Local: `scripts/pdf_preprocessor.py` - current PDF section extraction capability and `pdf_sections.json` output.
- Local: `scripts/report_to_html.py` - current Markdown-to-HTML report display capability.
- Official Streamlit docs: `st.file_uploader` supports typed uploads, multiple files/directory mode, uploaded file objects, and configurable upload size. https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- Official Streamlit docs: `st.text_area` supports multi-line text input and session-state integration. https://docs.streamlit.io/develop/api-reference/widgets/st.text_area
- Official Streamlit docs: custom components are the extension path for UI behavior beyond built-in widgets. https://docs.streamlit.io/develop/api-reference/custom-components
- Official Streamlit docs: static file serving can expose small static media such as images and PDFs, but generated/uploaded files in cloud sessions are not guaranteed to persist; local durable storage should remain project-managed. https://docs.streamlit.io/develop/concepts/configuration/serving-static-files
