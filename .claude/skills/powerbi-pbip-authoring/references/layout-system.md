# Layout System — 4-Column Grid

Consistent layout across every page. All 7 pages in Aurum Bank use these constants.

## Constants

```python
CONTENT_X = 260          # Left edge of content (after 240px sidebar + 20px gap)
CONTENT_W = 1160         # Content width (1440 canvas - 240 sidebar - 40 padding)
GAP = 15                 # Standard horizontal + vertical gap between visuals

# 4-column grid:
COL_W  = (CONTENT_W - 3 * GAP) // 4   # = 278px per column
COL_W2 = COL_W * 2 + GAP              # = 571px (2 columns wide)
COL_W3 = COL_W * 3 + GAP * 2          # = 864px (3 columns wide)

# Vertical rhythm:
ROW1_Y      = 120        # Top of first content row (below 110px header area)
KPI_H       = 105        # Main KPI card height
SUB_H       = 90         # Sub-KPI card height
CHART_H     = 260        # Standard chart height
CHART_H_LG  = 285        # Large chart height (typically bottom rows)
GAUGE_H     = 250        # Gauge height (Risiko page)
```

## Canvas & Sidebar

```
Canvas: 1440 × 900 (fixed, matches Full-HD 16:10 area)

┌────────────┬─────────────────────────────────────────────┐
│  Sidebar   │             Content Area                     │
│  240 px    │             1160 px wide                     │
│            │                                              │
│  [AU]      │  Header (y 12–110)                           │
│  AURUM     │    ┌───────┐┌───────┐┌───────┐┌───────┐    │
│  BANK      │    │ KPI 1 ││ KPI 2 ││ KPI 3 ││ KPI 4 │    │
│  Exec…     │    └───────┘└───────┘└───────┘└───────┘    │
│  ──────    │                                              │
│  Über.     │    ┌─────────────────┐┌─────────────────┐  │
│  GuV       │    │                 ││                 │  │
│  Retail    │    │    Chart 1      ││    Chart 2      │  │
│  Corp.     │    │                 ││                 │  │
│  Wealth    │    └─────────────────┘└─────────────────┘  │
│  Risiko    │                                              │
│  Details   │    ┌─────────────────────┐┌───────────┐    │
│            │    │                     ││ Mini KPI  │    │
│            │    │      Wide chart     │├───────────┤    │
│            │    │                     ││ Mini KPI  │    │
│            │    └─────────────────────┘└───────────┘    │
│            │                                              │
│  Stand:    │                                              │
│  © Aurum   │                                              │
└────────────┴─────────────────────────────────────────────┘
```

## Sidebar Structure (0..240 wide, 0..900 tall)

Layered z-order (bottom to top):
1. Full-height dark rectangle (`primary` color)
2. Gold "AU" badge (60×60, centered horizontally at x=90..150, y=30..90)
3. "AURUM BANK" wordmark (y=100..142)
4. "Executive Report" tagline (y=148..180)
5. Divider line (y=190)
6. 7 nav buttons (y=210 + i*(48+6), each 220 wide × 48 tall)
7. For active page: 4px gold accent bar on far-left edge next to active button
8. Footer text "Stand 31.12.2025 · © Aurum Bank AG" (y=810..890)

Nav button uses `actionButton` visualType with `visualLink.type='PageNavigation'` and `navigationSection=<target hash>`.

## Content Row Patterns

Common layouts (all use CONTENT_X, GAP, COL_W as anchors):

### Pattern A: 4 equal KPI cards
```
[COL_W][gap][COL_W][gap][COL_W][gap][COL_W]
```
Used for standard top rows. Total = 4·278 + 3·15 = 1157 ≈ 1160.

### Pattern B: 2 large charts
```
[COL_W2                  ][gap][COL_W2                  ]
```
Total = 2·571 + 15 = 1157.

### Pattern C: Wide chart + mini stack
```
[COL_W3 (wide chart)              ][gap][COL_W (3 mini)]
                                        [───────────────]
                                        [───────────────]
                                        [───────────────]
```
Total = 864 + 15 + 278 = 1157. The right column stacks 3 mini KPIs with `(CHART_H_LG - 2*GAP) // 3 ≈ 85px` each.

### Pattern D: Big table
```
[───────── CONTENT_W ─────────]
```
Full-width. Used on Details page for the transaction table.

## Header Structure

Reserved for page title + subtitle:
- Page title: `x=260, y=12, w=1000, h=65`, 22pt Segoe UI Light — height accommodates tall letters (F, E, K)
- Page subtitle: `x=260, y=80, w=1000, h=30`, 10pt Segoe UI, neutral gray

## Card Font Sizing

Default value_font_size for cards: **28pt** (via `objects.labels.fontSize = 28D`).

Rationale: Power BI's default card font (~45pt) truncates values like `"47,2 Mrd €"` in a 278px card. At 28pt, values up to ~10 characters fit comfortably.

For mini cards (85px tall) use **22pt**.

## Consistency Checklist

Every page in a professional report should:

- [ ] Start content at `y=120` (below header)
- [ ] Use `GAP=15` everywhere — no 10, 12, or 20 mixed in
- [ ] Use `COL_W=278` for card widths — never 275 or 280
- [ ] Multi-column chart widths: exactly `COL_W2=571` or `COL_W3=864`
- [ ] Same-height rows across pages (KPI row = 105 on all pages)
- [ ] Sidebar identical (copy-paste `build_sidebar` output)
- [ ] Header identical (copy-paste `build_page_header` output)

## When to Break Consistency

- Risiko page uses 3 gauges (~377 wide each) in row 1 instead of 4 KPIs — semantic reason: 3 regulatory metrics naturally match 3 gauges. Below that, revert to standard 4-column grid.
- Details page uses full-width table in row 3 (uses `CONTENT_W` directly instead of column math).

Otherwise: **be strict.** Inconsistency is more visible than any single visual's imperfection.

## The Python Generator Approach

Layout math is repetitive — extract into a generator function. See [templates/build_report_visuals.py](../templates/build_report_visuals.py) for the pattern. Every page function calls `build_sidebar()` and `build_page_header()` first, then adds page-specific visuals using the shared layout constants.
