# Requirements: Turtle Investment Framework Web Workbench

**Defined:** 2026-04-18
**Core Value:** Make local stock fundamental analysis runnable through a friendly Web workbench with a free default data source, while preserving the existing CLI and Claude command analysis workflow.

## v1 Requirements

### Data Providers

- [ ] **DATA-01**: User can run A-share market/financial data collection without setting `TUSHARE_TOKEN`, using AKShare as the default provider.
- [ ] **DATA-02**: User can opt into Tushare Pro by setting `DATA_PROVIDER=tushare` and `TUSHARE_TOKEN`.
- [ ] **DATA-03**: User can select `akshare`, `tushare`, or `auto` through a provider configuration value or CLI flag.
- [ ] **DATA-04**: Provider output records data source, endpoint or adapter name, unit assumptions, generated timestamp, and warnings.
- [ ] **DATA-05**: Provider output can produce a compatible `output/{code}_{company}/data_pack_market.md` artifact for downstream workflows.
- [ ] **DATA-06**: Missing AKShare fields are marked unavailable with warnings instead of being fabricated.
- [ ] **DATA-07**: Existing `scripts/tushare_collector.py` behavior and imports continue to work for current tests and Claude commands.

### Workbench UI

- [ ] **WEB-01**: User can start a local Streamlit workbench from the project virtual environment.
- [ ] **WEB-02**: User can enter a stock code and choose a data provider from the Web UI.
- [ ] **WEB-03**: User can trigger provider-aware data collection from the Web UI and see captured stdout/stderr or task status.
- [ ] **WEB-04**: User can browse existing output folders and select generated reports.
- [ ] **WEB-05**: User can preview Markdown reports in the Web UI.
- [ ] **WEB-06**: User can preview generated HTML report files in the Web UI when present.
- [ ] **WEB-07**: Web UI state does not replace durable files under `output/{code}_{company}/`.

### Input Evidence

- [ ] **INPT-01**: User can upload an annual report PDF through the Web UI.
- [ ] **INPT-02**: User can paste supplemental text or Markdown through the Web UI.
- [ ] **INPT-03**: User can upload one or more image evidence files through the Web UI.
- [ ] **INPT-04**: User can assign a label and note to each uploaded image.
- [ ] **INPT-05**: The system saves uploaded inputs under `output/{code}_{company}/inputs/`.
- [ ] **INPT-06**: The system generates `output/{code}_{company}/image_evidence.md` containing image filename, label, note, source type, timestamp, and OCR placeholder.

### Compatibility

- [ ] **COMP-01**: Existing CLI commands for Tushare collection, PDF preprocessing, screening, valuation, and report-to-HTML remain available.
- [ ] **COMP-02**: Existing `.claude/commands/business-analysis.md` and `.claude/commands/turtle-analysis.md` remain usable after the Web workbench is added.
- [ ] **COMP-03**: New paths use `pathlib.Path` or equivalent cross-platform path handling.
- [ ] **COMP-04**: New Markdown, JSON, and HTML reads/writes explicitly use UTF-8 encoding.
- [ ] **COMP-05**: README documents Windows PowerShell setup and Web UI startup commands.

### Safety and Observability

- [ ] **SAFE-01**: `.env.sample` contains placeholders only and no real tokens.
- [ ] **SAFE-02**: Web UI displays whether Tushare token is configured without revealing the token value.
- [ ] **SAFE-03**: Provider/task errors are visible to the user without crashing the whole Web UI.
- [ ] **SAFE-04**: Generated data artifacts include provider warnings or degraded-mode notes when data coverage is incomplete.

## v2 Requirements

### Clipboard and OCR

- **V2-CLIP-01**: User can paste an image directly into the Web UI with Ctrl+V.
- **V2-OCR-01**: System can OCR uploaded images and append extracted text to `image_evidence.md`.
- **V2-VLM-01**: System can use a multimodal model to classify and summarize financial report screenshots.

### Productization

- **V2-API-01**: System can expose long-running tasks through FastAPI.
- **V2-TASK-01**: System can run long tasks through a queue such as Celery/RQ.
- **V2-DB-01**: System can persist task history in SQLite/Postgres.
- **V2-UI-01**: System can use a React/Vue front end if the local workbench needs productization.

### Provider Expansion

- **V2-HKUS-01**: Provider abstraction supports fuller HK and US financial data coverage.
- **V2-SCRN-01**: Screener can become provider-aware after the single-stock data path is stable.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Hosted SaaS deployment | v1 is a local workbench; hosting adds auth, secret isolation, queueing, and cost concerns. |
| User accounts and billing | Not needed for local operation. |
| Trading or broker order execution | The project is analysis/reporting, not execution. |
| Full AKShare/Tushare parity in v1 | AKShare endpoint coverage must be validated incrementally. |
| Rewriting existing Claude workflows | The Web UI should preserve and complement them. |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| DATA-01 | Phase 1 | Pending |
| DATA-02 | Phase 1 | Pending |
| DATA-03 | Phase 1 | Pending |
| DATA-04 | Phase 1 | Pending |
| DATA-05 | Phase 2 | Pending |
| DATA-06 | Phase 2 | Pending |
| DATA-07 | Phase 1 | Pending |
| WEB-01 | Phase 3 | Pending |
| WEB-02 | Phase 3 | Pending |
| WEB-03 | Phase 3 | Pending |
| WEB-04 | Phase 3 | Pending |
| WEB-05 | Phase 3 | Pending |
| WEB-06 | Phase 3 | Pending |
| WEB-07 | Phase 3 | Pending |
| INPT-01 | Phase 4 | Pending |
| INPT-02 | Phase 4 | Pending |
| INPT-03 | Phase 4 | Pending |
| INPT-04 | Phase 4 | Pending |
| INPT-05 | Phase 4 | Pending |
| INPT-06 | Phase 4 | Pending |
| COMP-01 | Phase 5 | Pending |
| COMP-02 | Phase 5 | Pending |
| COMP-03 | Phase 1 | Pending |
| COMP-04 | Phase 1 | Pending |
| COMP-05 | Phase 5 | Pending |
| SAFE-01 | Phase 1 | Pending |
| SAFE-02 | Phase 3 | Pending |
| SAFE-03 | Phase 3 | Pending |
| SAFE-04 | Phase 2 | Pending |

**Coverage:**
- v1 requirements: 28 total
- Mapped to phases: 28
- Unmapped: 0

---
*Requirements defined: 2026-04-18*
*Last updated: 2026-04-18 after initialization*
