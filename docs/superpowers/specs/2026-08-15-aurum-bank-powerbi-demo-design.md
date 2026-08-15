# Aurum Bank — Executive Power BI Demo Report

**Status:** Draft for review
**Date:** 2026-08-15
**Owner:** Joshua Hoffmann
**Purpose:** Professional Power BI demo showcasing the full capabilities of the platform (Medallion architecture, Star Schema, DAX measures, multi-page report with unified design) using a fictitious universal bank as the domain.

---

## 1. Vision & Success Criteria

Build a **publish-ready-looking Power BI report** for a fictitious "Aurum Private & Commercial Bank" that:

- Is **indistinguishable from a real executive report** in look, tone, and data plausibility.
- Demonstrates **best-practice architecture**: Excel → Bronze → Silver → Gold in Power Query, Star Schema semantic model in TMDL, well-organized DAX measures.
- Uses **diverse, purposeful visuals** — no chart type appears more than needed; each visual is chosen for the story it tells.
- Follows a **unified, high-end design system** (Aurum brand: anthracite + champagne gold, warm cream canvas).
- Has a **frontend in German** and **source code / identifiers in English** (industry standard).
- Ships as a **PBIP project** (Power BI Project, TMDL + PBIR-JSON), git-versionable.

**Definition of Done:** Opening the `.pbip` in Power BI Desktop produces a 7-page report that could pass for a real bank's internal executive dashboard.

---

## 2. Domain & Storytelling

**Domain:** Executive Overview of a German universal bank (Retail + Corporate + Wealth), C-level perspective.

**Bank identity:** Aurum Private & Commercial Bank — modern private-and-commercial bank with international ambition. Positioning references: Berenberg, Julius Bär.

**Time perspective:** Static as-of-date `31.12.2025`. All "current" values, KPI badges, and comparisons anchor to this date. Prevents the report from ever "looking old".

**Baked-in macroeconomic narrative** (so trends tell a real story, not random noise):
- **2021**: Corona-recovery, low interest rates, strong loan growth.
- **Q2/2022**: ECB rate turn — net interest income begins to rise.
- **Q3/2023**: Credit stress peak — NPL ratio rises modestly (mid-market corporate sector).
- **2024**: Normalization, wealth AuM recovers with market rebound.
- **2025**: Stable, healthy year with strong CET1 and improving CIR.

---

## 3. Data Layer (Excel → Medallion)

### 3.1 Excel Raw Data (`data/AurumBank_RawData.xlsx`)

Generated once by a Python script (`src/generate_data.py`) using deterministic seeded randomness so results are reproducible. Approximate volumes:

| Sheet | Rows | Purpose |
|---|---|---|
| `Customers` | ~15,000 | Retail + Corporate + Wealth customers with realistic German names, industries, segments |
| `Branches` | 25 | Filialen with city, region, coordinates |
| `Employees` | ~180 | Advisors / relationship managers |
| `Products` | ~40 | Girokonto, Sparbrief, Tagesgeld, Baufi, Firmenkredit, Depot, Fonds, ... |
| `Accounts` | ~35,000 | Customer accounts (many-to-one with customers) |
| `Transactions` | ~500,000 | Movements 2021-01-01 to 2025-12-31 |
| `LoanPortfolio` | ~60,000 | Monthly snapshot per active loan (5y × 12mo × ~1000 loans) |
| `AuMSnapshots` | ~30,000 | Monthly AuM per wealth customer |
| `GeneralLedger` | ~7,200 | Monthly balances per GL account (P&L + Balance Sheet) |
| `RiskMetrics` | 60 | Monthly regulatory KPIs (CET1, LCR, NSFR, RWA) |
| `Industries` | 20 | NACE-style industry taxonomy for corporate customers |

**Realism guardrails:**
- Names sampled from realistic German first/last name lists.
- Companies use plausible legal forms (GmbH, AG, KG, GmbH & Co. KG) + realistic industry-name patterns.
- Transaction amounts follow log-normal distributions with segment-appropriate scales.
- Branches distributed across real German cities (Berlin, Hamburg, München, Frankfurt, Köln, ...).
- Loan defaults concentrated in the 2023 stress window; corporate NPLs higher than retail.

### 3.2 Medallion Layers in Power Query

**Bronze** (`bronze_*` queries, marked "Nicht in Bericht laden"):
- One query per Excel sheet, pure `Excel.Workbook` load.
- **No transformations**. Only source connection.
- Represents raw arrival state — auditable "what came in".

**Silver** (`silver_*` queries, also not loaded):
- Cleansing: `Text.Trim`, null handling, deduplication.
- Business enrichment: derive `AgeBand`, `RegionFromPostcode`, `IsActive` flag.
- Business validation: filter out invalid rows (negative balances where not allowed, etc.).
- Naming still matches source (English) — no renaming to display labels yet.

**Gold** (final loaded queries — the ones surfaced in the model):
- Final type enforcement (`Currency.Type`, `Int64.Type`, `Date.Type`).
- Only the columns needed by the model (drops audit/staging columns).
- Surrogate keys where necessary.
- Naming: still English, PascalCase (e.g., `CustomerKey`, `TransactionAmount`).

**Naming convention:**
- Bronze: `bronze_customers`
- Silver: `silver_customers`
- Gold: `DimCustomer`, `FactTransactions`, etc. (star-schema names, loaded to model)

All Bronze and Silver queries organized in Power Query groups: `01_Bronze`, `02_Silver`, `03_Gold`.

---

## 4. Semantic Model (Star Schema)

### 4.1 Facts

| Table | Grain | Key measures live here |
|---|---|---|
| `FactGL` | GL account × month | P&L, balance sheet items |
| `FactTransactions` | one row per transaction | Transaction volume, count |
| `FactLoanPortfolio` | loan × month-end snapshot | Loan volume, NPL, Exposure |
| `FactAuM` | wealth customer × month-end | AuM, net inflows |
| `FactRiskMetrics` | month | CET1, LCR, NSFR, RWA |

### 4.2 Dimensions

| Table | Notes |
|---|---|
| `DimDate` | Full 2019–2027 range (marked as date table), German column names |
| `DimCustomer` | Segment, AgeBand, JoinDate, Region |
| `DimBranch` | City, Region, Coordinates for map visuals |
| `DimEmployee` | Role, HireDate, BranchKey |
| `DimProduct` | ProductCategory, ProductSubCategory |
| `DimSegment` | Retail / Corporate / Wealth (small conformed dim) |
| `DimAccount` | GL account tree (Assets/Liabilities/P&L subtree) |
| `DimIndustry` | NACE-style |

### 4.3 Relationships
- All single-direction, many-to-one (fact → dim).
- No bidirectional filters except one: `DimSegment ↔ DimCustomer` (mandatory for cross-segment slicing).
- Inactive relationships avoided in v1 (KISS).

### 4.4 Model organization
- Display folders for measures (see Section 5).
- Descriptive columns hidden where users should filter through dims (e.g., `CustomerKey` hidden).
- Format strings: currency in `#.##0 €;-#.##0 €;–`, percent in `0.00%`, quantities in `#.##0`.

---

## 5. DAX Measures (organized in display folders)

**Measure table:** dedicated `_Measures` table (empty, only holds measures).

**Folders:**

- **01 Base** — `Bilanzsumme`, `Eigenkapital`, `RWA`, `Umsatzerlöse`
- **02 GuV** — `Zinsüberschuss`, `Provisionsüberschuss`, `Verwaltungsaufwand`, `Risikovorsorge`, `Ergebnis vor Steuern`, `Cost-Income-Ratio`, `Return on Equity`
- **03 Retail** — `Aktive Kunden`, `Neukunden LTM`, `Kontobestand`, `Kreditvolumen Retail`
- **04 Corporate** — `Firmenkredit-Exposure`, `NPL-Quote`, `Top-20-Exposure`
- **05 Wealth** — `AuM`, `Netto-Zufluss AuM`, `Depot-Performance YTD`
- **06 Risk** — `CET1-Quote`, `LCR`, `NSFR`, `RWA-Dichte`
- **07 Time Intelligence** — `_YoY`, `_YTD`, `_MoM`, `_LTM` variants of the above

**Naming rule:** display-name in German (frontend), variables inside DAX in English. Example:
```dax
Zinsüberschuss :=
VAR interestIncome = CALCULATE([Umsatzerlöse], DimAccount[AccountCategory] = "Interest Income")
VAR interestExpense = CALCULATE([Umsatzerlöse], DimAccount[AccountCategory] = "Interest Expense")
RETURN interestIncome - interestExpense
```

---

## 6. Design System

### 6.1 Colors (Theme JSON)

| Role | Hex | Usage |
|---|---|---|
| Primary | `#1C1F26` | Anthracite: main text, sidebar, header |
| Secondary | `#C9A961` | Champagne gold: KPI highlights, brand accents |
| Accent 1 | `#2E5C6E` | Deep petrol: secondary series in charts |
| Accent 2 | `#E8DCC4` | Warm beige: card backgrounds |
| Positive | `#7A9B76` | Sage: positive deltas, on-target |
| Negative | `#B85450` | Terracotta: negative deltas, NPL, warnings |
| Neutral | `#8A8578` | Warm grey: gridlines, secondary text |
| Canvas | `#FAF7F2` | Cream: report background |

Delivered as a Power BI **Theme JSON** (`AurumBank.json`) so all visuals inherit the palette automatically.

### 6.2 Typography
- **Font family:** Segoe UI (universally available on Windows).
- **Sizes:** Titles 16pt, KPI values 28pt, KPI labels 11pt, body 10pt, footnotes 9pt.

### 6.3 Layout guidelines
- **12-column grid, 20px gutter.**
- **KPI tile height:** 100px, uniform across all pages.
- **Card style:** subtle shadow, 8px rounded corners, no hard borders.
- **Number formatting (German):** `1.234,56 €`; abbreviations `Tsd.` / `Mio.` / `Mrd.` for large values.
- **Slicers as buttons** (not dropdowns), consistently placed top-right or in header.
- **Sidebar:** 60px collapsed (icons only), 240px expanded (icons + labels). Toggleable via bookmark.

### 6.4 Logo
Self-designed SVG for "Aurum" — minimalist wordmark with a subtle gold "Au" chemical-element badge (Au = Aurum = gold, nice easter egg). Stored in `assets/AurumBank_Logo.svg`.

---

## 7. Report Pages (7 pages)

| # | Page | Key visuals |
|---|---|---|
| 1 | **Executive Overview** | 6 KPI tiles + sparklines (Bilanzsumme, RoE, CIR, CET1, AuM, Kreditvolumen); segment revenue split (donut); 5-year P&L trend (combo bar/line); regional heatmap Germany |
| 2 | **GuV & Ertragslage** | Waterfall (Zinsüberschuss → Provisionen → Kosten → Risikovorsorge → Ergebnis); YoY comparison bars; cost breakdown treemap; CIR trend line |
| 3 | **Retail Banking** | Customer cohort matrix; account portfolio composition (100% stacked bar); loan volume by region (map); new customers trend (area chart) |
| 4 | **Corporate Banking** | Industry exposure treemap; rating × maturity heatmap; Top-20 exposure ranked table; NPL trend by industry (small multiples) |
| 5 | **Wealth Management** | AuM evolution (area chart); asset allocation sunburst; advisor performance ranking (bar); net inflows waterfall by quarter |
| 6 | **Risiko & Regulatorik** | CET1 vs regulatory floor (gauge + trend); LCR/NSFR trend lines; RWA composition (donut); risk heatmap by segment × month |
| 7 | **Details / Drill-Through** | Filterable transaction table (advanced slicers); drill-through target from other pages; export-ready view |

**Every page shares:**
- Left sidebar menu (collapsible)
- Header with logo, page title, active period filter chip
- Footer with data-as-of date and "Aurum Bank | Executive Report"

---

## 8. Interactivity

- **Drill-Through** from customer/branch/loan in overview pages to details page with context.
- **Bookmarks:** sidebar toggle (collapsed/expanded), "Reset filters" button, optional "focus mode" (hide sidebar).
- **Custom tooltips:** hover on KPI shows mini-trend chart; hover on region shows top-3 branches.
- **Cross-highlighting:** enabled between all visuals on a page.
- **Sync slicers** on period selector across pages.

---

## 9. Project Structure

```
PowerBI-Demo/
├── data/
│   └── AurumBank_RawData.xlsx
├── src/
│   ├── generate_data.py                    # Reproducible data generator
│   └── AurumBank/                          # PBIP project root
│       ├── AurumBank.pbip                  # Entry point
│       ├── AurumBank.Report/
│       │   ├── definition.pbir
│       │   ├── definition/
│       │   │   ├── report.json
│       │   │   ├── pages/
│       │   │   │   ├── 01_Overview/
│       │   │   │   ├── 02_GuV/
│       │   │   │   ├── 03_Retail/
│       │   │   │   ├── 04_Corporate/
│       │   │   │   ├── 05_Wealth/
│       │   │   │   ├── 06_Risiko/
│       │   │   │   └── 07_Details/
│       │   │   └── bookmarks/
│       │   └── StaticResources/
│       │       └── SharedResources/
│       │           └── Themes/
│       │               └── AurumBank.json
│       └── AurumBank.SemanticModel/
│           ├── definition.pbism
│           └── definition/
│               ├── database.tmdl
│               ├── model.tmdl
│               ├── tables/
│               │   ├── DimDate.tmdl
│               │   ├── DimCustomer.tmdl
│               │   ├── ...
│               │   ├── FactGL.tmdl
│               │   └── _Measures.tmdl
│               └── relationships.tmdl
├── assets/
│   └── AurumBank_Logo.svg
├── docs/
│   ├── README.md                           # How to open, how to refresh
│   ├── data-model.md                       # Star schema + M code walkthrough
│   ├── measures-glossary.md                # Every DAX measure explained
│   └── superpowers/specs/
│       └── 2026-08-15-aurum-bank-powerbi-demo-design.md
└── .gitignore
```

---

## 10. Build Order (bottom-up)

1. **Python data generator** → produces Excel with all sheets, deterministic and reproducible.
2. **Excel raw file** committed to repo.
3. **PBIP scaffold** — folder structure, empty `.pbip`, theme JSON, semantic model shell.
4. **Bronze M queries** (raw loads from Excel).
5. **Silver M queries** (cleansing + enrichment).
6. **Gold M queries** (final shape → what the model consumes).
7. **TMDL: dimensions**, then facts, then relationships.
8. **DAX measures** organized in folders.
9. **Theme JSON** finalized.
10. **Report pages** built one by one (start with Overview, iterate).
11. **Bookmarks & interactivity** (sidebar toggle, drill-through, custom tooltips) last.
12. **Documentation** (README + data-model.md + measures-glossary.md).
13. **Manual smoke test** — user opens PBIP in Desktop, refreshes, sanity-checks a KPI.

---

## 11. Out of Scope (explicitly)

- No dark-mode variant (light only).
- No Row-Level Security (RLS).
- No actual publish to Power BI Service.
- No live data source — Excel is the sole source.
- No mobile layout (portrait phone view).
- No AI/Q&A configuration.
- No paginated (SSRS) report companion.
- No `.pbix` compilation — output is PBIP source; user opens in Desktop.

---

## 12. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| PBIP format changes across PBI Desktop versions | Target the January 2025 GA PBIR format; document required Desktop version in README |
| Excel file grows too large for reasonable Git commits | Keep to ~15–20 MB; consider `.gitattributes` LFS marker if it grows |
| Custom visuals unavailable in user's environment | Use only built-in visuals — no marketplace visuals required |
| German umlauts in TMDL/JSON encoding issues | All files UTF-8 with BOM where required by Power BI |
| Random data looks unrealistic on inspection | Seeded generation + macro-narrative + realistic name pools + sanity checks in generator |

---

## 13. Open Questions

None. All decisions have been made during brainstorming.
