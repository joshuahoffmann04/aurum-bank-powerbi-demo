# Aurum Bank — Power BI Executive Demo Report

> Production-look Power BI demo for the fictitious **Aurum Private & Commercial Bank**.
> Showcases best-practice architecture: Medallion (Bronze/Silver/Gold) in Power Query,
> Star-Schema semantic model in TMDL, ~30 DAX measures, 7-page report with unified design.

**Frontend:** German · **Source code:** English · **Format:** PBIP (git-versionable)

![Aurum Logo](assets/AurumBank_Logo.svg)

## Requirements

- **Power BI Desktop** — January 2025 or later (for PBIR GA support)
- **Python 3.11+** (only if regenerating raw data)

## Quick Start

1. **Open the report.** Double-click `src/AurumBank/AurumBank.pbip` — Power BI Desktop opens with the model + report.
2. **(Optional) Regenerate the data.**
   ```bash
   pip install -r requirements.txt
   python -m src.generate_data
   ```
   Regenerates `data/AurumBank_RawData.xlsx` deterministically (same seed → same file).

## Project Structure

```
PowerBI-Demo/
├── data/                        # Generated Excel source data (checked in)
│   └── AurumBank_RawData.xlsx
├── src/
│   ├── generate_data.py         # Python data generator
│   └── AurumBank/               # PBIP project root
│       ├── AurumBank.pbip       # Project entry point — open this in Desktop
│       ├── AurumBank.SemanticModel/   # TMDL semantic model
│       │   └── definition/
│       │       ├── expressions.tmdl   # Bronze + Silver M expressions
│       │       ├── relationships.tmdl # 16 star-schema relationships
│       │       └── tables/            # One .tmdl per table (8 dims + 5 facts + _Measures)
│       └── AurumBank.Report/          # PBIR-enhanced report
│           └── definition/
│               ├── pages/             # 7 pages, each with visuals/ subfolder
│               ├── bookmarks/         # Bookmark definitions
│               └── report.json        # Report-level settings + theme
├── assets/                      # Logo SVG, theme JSON
└── docs/                        # Architectural documentation (this folder)
    ├── README.md                 # Architecture walkthrough
    ├── data-model.md             # Star schema + table reference
    └── measures-glossary.md      # All 31 DAX measures documented
```

See [docs/README.md](docs/README.md) for the full walkthrough including data model, measure glossary, design system, and page-by-page breakdown.
