# Pitfalls Research: Turtle Investment Framework Web Workbench

## Context

This is a brownfield upgrade of a Python/Claude-command investment analysis framework. The key change is adding AKShare as the default free data source and a Streamlit local workbench while preserving the existing Tushare collector, CLI behavior, output artifacts, and Claude command workflows.

## Critical Pitfalls

### 1. Mixing AKShare Logic Directly Into TushareClient

**Warning signs**

- `scripts/tushare_collector.py` imports `akshare`.
- Existing tests that patch `tushare_collector.ts` start failing.
- Tushare-specific mixins gain `if provider == "akshare"` branches.

**Prevention strategy**

- Keep `scripts/tushare_collector.py` as a compatibility facade.
- Add a provider abstraction outside the existing Tushare mixin stack.
- Add a provider-aware wrapper CLI such as `scripts/market_collector.py`.

**Phase to address**

- Phase 1: Data provider foundation.

### 2. Pretending AKShare Has Full Tushare Parity

**Warning signs**

- `data_pack_market.md` sections are filled with blanks without warnings.
- Unit conversion is implicit or undocumented.
- Report text claims Tushare-level coverage when data came from public endpoints.

**Prevention strategy**

- Every normalized dataset must carry source, endpoint, unit, generated date, and warnings.
- Add a provider coverage manifest for each run.
- Mark unavailable fields explicitly instead of fabricating values.

**Phase to address**

- Phase 1 and Phase 2.

### 3. Breaking the Artifact Contract

**Warning signs**

- Web UI stores state only in Streamlit session state.
- Claude commands cannot find `data_pack_market.md`.
- Report preview works only inside the app, not from `output/`.

**Prevention strategy**

- Keep durable artifacts under `output/{code}_{company}/`.
- Treat `data_pack_market.md`, `data_pack_report.md`, report Markdown, report HTML, and evidence files as the system boundary.
- Add a run manifest rather than relying on in-memory UI state.

**Phase to address**

- Phase 2 and Phase 3.

### 4. Long-Running Tasks Freezing the UI

**Warning signs**

- Streamlit button directly runs a multi-minute subprocess without progress or logs.
- User cannot tell whether Tushare/AKShare/PDF parsing is still running.
- Exceptions appear only in terminal output.

**Prevention strategy**

- Wrap subprocess/script calls in a workbench service layer.
- Capture stdout/stderr and show it in the UI.
- Start with synchronous tasks for MVP, but isolate them behind a task API so a queue can replace it later.

**Phase to address**

- Phase 3.

### 5. Secret Leakage

**Warning signs**

- `.env.sample` contains a real token.
- Web UI echoes `TUSHARE_TOKEN`.
- Logs include provider credentials.

**Prevention strategy**

- Keep `.env.sample` as placeholders only.
- Display only whether a token is set, never the token value.
- Redact environment variables in logs.

**Phase to address**

- Phase 1 and Phase 3.

### 6. Windows Path and Encoding Regressions

**Warning signs**

- Code manually concatenates `/` or `\\`.
- Chinese report text breaks on PowerShell.
- Tests fail with `UnicodeDecodeError`.

**Prevention strategy**

- Use `pathlib.Path` for new workbench and provider code.
- Read/write Markdown, JSON, TOML, and HTML with `encoding="utf-8"`.
- Document Windows launch commands.

**Phase to address**

- Every phase.

### 7. Image Evidence Without Provenance

**Warning signs**

- Uploaded images are saved but cannot be tied to a stock, run, source, or note.
- Later OCR cannot tell which image is a balance sheet vs a management discussion screenshot.

**Prevention strategy**

- Save images under `output/{code}_{company}/inputs/images/`.
- Generate `image_evidence.md` with filename, source type, label, note, timestamp, and future OCR placeholder.
- Defer OCR until metadata persistence is stable.

**Phase to address**

- Phase 4.

### 8. Overbuilding SaaS Infrastructure Too Early

**Warning signs**

- FastAPI, React, Redis, Celery, database migrations, and auth appear before local flows work.
- Project loses compatibility with current CLI/Claude workflows.

**Prevention strategy**

- Use Streamlit for local v1.
- Defer FastAPI/frontend split until the workbench proves useful.
- Keep all v1 state file-based under the existing repo.

**Phase to address**

- Roadmap-level scope guard.

## Roadmap Guidance

1. Build the provider boundary before AKShare-specific behavior.
2. Preserve artifact paths before building UI features.
3. Make missing data visible instead of hiding provider limitations.
4. Treat Streamlit as the control surface, not the business logic layer.
5. Save evidence before trying to understand evidence.

## Confidence

High. These pitfalls come directly from the repository shape, existing Tushare-specific tests/imports, Windows changes already made locally, and the user-stated local workbench scope.
