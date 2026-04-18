# Roadmap: Turtle Investment Framework Web Workbench

## Overview

This roadmap upgrades the existing Turtle_investment_framework repository without disrupting its current CLI and Claude command workflows. The build order is artifact-first: create a provider boundary, make AKShare the default no-token data path, expose the functionality through a local Streamlit workbench, add durable user evidence inputs, then update docs and compatibility surfaces.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions

- [ ] **Phase 1: Provider Foundation** - Add configuration, provider boundaries, and Tushare compatibility wrappers without changing existing CLI behavior.
- [ ] **Phase 2: AKShare Data Pack** - Implement AKShare A-share collection as the default no-token path and emit compatible market data artifacts with warnings.
- [ ] **Phase 3: Streamlit Workbench Shell** - Add a local Web UI for stock input, provider selection, task execution, and report browsing.
- [ ] **Phase 4: Evidence Input Workspace** - Add PDF, text/Markdown, and image upload inputs with durable evidence artifacts.
- [ ] **Phase 5: Workflow Compatibility and Documentation** - Update docs, commands, and verification surfaces so CLI, Claude workflows, and Web UI coexist cleanly.

## Phase Details

### Phase 1: Provider Foundation
**Goal**: Establish the data-provider abstraction, configuration, and compatibility safeguards needed before adding AKShare as a default provider.
**Depends on**: Nothing (first phase)
**Requirements**: [DATA-01, DATA-02, DATA-03, DATA-04, DATA-07, COMP-03, COMP-04, SAFE-01]
**UI hint**: no
**Success Criteria** (what must be TRUE):
  1. `requirements.txt` includes AKShare and any provider-model dependency needed by the abstraction.
  2. `.env.sample` documents `DATA_PROVIDER=akshare` without containing real tokens.
  3. New provider modules exist without importing AKShare into `scripts/tushare_collector.py`.
  4. Existing Tushare imports and tests still use `TushareClient` successfully.
  5. New provider/config code uses cross-platform paths and UTF-8 file handling.
**Plans**: TBD

Plans:
- [ ] 01-01: Add provider configuration and dependency baseline.
- [ ] 01-02: Define provider result models and adapter interface.
- [ ] 01-03: Wrap existing Tushare behavior behind the provider interface while preserving `tushare_collector.py`.

### Phase 2: AKShare Data Pack
**Goal**: Make AKShare the default A-share provider and generate a compatible `data_pack_market.md` with explicit missing-field and source warnings.
**Depends on**: Phase 1
**Requirements**: [DATA-05, DATA-06, SAFE-04]
**UI hint**: no
**Success Criteria** (what must be TRUE):
  1. User can run provider-aware collection for an A-share without `TUSHARE_TOKEN`.
  2. AKShare-generated output writes `output/{code}_{company}/data_pack_market.md`.
  3. Generated output identifies AKShare as the data source and records unavailable sections or fields.
  4. Tushare provider mode still works for users with a configured token.
  5. Tests or fixtures validate AKShare normalization and degraded-field warnings.
**Plans**: TBD

Plans:
- [ ] 02-01: Map AKShare endpoints to existing data-pack sections.
- [ ] 02-02: Implement AKShare adapter and data-pack assembly.
- [ ] 02-03: Add provider-aware CLI entry point and tests.

### Phase 3: Streamlit Workbench Shell
**Goal**: Provide a local Streamlit interface for choosing a stock/provider, launching data collection, viewing task feedback, and browsing existing reports.
**Depends on**: Phase 2
**Requirements**: [WEB-01, WEB-02, WEB-03, WEB-04, WEB-05, WEB-06, WEB-07, SAFE-02, SAFE-03]
**UI hint**: yes
**Success Criteria** (what must be TRUE):
  1. User can start the app with `.\\.venv\\Scripts\\python.exe -m streamlit run web\\app.py` on Windows.
  2. User can enter a stock code and choose `akshare`, `tushare`, or `auto` in the UI.
  3. Running collection from the UI shows task status and captured command output.
  4. Existing Markdown and HTML reports under `output/` can be selected and previewed.
  5. UI displays token presence without revealing token contents.
**Plans**: TBD

Plans:
- [ ] 03-01: Add Streamlit app shell and settings/report services.
- [ ] 03-02: Add provider-aware task runner with stdout/stderr capture.
- [ ] 03-03: Add output report browser and Markdown/HTML preview.

### Phase 4: Evidence Input Workspace
**Goal**: Let users provide annual report PDFs, pasted text/Markdown, and image evidence through the Web UI, then persist those inputs as reusable artifacts.
**Depends on**: Phase 3
**Requirements**: [INPT-01, INPT-02, INPT-03, INPT-04, INPT-05, INPT-06]
**UI hint**: yes
**Success Criteria** (what must be TRUE):
  1. User can upload a PDF into `output/{code}_{company}/inputs/`.
  2. User can save pasted text/Markdown into the company input workspace.
  3. User can upload multiple images and assign each a label and note.
  4. Images are saved under `output/{code}_{company}/inputs/images/`.
  5. `image_evidence.md` is generated with filename, label, note, source type, timestamp, and OCR placeholder.
**Plans**: TBD

Plans:
- [ ] 04-01: Add input workspace services and file persistence.
- [ ] 04-02: Add PDF and text/Markdown input UI.
- [ ] 04-03: Add image upload metadata UI and `image_evidence.md` generation.

### Phase 5: Workflow Compatibility and Documentation
**Goal**: Align README, environment docs, tests, and Claude command guidance with the new provider-aware Web workbench while preserving old workflows.
**Depends on**: Phase 4
**Requirements**: [COMP-01, COMP-02, COMP-05]
**UI hint**: no
**Success Criteria** (what must be TRUE):
  1. README documents AKShare default provider, optional Tushare, and Web UI launch.
  2. README documents PDF/text/image input workflow.
  3. Existing CLI commands remain documented as supported paths.
  4. Claude command docs reference provider-aware artifacts without requiring Web UI.
  5. Test suite passes or documents any intentionally skipped live-data tests.
**Plans**: TBD

Plans:
- [ ] 05-01: Update README and setup docs.
- [ ] 05-02: Update Claude command guidance and compatibility notes.
- [ ] 05-03: Run verification and close documentation/test gaps.

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Provider Foundation | 0/TBD | Not started | - |
| 2. AKShare Data Pack | 0/TBD | Not started | - |
| 3. Streamlit Workbench Shell | 0/TBD | Not started | - |
| 4. Evidence Input Workspace | 0/TBD | Not started | - |
| 5. Workflow Compatibility and Documentation | 0/TBD | Not started | - |
