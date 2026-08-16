# Templates

Reusable code for authoring Power BI PBIP projects.

## `build_report_visuals.py`

Full working generator that produces the Aurum Bank report (190 visuals across 7 pages). Copy and adapt for new reports.

**What to keep as-is:**
- Literal helpers (`lit`, `lit_str`, `lit_bool`, `lit_dbl`, `lit_long`, `solid_color`)
- `container_bg_border()` and `title_obj()` — standard chrome
- All visual builder functions (`card`, `line_chart`, `bar_chart`, `column_chart`, `donut`, `pie`, `gauge`, `slicer_col`, `table_visual`, `matrix_visual`, `waterfall`, `treemap`, `nav_button`, `textbox`, `shape_rect`, `image_visual`)
- Layout constants (`CONTENT_X`, `CONTENT_W`, `GAP`, `COL_W`, `COL_W2`, `COL_W3`, `ROW1_Y`, `KPI_H`, `SUB_H`, `CHART_H`, `CHART_H_LG`)
- Sidebar (`build_sidebar`) — parametrize with your own brand text
- Page header (`build_page_header`)

**What to change per project:**
- `PALETTE` — your brand colors
- `PAGES` — your page keys and display names
- `NAV_LABELS` — short sidebar labels
- `page_hash()` — usually keep as-is (SHA1 truncated to 20 chars)
- `PAGE_BUILDERS` — per-page `build_xxx()` functions with your visual layouts
- `BASE` — path to your PBIP report's `definition/pages` folder

**Usage:**
```bash
# From your project root
python src/build_report_visuals.py
```

Generator wipes the `pages/*/` folders and regenerates from scratch. Safe to re-run.

## Adapting to Your Report

1. Copy this file to your project's `src/` folder
2. Edit `BASE` at the top
3. Edit `PALETTE`, `PAGES`, `NAV_LABELS`
4. Rewrite the `build_xxx(hashes)` functions for your pages
5. Register `PAGE_BUILDERS` dict at the bottom
6. Run — every JSON gets validated automatically by Power BI Desktop on next open
