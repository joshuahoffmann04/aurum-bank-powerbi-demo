---
name: powerbi-pbip-authoring
description: Use when authoring or debugging a Power BI Project (PBIP) — the modern text-based Power BI format with TMDL semantic model and PBIR-Enhanced report. Covers exact folder structure, per-file schema versions, TMDL syntax pitfalls, visual JSON patterns, DAX measure patterns (snapshot vs sum, context-aware trends), the 4-column layout system, and common errors with fixes.
---

# Power BI PBIP Authoring

Author or fix a Power BI Project (PBIP) — the git-versionable Power BI format with TMDL semantic model and PBIR-Enhanced report definition.

## What PBIP Is

A PBIP project has two artifact folders:

```
MyProject/
├── MyProject.pbip                    # Entry point (JSON)
├── MyProject.SemanticModel/          # Model as TMDL files
│   ├── definition.pbism              # Semantic-model manifest
│   └── definition/
│       ├── database.tmdl
│       ├── model.tmdl
│       ├── expressions.tmdl          # Power Query M expressions
│       ├── relationships.tmdl
│       ├── cultures/de-DE.tmdl
│       └── tables/*.tmdl             # One file per table
└── MyProject.Report/                 # Report as PBIR-Enhanced JSON
    ├── definition.pbir               # Report manifest
    ├── StaticResources/              # Themes, images, logos
    └── definition/
        ├── version.json
        ├── report.json
        └── pages/
            ├── pages.json
            └── <20-char-hex-hash>/
                ├── page.json
                └── visuals/<name>/visual.json
```

Two rules to always remember:

1. **Page folders MUST be 20-char hex hashes**, not readable names. Human-readable names live in the `displayName` field of `page.json`. Convention: `hashlib.sha1(page_key.encode()).hexdigest()[:20]`.
2. **Visual files MUST live in `visuals/<name>/visual.json` subfolders**, never as flat `visuals/<name>.json`.

## Critical Schema Versions (per file)

Power BI Desktop is strict about these. Wrong version = silent parsing failure.

| File | Schema URL suffix | Version property |
|---|---|---|
| `.pbip` | – (no schema) | `"1.0"` in root |
| `.pbir` | `.../definitionProperties/2.0.0/schema.json` | `"4.0"` in root |
| `.pbism` | `.../definitionProperties/1.0.0/schema.json` | `"4.0"` in root (NOT 1.0 — 1.0 signals legacy model.bim mode) |
| `definition/version.json` | `.../versionMetadata/1.0.0/schema.json` | `"2.0.0"` |
| `definition/report.json` | `.../report/3.2.0/schema.json` | – |
| `definition/pages/pages.json` | `.../pagesMetadata/1.0.0/schema.json` | – |
| `definition/pages/<h>/page.json` | `.../page/2.1.0/schema.json` | – |
| `.../visuals/<n>/visual.json` | `.../visualContainer/2.8.0/schema.json` | – |

## Quick-Start: Progressive Disclosure

Read the relevant reference(s) as you need them:

- Layout, folder structure, files inventory — read [references/pbip-file-structure.md](references/pbip-file-structure.md)
- Writing TMDL (model, tables, measures, relationships) — read [references/tmdl-authoring.md](references/tmdl-authoring.md)
- Building visuals (cards, charts, slicers, sidebars) — read [references/pbir-visuals.md](references/pbir-visuals.md)
- DAX measure patterns (snapshot vs sum, YTD, context-aware trends) — read [references/dax-measure-patterns.md](references/dax-measure-patterns.md)
- Consistent multi-page layout — read [references/layout-system.md](references/layout-system.md)
- Deterministic dummy data generation (Python) — read [references/data-generation.md](references/data-generation.md)
- Debugging a report that won't open — read [references/common-errors.md](references/common-errors.md)

## Reusable Generator

The Python visual generator that produces all 190 visuals of the Aurum Bank demo lives at [templates/build_report_visuals.py](templates/build_report_visuals.py). Copy and adapt for other reports — the layout constants (`CONTENT_X`, `COL_W`, `GAP`, `KPI_H`, `CHART_H`) and visual builder functions (`card`, `line_chart`, `bar_chart`, `donut`, `gauge`, `slicer_col`, `table_visual`, `waterfall`, `nav_button`, `textbox`, `shape_rect`) are reusable.

## The Golden Rule for Debugging

If Power BI Desktop refuses to open a PBIP, the exception `Detaillierter Fehler` in its feedback dialog names the exact file and line. Fix that one thing, save, try again. The error progression through the load pipeline is deterministic:

1. `.pbism` parsing → `.pbir` parsing → `report.json` parsing
2. `database.tmdl` → `model.tmdl` → `expressions.tmdl`
3. Table TMDL files → `relationships.tmdl` → `_Measures.tmdl`
4. Model instantiation in Analysis Services (relationship ambiguity, path validity)
5. Data source resolution (`File.Contents()` needs absolute path)
6. Report `version.json` → `report.json` → `pages.json`
7. Page files → visual files → visual rendering (JavaScript-side)

An error at layer N means all previous layers passed. Read [references/common-errors.md](references/common-errors.md) for the concrete errors and fixes.
