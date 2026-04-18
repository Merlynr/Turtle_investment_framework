# Research Summary: Turtle Investment Framework Web Workbench

## Executive Summary

The project should evolve through an additive brownfield architecture. Keep the existing Tushare collector, output artifacts, tests, and Claude command workflows intact, then add a provider-aware service layer and Streamlit local workbench on top.

The main technical choice is to make AKShare the default free A-share provider without pretending it is a drop-in replacement for Tushare. Provider adapters should normalize data into the current report artifact shape and include source, endpoint, unit, and warning metadata.

## Stack

- **Streamlit**: local Web workbench for stock input, provider choice, file upload, text paste, report browsing, progress/log display.
- **AKShare**: default free A-share provider.
- **Tushare**: optional enhanced provider; existing `scripts/tushare_collector.py` remains compatible.
- **yfinance**: keep as fallback/supplement for HK/US paths where appropriate.
- **Pillow**: image validation and metadata handling for uploaded evidence.
- **pydantic or dataclasses**: normalized provider result models with source and warning metadata.
- **pathlib + UTF-8**: required for Windows-friendly new code.

## Features

### v1 Table Stakes

- Data source selection: AKShare default, Tushare optional, Auto later.
- Provider abstraction with normalized outputs and warnings.
- Provider-aware collection CLI/service entry point.
- Streamlit local workbench shell.
- Stock code input and output directory awareness.
- PDF upload/reuse.
- Text/Markdown paste.
- Image upload with labels/notes.
- `image_evidence.md` generation.
- Existing report gallery for Markdown/HTML artifacts.
- CLI and Claude command compatibility.

### Differentiators

- Provider coverage manifest and missing-field visibility.
- Evidence discipline: durable user-supplied PDF/text/image inputs.
- Report lineage and run manifest.
- Claude workflow handoff bundle.

### Deferred

- Ctrl+V clipboard image paste.
- OCR and multimodal image extraction.
- Full FastAPI/React/Vue productization.
- Multi-user SaaS/auth/billing.
- Full Tushare parity for every AKShare field.

## Architecture

The stable contract is artifact-first:

- `output/{code}_{company}/data_pack_market.md`
- `output/{code}_{company}/data_pack_report.md`
- `output/{code}_{company}/qualitative_report.md`
- `output/{code}_{company}/qualitative_report.html`
- `output/{code}_{company}/inputs/`
- `output/{code}_{company}/image_evidence.md`
- future `run_manifest.json`

Streamlit should call workbench services. Workbench services call provider adapters, existing scripts, and report helpers. Existing Tushare code stays intact.

Recommended structure:

```text
scripts/data_providers/
  base.py
  akshare_provider.py
  tushare_provider.py
  yfinance_provider.py
scripts/market_collector.py
web/app.py
web/services/
  inputs.py
  pipeline.py
  reports.py
  settings.py
```

## Major Risks

- AKShare field/unit mismatch with Tushare assumptions.
- Breaking existing tests that patch/import `TushareClient`.
- Long-running tasks blocking Streamlit without logs.
- Token leakage through samples, UI, or logs.
- Windows path and encoding regressions.
- Image files saved without provenance.
- Premature SaaS architecture.

## Recommended Roadmap Shape

1. **Data provider foundation**: dependencies, config, provider models, Tushare wrapper, tests.
2. **AKShare A-share data pack**: default provider, section coverage, missing-field manifest, compatible `data_pack_market.md`.
3. **Streamlit workbench shell**: local app, provider selection, task logs, report browser.
4. **Input evidence workspace**: PDF upload, text paste, image upload, labels/notes, `image_evidence.md`.
5. **Workflow/report integration**: README, command updates, report lineage, HTML preview, existing CLI compatibility.
6. **Later evidence intelligence**: clipboard paste, OCR, multimodal extraction.

## Confidence

High for the phase order and brownfield compatibility strategy. Medium for exact AKShare endpoint parity until implementation validates real endpoint outputs against the existing report sections.
