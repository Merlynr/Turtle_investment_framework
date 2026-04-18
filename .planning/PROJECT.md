# Turtle Investment Framework Web Workbench

## What This Is

Turtle Investment Framework Web Workbench is a brownfield upgrade of the existing Turtle_investment_framework project into a local Web investment analysis workbench. It keeps the existing Python scripts, Claude command workflow, Markdown/HTML report generation, and valuation/report structure, while adding a lower-friction data source path and a Streamlit interface for everyday use.

The first users are local analysts and individual investors who want to run A-share fundamental analysis without requiring a paid Tushare setup on day one. The workbench should let them collect market/financial data, provide annual report inputs, add image or text evidence, and browse generated reports from one local UI.

## Core Value

The project must make local stock fundamental analysis runnable through a friendly Web workbench with a free default data source, while preserving the existing CLI and Claude command analysis workflow.

## Requirements

### Validated

- Existing CLI data collection workflow works through `scripts/tushare_collector.py`.
- Existing PDF preprocessing workflow works through `scripts/pdf_preprocessor.py`.
- Existing Markdown to HTML dashboard generation works through `scripts/report_to_html.py`.
- Existing Claude command workflows live under `.claude/commands/` and remain an important operating mode.

### Active

- [ ] Add AKShare as the default free A-share data provider.
- [ ] Keep Tushare Pro as an optional enhanced provider for users with a token.
- [ ] Introduce a provider abstraction so new data sources do not require rewriting the analysis pipeline.
- [ ] Add a Streamlit local Web UI for stock input, data source selection, file inputs, and report browsing.
- [ ] Support PDF upload as an annual report input.
- [ ] Support text and Markdown paste as supplemental report input.
- [ ] Support image upload as evidence input, with per-image labels or notes.
- [ ] Generate a durable `image_evidence.md` file from uploaded image metadata and notes.
- [ ] Preserve compatibility with existing CLI commands and `.claude/commands` workflows.
- [ ] Keep Windows PowerShell usage first-class, including `.venv\Scripts\python.exe` commands and UTF-8 file handling.

### Out of Scope

- Public multi-user SaaS deployment - defer until the local workbench and provider abstraction are stable.
- Account system, authentication, billing, and tenant isolation - not needed for local v1.
- Replacing the existing Claude/CLI workflow - the Web UI is an additional entry point, not a rewrite.
- Complete parity for every Tushare-specific field in the first AKShare implementation - missing fields may be marked unavailable or deferred.
- Full Ctrl+V clipboard image paste in the first Web UI phase - start with image upload, then add a custom paste component later.
- OCR and multimodal image extraction in the first Web UI phase - preserve image evidence first, then add recognition later.

## Context

The repository is a fork of `terancejiang/Turtle_investment_framework`, currently pointed at `Merlynr/Turtle_investment_framework`. The current project is v2.0-beta and is organized around Python scripts plus Claude Code slash-command workflows.

Important existing entry points:

- `scripts/tushare_collector.py` collects structured market and financial data through Tushare Pro.
- `scripts/pdf_preprocessor.py` extracts annual report PDF sections.
- `scripts/report_to_html.py` converts Markdown reports into a styled HTML dashboard.
- `scripts/screener_core.py` implements the batch stock screener.
- `.claude/commands/business-analysis.md` and `.claude/commands/turtle-analysis.md` describe the higher-level LLM/Agent workflows.
- `requirements.txt` currently includes Tushare, pandas, pdfplumber, requests, pyarrow, matplotlib, Jinja2, and yfinance, but not AKShare or Streamlit.

Recent local modifications added Windows PowerShell support through `init.ps1`, README updates, UTF-8 read/write fixes, and safer Windows temporary PDF handling. Future Web work should respect that Windows is the primary local environment.

AKShare is intended to reduce onboarding friction because it does not require a Tushare token. Tushare should remain available as an enhanced provider because existing code, tests, and report assumptions already depend on Tushare-shaped data.

## Constraints

- **Compatibility**: Existing CLI scripts and Claude command workflows must continue to work unless a phase explicitly migrates them.
- **Data model**: New providers should normalize into the existing `data_pack_market.md` report shape where practical.
- **Source quality**: AKShare data may have different fields, units, labels, and stability from Tushare; provider adapters must record source and mark unavailable data honestly.
- **Windows**: Paths should use `pathlib.Path`, scripts should run in PowerShell, and text files should be read/written with UTF-8.
- **Security**: `.env.sample` must never contain real tokens; user secrets remain in `.env` or process environment.
- **Scope**: v1 is a local workbench, not a hosted SaaS.
- **UI**: Streamlit is the preferred first Web layer; FastAPI/React/Vue are deferred until productization.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use AKShare as the default data source for A-share v1 | Removes paid token requirement and makes the Web workbench useful immediately | Pending |
| Keep Tushare as optional enhanced provider | Existing collector, tests, and report assumptions are Tushare-oriented | Pending |
| Add a provider abstraction instead of editing Tushare code in place | Reduces risk to existing CLI workflow and allows gradual parity | Pending |
| Build Streamlit first | Fastest path to a local data/AI workbench with file uploads and report previews | Pending |
| Start image support with upload and metadata, not clipboard paste/OCR | Delivers useful evidence capture before custom component and OCR complexity | Pending |
| Treat Web UI as additive | The original CLI and Claude command workflows remain supported | Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition**:
1. Requirements invalidated? Move to Out of Scope with reason.
2. Requirements validated? Move to Validated with phase reference.
3. New requirements emerged? Add to Active.
4. Decisions to log? Add to Key Decisions.
5. "What This Is" still accurate? Update if drifted.

**After each milestone**:
1. Full review of all sections.
2. Core Value check - still the right priority?
3. Audit Out of Scope - reasons still valid?
4. Update Context with current state.

---
*Last updated: 2026-04-18 after initialization*
