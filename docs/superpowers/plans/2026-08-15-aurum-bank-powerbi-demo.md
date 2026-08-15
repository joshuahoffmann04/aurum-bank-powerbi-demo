# Aurum Bank Power BI Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-look Power BI demo report for the fictitious "Aurum Private & Commercial Bank" — 7 pages, unified design, Medallion architecture (Bronze/Silver/Gold in Power Query), Star-Schema semantic model in TMDL, ~40 DAX measures, custom theme + logo, all shipped as a git-versionable PBIP project with reproducible Excel dummy data.

**Architecture:** Excel raw data (generated deterministically via Python) → Bronze/Silver/Gold M queries embedded as TMDL partitions → Star-Schema semantic model (5 facts, 8 dims) → DAX measures organized in display folders → 7-page PBIR report with shared theme JSON. Everything hand-coded as text, opened by Power BI Desktop.

**Tech Stack:** Python 3.11+ with pandas, numpy, faker, openpyxl (data generation); Power BI Project (PBIP) format with TMDL (semantic model) and PBIR JSON (report); Power Query M (embedded in TMDL partitions); DAX (measures); custom Theme JSON; SVG (logo).

## Global Constraints

- **Frontend language:** German (all visible labels, titles, measure display names, format strings).
- **Code language:** English, PascalCase identifiers (table names, column names, M query names, DAX variables).
- **Power BI Desktop version:** requires January 2025 or later (PBIR GA format).
- **Data source:** single Excel file `data/AurumBank_RawData.xlsx`, no external sources.
- **Data determinism:** all random data generated with seeded RNG so `python src/generate_data.py` produces byte-identical Excel every run.
- **Static as-of date:** `31.12.2025` — all "current" values, KPI comparisons, and default filters anchor to this.
- **Time range:** all historical data spans `2021-01-01` to `2025-12-31` (exactly 5 years).
- **Excel size ceiling:** 20 MB (adjust volumes down if exceeded).
- **Number formatting:** German (`1.234,56 €`, `Tsd.`/`Mio.`/`Mrd.` abbreviations).
- **No custom visuals:** built-in Power BI visuals only.
- **File encoding:** UTF-8 (with BOM only for files Power BI requires it — most TMDL is UTF-8 no-BOM).
- **Color palette (exact hex, no substitution):** Primary `#1C1F26`, Secondary `#C9A961`, Accent1 `#2E5C6E`, Accent2 `#E8DCC4`, Positive `#7A9B76`, Negative `#B85450`, Neutral `#8A8578`, Canvas `#FAF7F2`.
- **Font:** Segoe UI everywhere.
- **Testing philosophy:** Python code has pytest unit tests. TMDL/M/DAX/PBIR are validated by (a) JSON/YAML syntax checks and (b) manual smoke test in Power BI Desktop at the end.
- **Commit cadence:** one commit per task minimum.

---

## File Structure Overview

```
PowerBI-Demo/
├── .gitignore
├── README.md                                        # Top-level project readme
├── requirements.txt                                 # Python deps
├── data/
│   └── AurumBank_RawData.xlsx                       # Generated Excel (checked in)
├── src/
│   ├── generate_data/
│   │   ├── __init__.py
│   │   ├── config.py                                # Seed, volumes, date range
│   │   ├── name_pools.py                            # German names, cities, industries
│   │   ├── dimensions.py                            # Customers, Branches, Employees, Products, Industries
│   │   ├── facts.py                                 # Accounts, Transactions, Loans, AuM, GL, Risk
│   │   ├── writer.py                                # Excel writer
│   │   └── __main__.py                              # Entrypoint: `python -m generate_data`
│   └── AurumBank/                                   # PBIP project
│       ├── AurumBank.pbip
│       ├── AurumBank.Report/
│       │   ├── definition.pbir
│       │   ├── definition/
│       │   │   ├── report.json
│       │   │   ├── pages/
│       │   │   │   ├── pages.json                   # Page order/index
│       │   │   │   ├── 01_Overview/page.json + visuals/*.json
│       │   │   │   ├── 02_GuV/page.json + visuals/*.json
│       │   │   │   ├── 03_Retail/page.json + visuals/*.json
│       │   │   │   ├── 04_Corporate/page.json + visuals/*.json
│       │   │   │   ├── 05_Wealth/page.json + visuals/*.json
│       │   │   │   ├── 06_Risiko/page.json + visuals/*.json
│       │   │   │   └── 07_Details/page.json + visuals/*.json
│       │   │   └── bookmarks/
│       │   │       ├── sidebar_collapsed.json
│       │   │       ├── sidebar_expanded.json
│       │   │       └── reset_filters.json
│       │   └── StaticResources/
│       │       └── SharedResources/
│       │           └── Themes/
│       │               └── AurumBank.json
│       └── AurumBank.SemanticModel/
│           ├── definition.pbism
│           └── definition/
│               ├── database.tmdl
│               ├── model.tmdl
│               ├── expressions.tmdl                 # Shared M helpers (SourcePath param)
│               ├── relationships.tmdl
│               ├── cultures/
│               │   └── de-DE.tmdl
│               └── tables/
│                   ├── DimDate.tmdl
│                   ├── DimCustomer.tmdl
│                   ├── DimBranch.tmdl
│                   ├── DimEmployee.tmdl
│                   ├── DimProduct.tmdl
│                   ├── DimSegment.tmdl
│                   ├── DimAccount.tmdl
│                   ├── DimIndustry.tmdl
│                   ├── FactGL.tmdl
│                   ├── FactTransactions.tmdl
│                   ├── FactLoanPortfolio.tmdl
│                   ├── FactAuM.tmdl
│                   ├── FactRiskMetrics.tmdl
│                   └── _Measures.tmdl
├── assets/
│   └── AurumBank_Logo.svg
├── tests/
│   ├── test_dimensions.py
│   ├── test_facts.py
│   └── test_writer.py
└── docs/
    ├── README.md                                    # Detailed user docs
    ├── data-model.md                                # Star schema + M walkthrough
    ├── measures-glossary.md                         # Every DAX measure explained
    ├── superpowers/specs/2026-08-15-aurum-bank-powerbi-demo-design.md
    └── superpowers/plans/2026-08-15-aurum-bank-powerbi-demo.md
```

---

## Task Dependency Graph

```
Task 1 (repo init, gitignore, README stub, requirements.txt)
   └─→ Task 2 (data gen: config + name pools + dimensions)
         └─→ Task 3 (data gen: facts)
               └─→ Task 4 (data gen: writer + entrypoint + Excel produced)
                     └─→ Task 5 (PBIP scaffold + theme JSON + logo SVG)
                           └─→ Task 6 (TMDL: shared expressions + Bronze M partitions for all tables)
                                 └─→ Task 7 (TMDL: DimDate + all other Dims with Silver+Gold M)
                                       └─→ Task 8 (TMDL: all Facts with Silver+Gold M)
                                             └─→ Task 9 (TMDL: relationships)
                                                   └─→ Task 10 (TMDL: DAX measures — _Measures.tmdl)
                                                         └─→ Task 11 (Report shell: report.json, pages.json, empty page files, register theme)
                                                               └─→ Task 12 (Page 1: Executive Overview)
                                                               ├─→ Task 13 (Page 2: GuV)
                                                               ├─→ Task 14 (Page 3: Retail)
                                                               ├─→ Task 15 (Page 4: Corporate)
                                                               ├─→ Task 16 (Page 5: Wealth)
                                                               ├─→ Task 17 (Page 6: Risiko)
                                                               ├─→ Task 18 (Page 7: Details / Drill-Through)
                                                                     └─→ Task 19 (Bookmarks, sidebar toggle, cross-page sync)
                                                                           └─→ Task 20 (Docs: README, data-model.md, measures-glossary.md)
                                                                                 └─→ Task 21 (Smoke test in Power BI Desktop)
```

---

## Task 1: Repo Init, .gitignore, requirements.txt, README stub

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `README.md`

**Interfaces:**
- Consumes: nothing.
- Produces: initialized project skeleton for later tasks.

- [ ] **Step 1: Create `.gitignore`**

```gitignore
# Python
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/

# Power BI
*.pbix
.pbi/
localSettings.json
*.tmp

# OS
Thumbs.db
.DS_Store

# IDE
.vscode/
.idea/
```

- [ ] **Step 2: Create `requirements.txt`**

```
pandas==2.2.2
numpy==1.26.4
openpyxl==3.1.5
Faker==26.0.0
pytest==8.3.2
```

- [ ] **Step 3: Create top-level `README.md` (stub — expanded in Task 20)**

```markdown
# Aurum Bank — Power BI Demo

Executive Power BI demo report for the fictitious Aurum Private & Commercial Bank.
Showcases Medallion architecture (Bronze/Silver/Gold), Star-Schema model, DAX measures,
and a polished multi-page report — all as a git-versionable PBIP project.

## Quick Start

```bash
# 1. Regenerate the Excel dummy data (optional, already checked in)
pip install -r requirements.txt
python -m src.generate_data

# 2. Open the Power BI project
# Open src/AurumBank/AurumBank.pbip in Power BI Desktop (January 2025+).
```

See [docs/README.md](docs/README.md) for detailed documentation.
```

- [ ] **Step 4: Init git repo and first commit**

```bash
git init
git add .gitignore requirements.txt README.md
git commit -m "chore: initial project scaffold"
```

Expected: `git status` shows clean tree.

---

## Task 2: Data Generation — Config, Name Pools, Dimensions

**Files:**
- Create: `src/generate_data/__init__.py` (empty)
- Create: `src/generate_data/config.py`
- Create: `src/generate_data/name_pools.py`
- Create: `src/generate_data/dimensions.py`
- Create: `tests/__init__.py` (empty)
- Create: `tests/test_dimensions.py`

**Interfaces:**
- Consumes: nothing (this is the foundation).
- Produces:
  - `config.SEED: int = 42`
  - `config.START_DATE: date = date(2021, 1, 1)`
  - `config.END_DATE: date = date(2025, 12, 31)`
  - `config.AS_OF_DATE: date = date(2025, 12, 31)`
  - `config.N_CUSTOMERS: int = 15_000`
  - `config.N_BRANCHES: int = 25`
  - `config.N_EMPLOYEES: int = 180`
  - `dimensions.build_customers(rng) -> pd.DataFrame` with columns `[CustomerKey, CustomerName, SegmentKey, IndustryKey, BranchKey, AgeBand, JoinDate, Region, IsActive]`
  - `dimensions.build_branches(rng) -> pd.DataFrame` with columns `[BranchKey, BranchName, City, Region, Latitude, Longitude, OpenedDate]`
  - `dimensions.build_employees(rng, branches_df) -> pd.DataFrame` with columns `[EmployeeKey, EmployeeName, Role, BranchKey, HireDate]`
  - `dimensions.build_products() -> pd.DataFrame` with columns `[ProductKey, ProductName, ProductCategory, ProductSubCategory, SegmentKey]`
  - `dimensions.build_segments() -> pd.DataFrame` with columns `[SegmentKey, SegmentName]` — 3 rows: Retail, Corporate, Wealth.
  - `dimensions.build_industries() -> pd.DataFrame` with columns `[IndustryKey, IndustryName, NACECode]` — 20 rows.
  - `dimensions.build_gl_accounts() -> pd.DataFrame` with columns `[AccountKey, AccountCode, AccountName, AccountCategory, AccountParent]` — hierarchical GL tree.
  - `dimensions.build_date_table() -> pd.DataFrame` with columns `[Date, Year, Quarter, QuarterName, Month, MonthName, MonthShort, DayOfMonth, DayOfWeek, DayNameShort, IsWeekend, YearMonth]` covering 2019-01-01 to 2027-12-31.

- [ ] **Step 1: Write `config.py`**

```python
"""Central configuration for deterministic Aurum Bank data generation."""
from datetime import date
from pathlib import Path

SEED: int = 42

START_DATE: date = date(2021, 1, 1)
END_DATE: date = date(2025, 12, 31)
AS_OF_DATE: date = date(2025, 12, 31)

DATE_TABLE_START: date = date(2019, 1, 1)
DATE_TABLE_END: date = date(2027, 12, 31)

N_CUSTOMERS: int = 15_000
N_BRANCHES: int = 25
N_EMPLOYEES: int = 180

RETAIL_SHARE: float = 0.80
CORPORATE_SHARE: float = 0.15
WEALTH_SHARE: float = 0.05

TRANSACTIONS_PER_ACCOUNT_MEAN: int = 14
ACTIVE_LOANS_TARGET: int = 1_000

OUTPUT_PATH: Path = Path(__file__).resolve().parents[2] / "data" / "AurumBank_RawData.xlsx"
```

- [ ] **Step 2: Write `name_pools.py` — German-realistic sample pools**

```python
"""Static pools of realistic German names, cities, industries used by generators."""

FIRST_NAMES_M = [
    "Alexander", "Andreas", "Benjamin", "Christian", "Daniel", "David", "Dennis",
    "Erik", "Fabian", "Felix", "Florian", "Frank", "Hans", "Jan", "Jens", "Johannes",
    "Jonas", "Julian", "Kai", "Klaus", "Lars", "Lukas", "Marc", "Marco", "Markus",
    "Martin", "Matthias", "Maximilian", "Michael", "Moritz", "Nico", "Oliver",
    "Patrick", "Paul", "Peter", "Philipp", "Rainer", "Robert", "Sebastian", "Simon",
    "Stefan", "Sven", "Thomas", "Tim", "Timo", "Tobias", "Ulrich", "Wolfgang",
]

FIRST_NAMES_F = [
    "Andrea", "Angelika", "Anja", "Anke", "Anna", "Annette", "Barbara", "Beate",
    "Birgit", "Bettina", "Carolin", "Christina", "Claudia", "Daniela", "Dorothea",
    "Elena", "Elisabeth", "Eva", "Franziska", "Gabriele", "Hannah", "Heike", "Helena",
    "Ines", "Iris", "Jana", "Julia", "Karin", "Katharina", "Kerstin", "Kristina",
    "Laura", "Lena", "Lisa", "Manuela", "Maria", "Marion", "Martina", "Melanie",
    "Michaela", "Monika", "Nadine", "Nina", "Petra", "Sabine", "Sandra", "Silke",
    "Simone", "Sophie", "Stefanie", "Susanne", "Tanja", "Ulrike", "Ursula",
]

LAST_NAMES = [
    "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner",
    "Becker", "Schulz", "Hoffmann", "Schäfer", "Koch", "Bauer", "Richter", "Klein",
    "Wolf", "Schröder", "Neumann", "Schwarz", "Zimmermann", "Braun", "Krüger",
    "Hofmann", "Hartmann", "Lange", "Schmitt", "Werner", "Schmitz", "Krause",
    "Meier", "Lehmann", "Schmid", "Schulze", "Maier", "Köhler", "Herrmann", "König",
    "Walter", "Mayer", "Huber", "Kaiser", "Fuchs", "Peters", "Lang", "Scholz",
    "Möller", "Weiß", "Jung", "Hahn", "Schubert", "Vogel", "Friedrich", "Keller",
    "Günther", "Frank", "Berger", "Winkler", "Roth", "Beck", "Lorenz", "Baumann",
]

COMPANY_ROOTS = [
    "Bavaria", "Rheinland", "Hanseatic", "Alpen", "Saar", "Meridian", "Nordwest",
    "Deutschland", "Europa", "Global", "Prime", "Vertex", "Concord", "Sirius",
    "Atlas", "Zenith", "Meridian", "Continental", "Frankfurt", "München",
]

COMPANY_SUFFIXES = [
    "Industries", "Technologies", "Solutions", "Holdings", "Systems", "Logistics",
    "Automotive", "Chemie", "Bau", "Handel", "Immobilien", "Consulting",
]

COMPANY_LEGAL_FORMS = ["GmbH", "AG", "GmbH & Co. KG", "SE", "KGaA"]

CITIES = [
    ("Berlin",       "Berlin",              52.5200, 13.4050),
    ("Hamburg",      "Hamburg",             53.5511,  9.9937),
    ("München",      "Bayern",              48.1351, 11.5820),
    ("Köln",         "Nordrhein-Westfalen", 50.9375,  6.9603),
    ("Frankfurt",    "Hessen",              50.1109,  8.6821),
    ("Stuttgart",    "Baden-Württemberg",   48.7758,  9.1829),
    ("Düsseldorf",   "Nordrhein-Westfalen", 51.2277,  6.7735),
    ("Leipzig",      "Sachsen",             51.3397, 12.3731),
    ("Dortmund",     "Nordrhein-Westfalen", 51.5136,  7.4653),
    ("Essen",        "Nordrhein-Westfalen", 51.4556,  7.0116),
    ("Bremen",       "Bremen",              53.0793,  8.8017),
    ("Dresden",      "Sachsen",             51.0504, 13.7373),
    ("Hannover",     "Niedersachsen",       52.3759,  9.7320),
    ("Nürnberg",     "Bayern",              49.4521, 11.0767),
    ("Duisburg",     "Nordrhein-Westfalen", 51.4344,  6.7623),
    ("Bochum",       "Nordrhein-Westfalen", 51.4818,  7.2162),
    ("Wuppertal",    "Nordrhein-Westfalen", 51.2562,  7.1508),
    ("Bielefeld",    "Nordrhein-Westfalen", 52.0302,  8.5325),
    ("Bonn",         "Nordrhein-Westfalen", 50.7374,  7.0982),
    ("Münster",      "Nordrhein-Westfalen", 51.9607,  7.6261),
    ("Karlsruhe",    "Baden-Württemberg",   49.0069,  8.4037),
    ("Mannheim",     "Baden-Württemberg",   49.4875,  8.4660),
    ("Augsburg",     "Bayern",              48.3705, 10.8978),
    ("Wiesbaden",    "Hessen",              50.0782,  8.2398),
    ("Kiel",         "Schleswig-Holstein",  54.3233, 10.1228),
]

INDUSTRIES = [
    ("A01", "Landwirtschaft"),
    ("B05", "Bergbau & Rohstoffe"),
    ("C10", "Nahrungsmittel"),
    ("C13", "Textil & Bekleidung"),
    ("C20", "Chemische Industrie"),
    ("C21", "Pharmazeutische Erzeugnisse"),
    ("C26", "Elektronik & Optik"),
    ("C28", "Maschinenbau"),
    ("C29", "Automobilbau"),
    ("D35", "Energieversorgung"),
    ("F41", "Bauwesen"),
    ("G46", "Großhandel"),
    ("G47", "Einzelhandel"),
    ("H49", "Verkehr & Logistik"),
    ("I55", "Hotellerie & Gastronomie"),
    ("J62", "Informationstechnologie"),
    ("K64", "Finanzdienstleistungen"),
    ("L68", "Immobilien"),
    ("M70", "Unternehmensberatung"),
    ("Q86", "Gesundheitswesen"),
]

PRODUCTS = [
    # (ProductKey, ProductName, ProductCategory, ProductSubCategory, SegmentKey)
    (1,  "Aurum Girokonto",          "Konto",    "Girokonto",         "RET"),
    (2,  "Aurum Premium Girokonto",  "Konto",    "Girokonto",         "RET"),
    (3,  "Tagesgeld Basis",          "Sparen",   "Tagesgeld",         "RET"),
    (4,  "Tagesgeld Plus",           "Sparen",   "Tagesgeld",         "RET"),
    (5,  "Sparbrief 3J",             "Sparen",   "Sparbrief",         "RET"),
    (6,  "Sparbrief 5J",             "Sparen",   "Sparbrief",         "RET"),
    (7,  "Ratenkredit",              "Kredit",   "Konsumentenkredit", "RET"),
    (8,  "Dispositionskredit",       "Kredit",   "Dispokredit",       "RET"),
    (9,  "Baufinanzierung Fest",     "Kredit",   "Baufinanzierung",   "RET"),
    (10, "Baufinanzierung Variabel", "Kredit",   "Baufinanzierung",   "RET"),
    (11, "Aurum Kreditkarte Gold",   "Karte",    "Kreditkarte",       "RET"),
    (12, "Aurum Kreditkarte Platin", "Karte",    "Kreditkarte",       "RET"),
    (13, "Firmen-Girokonto",         "Konto",    "Firmenkonto",       "COR"),
    (14, "Firmen-Tagesgeld",         "Sparen",   "Firmensparen",      "COR"),
    (15, "Betriebsmittelkredit",     "Kredit",   "Firmenkredit",      "COR"),
    (16, "Investitionskredit",       "Kredit",   "Firmenkredit",      "COR"),
    (17, "Konsortialkredit",         "Kredit",   "Konsortial",        "COR"),
    (18, "Trade Finance",            "Kredit",   "Handelsfinanz.",    "COR"),
    (19, "Zins-Swap",                "Derivat",  "Zinsderivat",       "COR"),
    (20, "FX-Termingeschäft",        "Derivat",  "FX-Derivat",        "COR"),
    (21, "Depot Standard",           "Depot",    "Wertpapierdepot",   "WEA"),
    (22, "Depot Managed",            "Depot",    "Verwaltetes Depot", "WEA"),
    (23, "Aurum Fonds Konservativ",  "Fonds",    "Mischfonds",        "WEA"),
    (24, "Aurum Fonds Ausgewogen",   "Fonds",    "Mischfonds",        "WEA"),
    (25, "Aurum Fonds Wachstum",     "Fonds",    "Aktienfonds",       "WEA"),
    (26, "Aurum Fonds Nachhaltig",   "Fonds",    "ESG-Fonds",         "WEA"),
    (27, "Vermögensverwaltung",      "Beratung", "Vermögensverw.",    "WEA"),
    (28, "Family Office Service",    "Beratung", "Family Office",     "WEA"),
]

# Simplified GL account tree
GL_ACCOUNTS = [
    # (AccountKey, AccountCode, AccountName, AccountCategory, AccountParent)
    (100, "1000", "Bilanzsumme",              "BS_Total",   None),
    (110, "1100", "Forderungen an Kunden",    "BS_Assets",  "1000"),
    (111, "1110", "Retail-Kredite",           "BS_Assets",  "1100"),
    (112, "1120", "Firmenkredite",            "BS_Assets",  "1100"),
    (113, "1130", "Baufinanzierungen",        "BS_Assets",  "1100"),
    (120, "1200", "Wertpapierbestand",        "BS_Assets",  "1000"),
    (130, "1300", "Barreserve",               "BS_Assets",  "1000"),
    (200, "2000", "Verbindlichkeiten Kunden", "BS_Liab",    "1000"),
    (210, "2100", "Kundeneinlagen",           "BS_Liab",    "2000"),
    (220, "2200", "Termingelder",             "BS_Liab",    "2000"),
    (300, "3000", "Eigenkapital",             "BS_Equity",  "1000"),
    (400, "4000", "Zinserträge",              "Interest Income", None),
    (401, "4100", "Zinsaufwendungen",         "Interest Expense", None),
    (500, "5000", "Provisionserträge",        "Commission Income", None),
    (501, "5100", "Provisionsaufwendungen",   "Commission Expense", None),
    (600, "6000", "Verwaltungsaufwand",       "OpEx",       None),
    (601, "6100", "Personalaufwand",          "OpEx",       "6000"),
    (602, "6200", "Sachaufwand",              "OpEx",       "6000"),
    (603, "6300", "IT-Aufwand",               "OpEx",       "6000"),
    (700, "7000", "Risikovorsorge",           "Risk",       None),
]
```

- [ ] **Step 3: Write `dimensions.py`**

```python
"""Deterministic dimension-table generators for Aurum Bank."""
from __future__ import annotations
from datetime import date, timedelta
import numpy as np
import pandas as pd

from . import config
from .name_pools import (
    FIRST_NAMES_M, FIRST_NAMES_F, LAST_NAMES,
    COMPANY_ROOTS, COMPANY_SUFFIXES, COMPANY_LEGAL_FORMS,
    CITIES, INDUSTRIES, PRODUCTS, GL_ACCOUNTS,
)


def build_segments() -> pd.DataFrame:
    return pd.DataFrame({
        "SegmentKey": ["RET", "COR", "WEA"],
        "SegmentName": ["Retail", "Corporate", "Wealth"],
    })


def build_industries() -> pd.DataFrame:
    return pd.DataFrame({
        "IndustryKey": [i + 1 for i in range(len(INDUSTRIES))],
        "NACECode": [code for code, _ in INDUSTRIES],
        "IndustryName": [name for _, name in INDUSTRIES],
    })


def build_products() -> pd.DataFrame:
    return pd.DataFrame(PRODUCTS, columns=[
        "ProductKey", "ProductName", "ProductCategory",
        "ProductSubCategory", "SegmentKey",
    ])


def build_gl_accounts() -> pd.DataFrame:
    return pd.DataFrame(GL_ACCOUNTS, columns=[
        "AccountKey", "AccountCode", "AccountName", "AccountCategory", "AccountParent",
    ])


def build_branches(rng: np.random.Generator) -> pd.DataFrame:
    n = min(config.N_BRANCHES, len(CITIES))
    picks = CITIES[:n]
    opened = [config.START_DATE - timedelta(days=int(rng.integers(500, 5000))) for _ in range(n)]
    return pd.DataFrame({
        "BranchKey": list(range(1, n + 1)),
        "BranchName": [f"Filiale {city}" for city, *_ in picks],
        "City": [city for city, *_ in picks],
        "Region": [region for _, region, *_ in picks],
        "Latitude": [lat for *_, lat, _ in picks],
        "Longitude": [lon for *_, _, lon in picks],
        "OpenedDate": opened,
    })


def build_employees(rng: np.random.Generator, branches: pd.DataFrame) -> pd.DataFrame:
    n = config.N_EMPLOYEES
    roles = rng.choice(
        ["Kundenberater", "Firmenkundenberater", "Vermögensberater", "Filialleiter"],
        size=n, p=[0.55, 0.20, 0.15, 0.10],
    )
    is_female = rng.random(n) < 0.5
    firsts = [rng.choice(FIRST_NAMES_F if f else FIRST_NAMES_M) for f in is_female]
    lasts = rng.choice(LAST_NAMES, size=n)
    branch_keys = rng.choice(branches["BranchKey"].values, size=n)
    hire_dates = [
        config.START_DATE - timedelta(days=int(rng.integers(30, 4000)))
        for _ in range(n)
    ]
    return pd.DataFrame({
        "EmployeeKey": list(range(1, n + 1)),
        "EmployeeName": [f"{f} {l}" for f, l in zip(firsts, lasts)],
        "Role": roles,
        "BranchKey": branch_keys,
        "HireDate": hire_dates,
    })


def _generate_customer_name(rng: np.random.Generator, is_corporate: bool) -> str:
    if is_corporate:
        root = rng.choice(COMPANY_ROOTS)
        suffix = rng.choice(COMPANY_SUFFIXES)
        legal = rng.choice(COMPANY_LEGAL_FORMS)
        return f"{root} {suffix} {legal}"
    is_female = rng.random() < 0.5
    first = rng.choice(FIRST_NAMES_F if is_female else FIRST_NAMES_M)
    last = rng.choice(LAST_NAMES)
    return f"{first} {last}"


def build_customers(rng: np.random.Generator,
                    branches: pd.DataFrame,
                    industries: pd.DataFrame) -> pd.DataFrame:
    n = config.N_CUSTOMERS
    n_ret = int(n * config.RETAIL_SHARE)
    n_cor = int(n * config.CORPORATE_SHARE)
    n_wea = n - n_ret - n_cor
    segments = np.array(["RET"] * n_ret + ["COR"] * n_cor + ["WEA"] * n_wea)
    rng.shuffle(segments)

    names = [_generate_customer_name(rng, seg == "COR") for seg in segments]
    industry_keys = np.where(
        segments == "COR",
        rng.choice(industries["IndustryKey"].values, size=n),
        0,
    )
    branch_keys = rng.choice(branches["BranchKey"].values, size=n)

    age_bands_ret = rng.choice(
        ["18-30", "31-45", "46-60", "60+"], size=n, p=[0.20, 0.35, 0.30, 0.15],
    )
    age_bands = np.where(segments == "COR", "n/a", age_bands_ret)

    join_offset_days = rng.integers(0, (config.END_DATE - config.START_DATE).days, size=n)
    join_dates = [config.START_DATE + timedelta(days=int(d)) for d in join_offset_days]

    regions = branches.set_index("BranchKey")["Region"].to_dict()
    region_col = [regions[bk] for bk in branch_keys]

    is_active = rng.random(n) < 0.94

    return pd.DataFrame({
        "CustomerKey": list(range(1, n + 1)),
        "CustomerName": names,
        "SegmentKey": segments,
        "IndustryKey": industry_keys,
        "BranchKey": branch_keys,
        "AgeBand": age_bands,
        "JoinDate": join_dates,
        "Region": region_col,
        "IsActive": is_active,
    })


def build_date_table() -> pd.DataFrame:
    start = config.DATE_TABLE_START
    end = config.DATE_TABLE_END
    days = pd.date_range(start, end, freq="D")
    df = pd.DataFrame({"Date": days})
    df["Year"] = df["Date"].dt.year
    df["Quarter"] = df["Date"].dt.quarter
    df["QuarterName"] = "Q" + df["Quarter"].astype(str)
    df["Month"] = df["Date"].dt.month
    month_names_de = {
        1: "Januar", 2: "Februar", 3: "März", 4: "April", 5: "Mai", 6: "Juni",
        7: "Juli", 8: "August", 9: "September", 10: "Oktober", 11: "November", 12: "Dezember",
    }
    month_short_de = {
        1: "Jan", 2: "Feb", 3: "Mär", 4: "Apr", 5: "Mai", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Dez",
    }
    df["MonthName"] = df["Month"].map(month_names_de)
    df["MonthShort"] = df["Month"].map(month_short_de)
    df["DayOfMonth"] = df["Date"].dt.day
    df["DayOfWeek"] = df["Date"].dt.dayofweek + 1
    day_short_de = {1: "Mo", 2: "Di", 3: "Mi", 4: "Do", 5: "Fr", 6: "Sa", 7: "So"}
    df["DayNameShort"] = df["DayOfWeek"].map(day_short_de)
    df["IsWeekend"] = df["DayOfWeek"].isin([6, 7])
    df["YearMonth"] = df["Date"].dt.strftime("%Y-%m")
    return df
```

- [ ] **Step 4: Write `tests/test_dimensions.py`**

```python
"""Tests: dimension generators are deterministic and shape-correct."""
import numpy as np
import pytest
from src.generate_data import config, dimensions


@pytest.fixture
def rng():
    return np.random.default_rng(config.SEED)


def test_segments_has_three_rows():
    df = dimensions.build_segments()
    assert len(df) == 3
    assert set(df["SegmentKey"]) == {"RET", "COR", "WEA"}


def test_industries_has_twenty_rows():
    df = dimensions.build_industries()
    assert len(df) == 20
    assert df["IndustryKey"].is_unique


def test_products_has_expected_segments():
    df = dimensions.build_products()
    assert set(df["SegmentKey"]) == {"RET", "COR", "WEA"}
    assert df["ProductKey"].is_unique


def test_branches_shape(rng):
    df = dimensions.build_branches(rng)
    assert len(df) == config.N_BRANCHES
    assert df["BranchKey"].is_unique
    assert df["Latitude"].between(45, 56).all()


def test_employees_shape(rng):
    branches = dimensions.build_branches(rng)
    employees = dimensions.build_employees(rng, branches)
    assert len(employees) == config.N_EMPLOYEES
    assert employees["BranchKey"].isin(branches["BranchKey"]).all()


def test_customers_deterministic():
    rng1 = np.random.default_rng(config.SEED)
    branches = dimensions.build_branches(rng1)
    industries = dimensions.build_industries()
    df1 = dimensions.build_customers(rng1, branches, industries)

    rng2 = np.random.default_rng(config.SEED)
    branches2 = dimensions.build_branches(rng2)
    df2 = dimensions.build_customers(rng2, branches2, industries)

    assert df1.equals(df2)


def test_customers_shape(rng):
    branches = dimensions.build_branches(rng)
    industries = dimensions.build_industries()
    customers = dimensions.build_customers(rng, branches, industries)
    assert len(customers) == config.N_CUSTOMERS
    assert customers["CustomerKey"].is_unique
    assert set(customers["SegmentKey"]).issubset({"RET", "COR", "WEA"})


def test_date_table_covers_full_range():
    df = dimensions.build_date_table()
    assert df["Date"].min().date() == config.DATE_TABLE_START
    assert df["Date"].max().date() == config.DATE_TABLE_END
    assert df["MonthName"].iloc[0] == "Januar"
```

- [ ] **Step 5: Run tests, verify all pass**

Run: `cd c:/Users/joshu/OneDrive/Projekte/PowerBI-Demo && pytest tests/test_dimensions.py -v`
Expected: 8 passed.

- [ ] **Step 6: Commit**

```bash
git add src/generate_data/ tests/
git commit -m "feat(data): add config, name pools, and dimension generators with tests"
```

---

## Task 3: Data Generation — Facts (Transactions, Loans, AuM, GL, Risk)

**Files:**
- Create: `src/generate_data/facts.py`
- Create: `tests/test_facts.py`

**Interfaces:**
- Consumes: everything from `dimensions.py` (customers, branches, employees, products, gl_accounts).
- Produces:
  - `facts.build_accounts(rng, customers) -> pd.DataFrame` `[AccountKey, CustomerKey, ProductKey, OpenedDate, IsActive, InitialBalance]`
  - `facts.build_transactions(rng, accounts, products) -> pd.DataFrame` `[TransactionKey, Date, AccountKey, CustomerKey, ProductKey, BranchKey, Amount, TransactionType, Channel]`
  - `facts.build_loan_portfolio(rng, customers, products) -> pd.DataFrame` `[LoanKey, SnapshotDate, CustomerKey, ProductKey, OriginalAmount, OutstandingAmount, InterestRate, MaturityDate, RatingGrade, IsNonPerforming]`
  - `facts.build_aum_snapshots(rng, customers) -> pd.DataFrame` `[SnapshotDate, CustomerKey, EmployeeKey, AuMAmount, AssetClass, NetInflow]`
  - `facts.build_general_ledger(rng, gl_accounts) -> pd.DataFrame` `[SnapshotDate, AccountKey, Amount]`
  - `facts.build_risk_metrics() -> pd.DataFrame` `[SnapshotDate, CET1Ratio, LCR, NSFR, RWA]` — monthly.

- [ ] **Step 1: Write `facts.py`**

```python
"""Deterministic fact-table generators — reflect the baked-in macro narrative:
- 2021: post-Covid recovery, ultra-low rates, strong loan growth
- Q2/2022+: ECB rate turn → net interest income rises
- Q3/2023: credit stress peak → NPL uptick concentrated in corporate mid-market
- 2024–2025: normalization, AuM recovers, healthy CET1
"""
from __future__ import annotations
from datetime import date, timedelta
import numpy as np
import pandas as pd

from . import config

MONTHS = pd.date_range(config.START_DATE, config.END_DATE, freq="MS").to_list()
MONTH_ENDS = pd.date_range(config.START_DATE, config.END_DATE, freq="ME").to_list()


def _macro_rate_curve() -> dict[pd.Timestamp, float]:
    """ECB-like short rate: 0.00% until 2022-06, ramps to 4.00% by 2023-09, holds, eases to 3.00% by 2025-12."""
    curve = {}
    for m in MONTHS:
        if m < pd.Timestamp("2022-07-01"):
            r = 0.0
        elif m < pd.Timestamp("2023-10-01"):
            months_in = (m.year - 2022) * 12 + (m.month - 7)
            r = min(0.04, months_in * 0.04 / 15)
        elif m < pd.Timestamp("2024-07-01"):
            r = 0.04
        else:
            months_in = (m.year - 2024) * 12 + (m.month - 7)
            r = max(0.03, 0.04 - months_in * 0.01 / 18)
        curve[m] = r
    return curve


RATE_CURVE = _macro_rate_curve()


def build_accounts(rng: np.random.Generator, customers: pd.DataFrame,
                   products: pd.DataFrame) -> pd.DataFrame:
    prod_by_seg = {
        seg: products[products["SegmentKey"] == seg]["ProductKey"].tolist()
        for seg in ["RET", "COR", "WEA"]
    }
    rows = []
    account_key = 1
    for _, cust in customers.iterrows():
        segment = cust["SegmentKey"]
        candidate_products = prod_by_seg[segment]
        n_accounts = int(rng.integers(1, 5)) if segment == "RET" else int(rng.integers(2, 8))
        chosen_products = rng.choice(candidate_products,
                                     size=min(n_accounts, len(candidate_products)),
                                     replace=False)
        for pk in chosen_products:
            opened_offset = rng.integers(0, max(1, (config.END_DATE - cust["JoinDate"]).days))
            opened = cust["JoinDate"] + timedelta(days=int(opened_offset))
            base = {"RET": 3000, "COR": 250_000, "WEA": 150_000}[segment]
            initial = float(rng.lognormal(mean=np.log(base), sigma=0.9))
            rows.append({
                "AccountKey": account_key,
                "CustomerKey": cust["CustomerKey"],
                "ProductKey": int(pk),
                "OpenedDate": opened,
                "IsActive": bool(rng.random() < 0.95),
                "InitialBalance": round(initial, 2),
            })
            account_key += 1
    return pd.DataFrame(rows)


def build_transactions(rng: np.random.Generator, accounts: pd.DataFrame,
                       products: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    prod_lookup = products.set_index("ProductKey")
    cust_lookup = customers.set_index("CustomerKey")
    total_days = (config.END_DATE - config.START_DATE).days
    channels = np.array(["Online", "App", "Filiale", "Automat", "Telefon"])
    channel_p = np.array([0.35, 0.30, 0.20, 0.12, 0.03])
    types = np.array(["Einzahlung", "Auszahlung", "Überweisung", "Lastschrift", "Kartenzahlung", "Zinsgutschrift"])
    type_p = np.array([0.10, 0.15, 0.30, 0.20, 0.20, 0.05])

    rows = []
    tk = 1
    for _, acct in accounts.iterrows():
        if not acct["IsActive"]:
            continue
        segment = cust_lookup.loc[acct["CustomerKey"], "SegmentKey"]
        product_cat = prod_lookup.loc[acct["ProductKey"], "ProductCategory"]
        if product_cat not in ("Konto", "Karte", "Sparen"):
            continue
        n_tx = int(rng.poisson(config.TRANSACTIONS_PER_ACCOUNT_MEAN))
        for _ in range(n_tx):
            day_offset = int(rng.integers(0, total_days))
            tx_date = config.START_DATE + timedelta(days=day_offset)
            if tx_date < acct["OpenedDate"]:
                continue
            base_amount = {"RET": 120, "COR": 8_000, "WEA": 2_500}[segment]
            amount = float(rng.lognormal(mean=np.log(base_amount), sigma=1.1))
            tx_type = str(rng.choice(types, p=type_p))
            if tx_type in ("Auszahlung", "Überweisung", "Lastschrift", "Kartenzahlung"):
                amount = -amount
            rows.append({
                "TransactionKey": tk,
                "Date": tx_date,
                "AccountKey": acct["AccountKey"],
                "CustomerKey": acct["CustomerKey"],
                "ProductKey": acct["ProductKey"],
                "BranchKey": int(cust_lookup.loc[acct["CustomerKey"], "BranchKey"]),
                "Amount": round(amount, 2),
                "TransactionType": tx_type,
                "Channel": str(rng.choice(channels, p=channel_p)),
            })
            tk += 1
    return pd.DataFrame(rows).sort_values("Date").reset_index(drop=True)


def build_loan_portfolio(rng: np.random.Generator, customers: pd.DataFrame,
                         products: pd.DataFrame) -> pd.DataFrame:
    loan_products = products[products["ProductCategory"] == "Kredit"]["ProductKey"].tolist()
    ratings = np.array(["AAA", "AA", "A", "BBB", "BB", "B", "CCC"])
    rating_p = np.array([0.05, 0.15, 0.30, 0.30, 0.12, 0.06, 0.02])

    loans = []
    target = config.ACTIVE_LOANS_TARGET
    borrowers = customers.sample(n=target, random_state=int(rng.integers(0, 1_000_000)))
    for i, (_, cust) in enumerate(borrowers.iterrows(), start=1):
        pk = int(rng.choice(loan_products))
        original = float(rng.lognormal(
            mean=np.log(50_000 if cust["SegmentKey"] == "RET" else 2_000_000),
            sigma=0.9,
        ))
        original = round(original, 2)
        rate = float(0.02 + rng.random() * 0.05)
        maturity_years = int(rng.integers(2, 15))
        origination = config.START_DATE + timedelta(days=int(rng.integers(-500, 1200)))
        maturity = origination + timedelta(days=365 * maturity_years)
        rating = str(rng.choice(ratings, p=rating_p))
        loans.append({
            "LoanKey": i,
            "CustomerKey": cust["CustomerKey"],
            "ProductKey": pk,
            "OriginationDate": origination,
            "MaturityDate": maturity,
            "OriginalAmount": original,
            "InterestRate": rate,
            "RatingGrade": rating,
            "SegmentKey": cust["SegmentKey"],
        })
    loans_df = pd.DataFrame(loans)

    snapshots = []
    for snap_end in MONTH_ENDS:
        for _, loan in loans_df.iterrows():
            orig = pd.Timestamp(loan["OriginationDate"])
            mat = pd.Timestamp(loan["MaturityDate"])
            if snap_end < orig or snap_end > mat:
                continue
            total_days = (mat - orig).days
            elapsed = (snap_end - orig).days
            frac_repaid = max(0.0, min(1.0, elapsed / total_days))
            outstanding = loan["OriginalAmount"] * (1 - frac_repaid * 0.9)
            stress = 1.0 if snap_end < pd.Timestamp("2023-07-01") else (
                2.5 if snap_end < pd.Timestamp("2024-04-01") else 1.4
            )
            base_pd = {"AAA": 0.0005, "AA": 0.001, "A": 0.003, "BBB": 0.008,
                       "BB": 0.02, "B": 0.05, "CCC": 0.12}[loan["RatingGrade"]]
            if loan["SegmentKey"] == "COR":
                base_pd *= 1.4
            is_npl = bool(rng.random() < base_pd * stress)
            snapshots.append({
                "LoanKey": loan["LoanKey"],
                "SnapshotDate": snap_end.date(),
                "CustomerKey": loan["CustomerKey"],
                "ProductKey": loan["ProductKey"],
                "SegmentKey": loan["SegmentKey"],
                "OriginalAmount": loan["OriginalAmount"],
                "OutstandingAmount": round(outstanding, 2),
                "InterestRate": loan["InterestRate"],
                "MaturityDate": loan["MaturityDate"],
                "RatingGrade": loan["RatingGrade"],
                "IsNonPerforming": is_npl,
            })
    return pd.DataFrame(snapshots)


def build_aum_snapshots(rng: np.random.Generator, customers: pd.DataFrame,
                        employees: pd.DataFrame) -> pd.DataFrame:
    wealth_custs = customers[customers["SegmentKey"] == "WEA"]
    wealth_advisors = employees[employees["Role"] == "Vermögensberater"]["EmployeeKey"].tolist()
    if not wealth_advisors:
        wealth_advisors = employees["EmployeeKey"].tolist()

    asset_classes = np.array(["Aktien", "Anleihen", "Fonds", "Cash", "Alternativ"])
    class_p = np.array([0.35, 0.30, 0.20, 0.10, 0.05])

    rows = []
    for _, cust in wealth_custs.iterrows():
        base = float(rng.lognormal(mean=np.log(750_000), sigma=0.9))
        advisor = int(rng.choice(wealth_advisors))
        cls = str(rng.choice(asset_classes, p=class_p))
        for snap_end in MONTH_ENDS:
            market_factor = 1.0
            if snap_end < pd.Timestamp("2022-07-01"):
                market_factor = 1.0 - 0.10 * (snap_end.month + (snap_end.year - 2022) * 12) / 24
            elif snap_end < pd.Timestamp("2023-01-01"):
                market_factor = 0.85
            elif snap_end < pd.Timestamp("2024-01-01"):
                market_factor = 0.95
            elif snap_end < pd.Timestamp("2025-01-01"):
                market_factor = 1.08
            else:
                market_factor = 1.15
            noise = 1.0 + float(rng.normal(0, 0.02))
            amount = base * market_factor * noise
            inflow = float(rng.normal(0, base * 0.01))
            rows.append({
                "SnapshotDate": snap_end.date(),
                "CustomerKey": cust["CustomerKey"],
                "EmployeeKey": advisor,
                "AuMAmount": round(amount, 2),
                "AssetClass": cls,
                "NetInflow": round(inflow, 2),
            })
    return pd.DataFrame(rows)


def build_general_ledger(rng: np.random.Generator, gl_accounts: pd.DataFrame) -> pd.DataFrame:
    rows = []
    baselines = {
        "1000": 45_000_000_000,
        "1100": 28_000_000_000,
        "1110":  8_000_000_000,
        "1120": 14_000_000_000,
        "1130":  6_000_000_000,
        "1200":  8_000_000_000,
        "1300":  4_000_000_000,
        "2000": 40_000_000_000,
        "2100": 30_000_000_000,
        "2200": 10_000_000_000,
        "3000":  4_000_000_000,
        "4000":  95_000_000,
        "4100":  35_000_000,
        "5000":  40_000_000,
        "5100":   8_000_000,
        "6000":  55_000_000,
        "6100":  32_000_000,
        "6200":  15_000_000,
        "6300":   8_000_000,
        "7000":  12_000_000,
    }
    for snap_end in MONTH_ENDS:
        rate = RATE_CURVE[pd.Timestamp(snap_end.year, snap_end.month, 1)]
        for _, acc in gl_accounts.iterrows():
            base = baselines.get(acc["AccountCode"], 1_000_000)
            factor = 1.0
            if acc["AccountCategory"] == "Interest Income":
                factor = 0.6 + rate * 20
            elif acc["AccountCategory"] == "Interest Expense":
                factor = 0.4 + rate * 15
            elif acc["AccountCategory"] == "Risk":
                if pd.Timestamp("2023-07-01") <= snap_end < pd.Timestamp("2024-04-01"):
                    factor = 2.2
            elif acc["AccountCategory"].startswith("BS_"):
                growth = 1.0 + 0.01 * ((snap_end.year - 2021) + snap_end.month / 12)
                factor = growth
            noise = 1.0 + float(rng.normal(0, 0.015))
            amount = base * factor * noise
            rows.append({
                "SnapshotDate": snap_end.date(),
                "AccountKey": acc["AccountKey"],
                "Amount": round(amount, 2),
            })
    return pd.DataFrame(rows)


def build_risk_metrics(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for snap_end in MONTH_ENDS:
        stress = 1.0
        if pd.Timestamp("2023-07-01") <= snap_end < pd.Timestamp("2024-04-01"):
            stress = 0.94
        cet1 = 0.155 * stress + float(rng.normal(0, 0.003))
        lcr = 1.45 * stress + float(rng.normal(0, 0.05))
        nsfr = 1.20 * stress + float(rng.normal(0, 0.03))
        rwa = 28_000_000_000 * (1.0 + 0.008 * (snap_end.year - 2021)) + float(rng.normal(0, 200_000_000))
        rows.append({
            "SnapshotDate": snap_end.date(),
            "CET1Ratio": round(cet1, 4),
            "LCR": round(lcr, 4),
            "NSFR": round(nsfr, 4),
            "RWA": round(rwa, 2),
        })
    return pd.DataFrame(rows)
```

- [ ] **Step 2: Write `tests/test_facts.py`**

```python
"""Tests: fact generators are deterministic, respect date ranges, and reflect macro narrative."""
import numpy as np
import pandas as pd
import pytest
from src.generate_data import config, dimensions, facts


@pytest.fixture(scope="module")
def dims():
    rng = np.random.default_rng(config.SEED)
    branches = dimensions.build_branches(rng)
    industries = dimensions.build_industries()
    customers = dimensions.build_customers(rng, branches, industries)
    products = dimensions.build_products()
    employees = dimensions.build_employees(rng, branches)
    gl = dimensions.build_gl_accounts()
    return dict(rng=rng, branches=branches, industries=industries,
                customers=customers, products=products, employees=employees, gl=gl)


def test_accounts_shape(dims):
    accts = facts.build_accounts(dims["rng"], dims["customers"], dims["products"])
    assert accts["AccountKey"].is_unique
    assert accts["CustomerKey"].isin(dims["customers"]["CustomerKey"]).all()
    assert len(accts) > 15_000


def test_transactions_within_date_range(dims):
    rng = np.random.default_rng(config.SEED + 1)
    accts = facts.build_accounts(rng, dims["customers"], dims["products"])
    tx = facts.build_transactions(rng, accts, dims["products"], dims["customers"])
    assert tx["Date"].min() >= pd.Timestamp(config.START_DATE)
    assert tx["Date"].max() <= pd.Timestamp(config.END_DATE)


def test_loan_snapshots_present(dims):
    rng = np.random.default_rng(config.SEED + 2)
    loans = facts.build_loan_portfolio(rng, dims["customers"], dims["products"])
    assert len(loans) > 10_000
    assert loans["OutstandingAmount"].between(0, loans["OriginalAmount"].max()).all()


def test_npl_higher_in_stress_window(dims):
    rng = np.random.default_rng(config.SEED + 3)
    loans = facts.build_loan_portfolio(rng, dims["customers"], dims["products"])
    loans["SnapshotDate"] = pd.to_datetime(loans["SnapshotDate"])
    stress = loans[(loans["SnapshotDate"] >= "2023-07-01") &
                   (loans["SnapshotDate"] < "2024-04-01")]
    calm = loans[loans["SnapshotDate"] < "2023-07-01"]
    assert stress["IsNonPerforming"].mean() > calm["IsNonPerforming"].mean()


def test_gl_covers_all_months(dims):
    rng = np.random.default_rng(config.SEED + 4)
    gl = facts.build_general_ledger(rng, dims["gl"])
    n_months = 5 * 12
    assert gl["SnapshotDate"].nunique() == n_months


def test_risk_metrics_reasonable_bounds(dims):
    rng = np.random.default_rng(config.SEED + 5)
    risk = facts.build_risk_metrics(rng)
    assert risk["CET1Ratio"].between(0.10, 0.20).all()
    assert risk["LCR"].between(1.0, 2.0).all()
```

- [ ] **Step 3: Run tests**

Run: `pytest tests/test_facts.py -v`
Expected: 6 passed. (May take 30-60 seconds due to transaction generation volume.)

- [ ] **Step 4: Commit**

```bash
git add src/generate_data/facts.py tests/test_facts.py
git commit -m "feat(data): add fact generators with macro-narrative embedded"
```

---

## Task 4: Data Generation — Excel Writer & Entrypoint

**Files:**
- Create: `src/generate_data/writer.py`
- Create: `src/generate_data/__main__.py`
- Create: `tests/test_writer.py`
- Verify (produced): `data/AurumBank_RawData.xlsx`

**Interfaces:**
- Consumes: all dimension & fact builders.
- Produces:
  - `writer.write_excel(sheets: dict[str, pd.DataFrame], path: Path) -> None` — writes multi-sheet xlsx with autosize columns and consistent number formats.
  - `__main__` runnable via `python -m src.generate_data`.

- [ ] **Step 1: Write `writer.py`**

```python
"""Excel writer for Aurum Bank raw data."""
from __future__ import annotations
from pathlib import Path
import pandas as pd


SHEET_ORDER = [
    "Segments", "Industries", "Products", "GLAccounts", "Branches", "Employees",
    "Customers", "Accounts", "Transactions", "LoanPortfolio", "AuMSnapshots",
    "GeneralLedger", "RiskMetrics",
]


def write_excel(sheets: dict[str, pd.DataFrame], path: Path) -> None:
    """Write all sheets to a single xlsx file using openpyxl; keep it plain (no styles)
    so Power Query has an easy time parsing.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = {name: sheets[name] for name in SHEET_ORDER if name in sheets}
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        for name, df in ordered.items():
            df.to_excel(w, sheet_name=name, index=False)
```

- [ ] **Step 2: Write `__main__.py`**

```python
"""Entrypoint: `python -m src.generate_data` — regenerates the raw Excel."""
from __future__ import annotations
import time
import numpy as np

from . import config, dimensions, facts, writer


def main() -> None:
    print(f"[generate_data] Seed: {config.SEED}")
    print(f"[generate_data] Output: {config.OUTPUT_PATH}")
    t0 = time.time()

    rng = np.random.default_rng(config.SEED)

    print("[generate_data] Building dimensions...")
    segments = dimensions.build_segments()
    industries = dimensions.build_industries()
    products = dimensions.build_products()
    gl_accounts = dimensions.build_gl_accounts()
    branches = dimensions.build_branches(rng)
    employees = dimensions.build_employees(rng, branches)
    customers = dimensions.build_customers(rng, branches, industries)

    print("[generate_data] Building facts...")
    accounts = facts.build_accounts(rng, customers, products)
    transactions = facts.build_transactions(rng, accounts, products, customers)
    loans = facts.build_loan_portfolio(rng, customers, products)
    aum = facts.build_aum_snapshots(rng, customers, employees)
    gl = facts.build_general_ledger(rng, gl_accounts)
    risk = facts.build_risk_metrics(rng)

    sheets = {
        "Segments": segments,
        "Industries": industries,
        "Products": products,
        "GLAccounts": gl_accounts,
        "Branches": branches,
        "Employees": employees,
        "Customers": customers,
        "Accounts": accounts,
        "Transactions": transactions,
        "LoanPortfolio": loans,
        "AuMSnapshots": aum,
        "GeneralLedger": gl,
        "RiskMetrics": risk,
    }

    print("[generate_data] Row counts:")
    for name, df in sheets.items():
        print(f"  {name:>16}: {len(df):>10,}")

    print("[generate_data] Writing Excel...")
    writer.write_excel(sheets, config.OUTPUT_PATH)

    print(f"[generate_data] Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Write `tests/test_writer.py`**

```python
"""Test: writer produces a valid multi-sheet xlsx."""
from pathlib import Path
import pandas as pd
from src.generate_data import writer


def test_write_and_read_roundtrip(tmp_path: Path):
    sheets = {
        "Segments": pd.DataFrame({"SegmentKey": ["RET"], "SegmentName": ["Retail"]}),
        "Industries": pd.DataFrame({"IndustryKey": [1], "IndustryName": ["Test"]}),
    }
    out = tmp_path / "test.xlsx"
    writer.write_excel(sheets, out)
    assert out.exists()
    back = pd.read_excel(out, sheet_name="Segments")
    assert back["SegmentKey"].iloc[0] == "RET"
```

- [ ] **Step 4: Run writer test**

Run: `pytest tests/test_writer.py -v`
Expected: 1 passed.

- [ ] **Step 5: Generate the actual Excel**

Run: `python -m src.generate_data`
Expected output ends with `[generate_data] Done in <N>s` and `data/AurumBank_RawData.xlsx` exists (~15-20 MB).

- [ ] **Step 6: Sanity-inspect Excel size**

Run: `ls -lh data/AurumBank_RawData.xlsx`
Expected: 5-25 MB. If >25 MB, halve `TRANSACTIONS_PER_ACCOUNT_MEAN` in `config.py` and re-run.

- [ ] **Step 7: Commit**

```bash
git add src/generate_data/writer.py src/generate_data/__main__.py tests/test_writer.py data/AurumBank_RawData.xlsx
git commit -m "feat(data): add Excel writer, entrypoint, and generated raw data"
```

---

## Task 5: PBIP Scaffold + Theme JSON + Logo SVG

**Files:**
- Create: `src/AurumBank/AurumBank.pbip`
- Create: `src/AurumBank/AurumBank.Report/definition.pbir`
- Create: `src/AurumBank/AurumBank.Report/definition/report.json`
- Create: `src/AurumBank/AurumBank.Report/StaticResources/SharedResources/Themes/AurumBank.json`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition.pbism`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/database.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/model.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/cultures/de-DE.tmdl`
- Create: `assets/AurumBank_Logo.svg`

**Interfaces:**
- Consumes: Excel from Task 4.
- Produces:
  - Valid PBIP entry files that Power BI Desktop recognizes.
  - Theme JSON registered as the report's active theme.
  - Logo SVG usable as image asset.
  - Empty semantic model shell (tables added in later tasks).

- [ ] **Step 1: Create `src/AurumBank/AurumBank.pbip`**

```json
{
  "version": "1.0",
  "artifacts": [
    {
      "report": {
        "path": "AurumBank.Report"
      }
    }
  ],
  "settings": {
    "enableAutoRecovery": true
  }
}
```

- [ ] **Step 2: Create `src/AurumBank/AurumBank.Report/definition.pbir`**

```json
{
  "version": "1.0",
  "datasetReference": {
    "byPath": {
      "path": "../AurumBank.SemanticModel"
    },
    "byConnection": null
  }
}
```

- [ ] **Step 3: Create `src/AurumBank/AurumBank.SemanticModel/definition.pbism`**

```json
{
  "version": "1.0",
  "settings": {}
}
```

- [ ] **Step 4: Create `src/AurumBank/AurumBank.SemanticModel/definition/database.tmdl`**

```tmdl
database

compatibilityLevel: 1567
```

- [ ] **Step 5: Create `src/AurumBank/AurumBank.SemanticModel/definition/model.tmdl`**

```tmdl
model Model
	culture: de-DE
	defaultPowerBIDataSourceVersion: powerBI_V3
	sourceQueryCulture: de-DE
	dataAccessOptions
		legacyRedirects
		returnErrorValuesAsNull

annotation PBI_QueryOrder = ["_Parameters","bronze_Segments","bronze_Industries","bronze_Products","bronze_GLAccounts","bronze_Branches","bronze_Employees","bronze_Customers","bronze_Accounts","bronze_Transactions","bronze_LoanPortfolio","bronze_AuMSnapshots","bronze_GeneralLedger","bronze_RiskMetrics","silver_Segments","silver_Industries","silver_Products","silver_GLAccounts","silver_Branches","silver_Employees","silver_Customers","silver_Accounts","silver_Transactions","silver_LoanPortfolio","silver_AuMSnapshots","silver_GeneralLedger","silver_RiskMetrics","DimDate","DimSegment","DimIndustry","DimProduct","DimAccount","DimBranch","DimEmployee","DimCustomer","FactGL","FactTransactions","FactLoanPortfolio","FactAuM","FactRiskMetrics"]

annotation __PBI_TimeIntelligenceEnabled = 0

annotation PBIDesktopVersion = 2.140.0
```

- [ ] **Step 6: Create `src/AurumBank/AurumBank.SemanticModel/definition/cultures/de-DE.tmdl`**

```tmdl
cultureInfo de-DE
```

- [ ] **Step 7: Create `assets/AurumBank_Logo.svg`**

```svg
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 96" preserveAspectRatio="xMinYMid meet">
  <defs>
    <linearGradient id="goldFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%"  stop-color="#E7C877"/>
      <stop offset="60%" stop-color="#C9A961"/>
      <stop offset="100%" stop-color="#9E8342"/>
    </linearGradient>
  </defs>
  <!-- Au badge -->
  <g transform="translate(8,12)">
    <rect x="0" y="0" width="72" height="72" rx="8" fill="#1C1F26"/>
    <text x="36" y="46" font-family="Segoe UI, Arial, sans-serif" font-size="30"
          font-weight="600" fill="url(#goldFill)" text-anchor="middle">Au</text>
    <text x="36" y="64" font-family="Segoe UI, Arial, sans-serif" font-size="9"
          fill="#C9A961" text-anchor="middle" letter-spacing="1">79 · 196.97</text>
  </g>
  <!-- Wordmark -->
  <g transform="translate(96,0)">
    <text x="0" y="52" font-family="Segoe UI, Arial, sans-serif" font-size="36"
          font-weight="300" fill="#1C1F26" letter-spacing="4">AURUM</text>
    <text x="0" y="76" font-family="Segoe UI, Arial, sans-serif" font-size="11"
          font-weight="400" fill="#8A8578" letter-spacing="3">PRIVATE &amp; COMMERCIAL BANK</text>
  </g>
</svg>
```

- [ ] **Step 8: Create the Theme JSON `AurumBank.json`**

```json
{
  "name": "Aurum Bank",
  "dataColors": [
    "#C9A961",
    "#2E5C6E",
    "#7A9B76",
    "#B85450",
    "#8A8578",
    "#1C1F26",
    "#E8DCC4",
    "#9E8342"
  ],
  "background": "#FAF7F2",
  "foreground": "#1C1F26",
  "tableAccent": "#C9A961",
  "good": "#7A9B76",
  "neutral": "#C9A961",
  "bad": "#B85450",
  "maximum": "#1C1F26",
  "center": "#C9A961",
  "minimum": "#FAF7F2",
  "null": "#8A8578",
  "textClasses": {
    "title": { "fontSize": 16, "fontFace": "Segoe UI Semibold", "color": "#1C1F26" },
    "header": { "fontSize": 12, "fontFace": "Segoe UI Semibold", "color": "#1C1F26" },
    "label": { "fontSize": 10, "fontFace": "Segoe UI", "color": "#1C1F26" },
    "callout": { "fontSize": 28, "fontFace": "Segoe UI Light", "color": "#1C1F26" }
  },
  "visualStyles": {
    "*": {
      "*": {
        "background": [{ "color": { "solid": { "color": "#FFFFFF" } }, "transparency": 0 }],
        "border": [{ "show": false }],
        "visualHeader": [{ "show": false }],
        "title": [{
          "fontColor": { "solid": { "color": "#1C1F26" } },
          "fontFamily": "Segoe UI Semibold",
          "fontSize": 12,
          "alignment": "left"
        }]
      }
    },
    "card": {
      "*": {
        "labels": [{ "fontSize": 28, "fontFamily": "Segoe UI Light", "color": { "solid": { "color": "#1C1F26" } } }],
        "categoryLabels": [{ "fontSize": 10, "fontFamily": "Segoe UI", "color": { "solid": { "color": "#8A8578" } } }]
      }
    },
    "page": {
      "*": {
        "background": [{ "color": { "solid": { "color": "#FAF7F2" } }, "transparency": 0 }]
      }
    }
  }
}
```

- [ ] **Step 9: Create `src/AurumBank/AurumBank.Report/definition/report.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.0.0/schema.json",
  "themeCollection": {
    "customTheme": {
      "name": "AurumBank",
      "reportVersionAtImport": "5.55",
      "type": "CustomTheme"
    }
  },
  "settings": {
    "useNewFilterPaneExperience": true,
    "allowChangeFilterTypes": true
  }
}
```

- [ ] **Step 10: Validate JSON syntax**

Run:
```powershell
Get-ChildItem -Recurse -Path src/AurumBank -Filter *.json | ForEach-Object {
  try { Get-Content $_.FullName -Raw | ConvertFrom-Json | Out-Null; "OK $($_.Name)" }
  catch { "FAIL $($_.Name): $_" }
}
```
Expected: every file prints `OK …`.

- [ ] **Step 11: Commit**

```bash
git add src/AurumBank/ assets/AurumBank_Logo.svg
git commit -m "feat(pbip): scaffold PBIP project with theme JSON and logo"
```

---

## Task 6: TMDL — Shared Expressions + Bronze Partitions for All Tables

**Files:**
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/expressions.tmdl`

**Interfaces:**
- Consumes: Excel file at `data/AurumBank_RawData.xlsx` (must exist from Task 4).
- Produces:
  - Shared parameter `SourcePath` used by every Bronze query.
  - Shared function `fnLoadSheet(sheetName)` that abstracts Excel-loading logic.

- [ ] **Step 1: Create `expressions.tmdl`**

```tmdl
expression SourcePath = "..\..\..\..\data\AurumBank_RawData.xlsx" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

/// Shared helper: loads a single sheet from the source workbook as a table with promoted headers.
/// The path is resolved relative to the PBIP file (Power BI supports relative Excel paths in PBIP).
expression fnLoadSheet =
		let
			LoadSheet = (sheetName as text) as table =>
				let
					Source = Excel.Workbook(File.Contents(SourcePath), null, true),
					Sheet = Source{[Item=sheetName, Kind="Sheet"]}[Data],
					Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true])
				in
					Promoted
		in
			LoadSheet
	meta [IsParameterQuery=false]
```

- [ ] **Step 2: Validate TMDL syntax visually**

Read the file back and confirm no stray characters. TMDL is whitespace-sensitive (tabs, not spaces).

- [ ] **Step 3: Commit**

```bash
git add src/AurumBank/AurumBank.SemanticModel/definition/expressions.tmdl
git commit -m "feat(model): add shared M expressions (SourcePath, fnLoadSheet)"
```

---

## Task 7: TMDL — All Dimension Tables (with Silver+Gold M inline)

Each dimension file follows the same 3-layer pattern: a hidden Bronze partition (raw sheet load), a hidden Silver partition (cleansing), and the Gold partition (loaded into model, typed, ready for consumption). Bronze/Silver live in a shared partitions block, Gold as the primary. **In TMDL, partition mode = `import` with `source` type `m`.**

**Files:**
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimDate.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimSegment.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimIndustry.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimProduct.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimAccount.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimBranch.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimEmployee.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/DimCustomer.tmdl`

**Interfaces:**
- Consumes: `SourcePath`, `fnLoadSheet` from Task 6; Excel sheets from Task 4.
- Produces: 8 dimension tables, each with (i) hidden `bronze_*` and `silver_*` partitions and (ii) a Gold partition named as the table itself. All columns in English PascalCase, `displayFolder` set for user-facing organization, `formatString` set for numeric columns.

- [ ] **Step 1: Write `DimDate.tmdl` (no Excel dependency — pure M generation)**

```tmdl
table DimDate
	dataCategory: Time

	column Date
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		isKey
		sourceColumn: Date

	column Jahr
		dataType: int64
		formatString: 0
		summarizeBy: none
		sourceColumn: Year

	column Quartal
		dataType: string
		summarizeBy: none
		sourceColumn: QuarterName

	column Monat
		dataType: int64
		formatString: 0
		summarizeBy: none
		sourceColumn: Month

	column Monatsname
		dataType: string
		summarizeBy: none
		sourceColumn: MonthName
		sortByColumn: Monat

	column MonatKurz
		dataType: string
		summarizeBy: none
		sourceColumn: MonthShort
		sortByColumn: Monat

	column Tag
		dataType: int64
		summarizeBy: none
		sourceColumn: DayOfMonth

	column Wochentag
		dataType: int64
		summarizeBy: none
		sourceColumn: DayOfWeek

	column WochentagKurz
		dataType: string
		summarizeBy: none
		sourceColumn: DayNameShort
		sortByColumn: Wochentag

	column IstWochenende
		dataType: boolean
		summarizeBy: none
		sourceColumn: IsWeekend

	column JahrMonat
		dataType: string
		summarizeBy: none
		sourceColumn: YearMonth

	partition DimDate = m
		mode: import
		source =
				let
					Source = List.Dates(#date(2019,1,1), Duration.Days(#date(2027,12,31) - #date(2019,1,1)) + 1, #duration(1,0,0,0)),
					AsTable = Table.FromList(Source, Splitter.SplitByNothing(), {"Date"}),
					TypedDate = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),
					AddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
					AddQuarter = Table.AddColumn(AddYear, "Quarter", each Date.QuarterOfYear([Date]), Int64.Type),
					AddQuarterName = Table.AddColumn(AddQuarter, "QuarterName", each "Q" & Text.From([Quarter]), type text),
					AddMonth = Table.AddColumn(AddQuarterName, "Month", each Date.Month([Date]), Int64.Type),
					AddMonthName = Table.AddColumn(AddMonth, "MonthName", each Date.MonthName([Date], "de-DE"), type text),
					AddMonthShort = Table.AddColumn(AddMonthName, "MonthShort", each Text.Start([MonthName], 3), type text),
					AddDay = Table.AddColumn(AddMonthShort, "DayOfMonth", each Date.Day([Date]), Int64.Type),
					AddDoW = Table.AddColumn(AddDay, "DayOfWeek", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
					AddDayName = Table.AddColumn(AddDoW, "DayNameShort", each Text.Start(Date.DayOfWeekName([Date], "de-DE"), 2), type text),
					AddWeekend = Table.AddColumn(AddDayName, "IsWeekend", each [DayOfWeek] >= 6, type logical),
					AddYearMonth = Table.AddColumn(AddWeekend, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text)
				in
					AddYearMonth

	annotation PBI_ResultType = Table
```

- [ ] **Step 2: Write `DimSegment.tmdl`**

```tmdl
table DimSegment

	column SegmentKey
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: SegmentKey

	column Segment
		dataType: string
		summarizeBy: none
		sourceColumn: SegmentName

	partition bronze_Segments = m
		mode: import
		queryGroup: "01_Bronze"
		source = fnLoadSheet("Segments")

	partition silver_Segments = m
		mode: import
		queryGroup: "02_Silver"
		source =
				let
					Bronze = bronze_Segments,
					Trimmed = Table.TransformColumns(Bronze, {{"SegmentName", Text.Trim, type text}})
				in
					Trimmed

	partition DimSegment = m
		mode: import
		queryGroup: "03_Gold"
		source =
				let
					Silver = silver_Segments,
					Typed = Table.TransformColumnTypes(Silver, {{"SegmentKey", type text}, {"SegmentName", type text}})
				in
					Typed
```

**Note (CRITICAL — read before continuing):** TMDL supports only **one loaded partition per table** with the table's own name. The "Bronze/Silver/Gold" pattern in a real Power BI model is normally expressed as **separate queries** in the shared Model expressions (not per-table partitions). For clean architecture, we override the pattern above: in this project, `bronze_*` and `silver_*` live as **top-level M expressions** in `expressions.tmdl`, and each table has only ONE partition that references its Gold-level expression.

- [ ] **Step 3: REVISE approach — move Bronze/Silver to `expressions.tmdl`**

Rewrite `expressions.tmdl` to contain all Bronze/Silver queries as expressions (Power Query "shared queries"). Each Gold table then references the Silver expression. This matches real-world Power BI practice.

Replace `expressions.tmdl` with:

```tmdl
expression SourcePath = "..\..\..\..\data\AurumBank_RawData.xlsx" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

expression fnLoadSheet =
		let
			LoadSheet = (sheetName as text) as table =>
				let
					Source = Excel.Workbook(File.Contents(SourcePath), null, true),
					Sheet = Source{[Item=sheetName, Kind="Sheet"]}[Data],
					Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true])
				in
					Promoted
		in
			LoadSheet
	meta [IsParameterQuery=false]

/// === BRONZE (raw loads, no transformation) ===
expression bronze_Segments      = fnLoadSheet("Segments")      meta [PBI_ResultType="Table"]
expression bronze_Industries    = fnLoadSheet("Industries")    meta [PBI_ResultType="Table"]
expression bronze_Products      = fnLoadSheet("Products")      meta [PBI_ResultType="Table"]
expression bronze_GLAccounts    = fnLoadSheet("GLAccounts")    meta [PBI_ResultType="Table"]
expression bronze_Branches      = fnLoadSheet("Branches")      meta [PBI_ResultType="Table"]
expression bronze_Employees     = fnLoadSheet("Employees")     meta [PBI_ResultType="Table"]
expression bronze_Customers     = fnLoadSheet("Customers")     meta [PBI_ResultType="Table"]
expression bronze_Accounts      = fnLoadSheet("Accounts")      meta [PBI_ResultType="Table"]
expression bronze_Transactions  = fnLoadSheet("Transactions")  meta [PBI_ResultType="Table"]
expression bronze_LoanPortfolio = fnLoadSheet("LoanPortfolio") meta [PBI_ResultType="Table"]
expression bronze_AuMSnapshots  = fnLoadSheet("AuMSnapshots")  meta [PBI_ResultType="Table"]
expression bronze_GeneralLedger = fnLoadSheet("GeneralLedger") meta [PBI_ResultType="Table"]
expression bronze_RiskMetrics   = fnLoadSheet("RiskMetrics")   meta [PBI_ResultType="Table"]

/// === SILVER (cleansing, enrichment, business rules) ===
expression silver_Segments =
		let Src = bronze_Segments, T = Table.TransformColumns(Src, {{"SegmentName", Text.Trim, type text}}) in T
	meta [PBI_ResultType="Table"]

expression silver_Industries =
		let Src = bronze_Industries, T = Table.TransformColumns(Src, {{"IndustryName", Text.Trim, type text}}) in T
	meta [PBI_ResultType="Table"]

expression silver_Products =
		let Src = bronze_Products, T = Table.TransformColumns(Src, {{"ProductName", Text.Trim, type text}}) in T
	meta [PBI_ResultType="Table"]

expression silver_GLAccounts =
		let
			Src = bronze_GLAccounts,
			WithLevel = Table.AddColumn(Src, "AccountLevel",
				each if [AccountParent] = null then 1 else 2, Int64.Type)
		in
			WithLevel
	meta [PBI_ResultType="Table"]

expression silver_Branches =
		let
			Src = bronze_Branches,
			Trimmed = Table.TransformColumns(Src, {{"City", Text.Trim, type text}, {"Region", Text.Trim, type text}})
		in
			Trimmed
	meta [PBI_ResultType="Table"]

expression silver_Employees =
		let Src = bronze_Employees, T = Table.TransformColumns(Src, {{"EmployeeName", Text.Trim, type text}}) in T
	meta [PBI_ResultType="Table"]

expression silver_Customers =
		let
			Src = bronze_Customers,
			Trimmed = Table.TransformColumns(Src, {{"CustomerName", Text.Trim, type text}}),
			WithActiveText = Table.AddColumn(Trimmed, "AktivStatus",
				each if [IsActive] then "Aktiv" else "Inaktiv", type text)
		in
			WithActiveText
	meta [PBI_ResultType="Table"]

expression silver_Accounts =
		let
			Src = bronze_Accounts,
			Cleaned = Table.SelectRows(Src, each [InitialBalance] <> null)
		in
			Cleaned
	meta [PBI_ResultType="Table"]

expression silver_Transactions =
		let
			Src = bronze_Transactions,
			WithSign = Table.AddColumn(Src, "Vorzeichen",
				each if [Amount] >= 0 then "Zufluss" else "Abfluss", type text)
		in
			WithSign
	meta [PBI_ResultType="Table"]

expression silver_LoanPortfolio =
		let
			Src = bronze_LoanPortfolio,
			WithNPLFlag = Table.AddColumn(Src, "NPLKennzeichen",
				each if [IsNonPerforming] then "NPL" else "Performing", type text)
		in
			WithNPLFlag
	meta [PBI_ResultType="Table"]

expression silver_AuMSnapshots = bronze_AuMSnapshots
	meta [PBI_ResultType="Table"]

expression silver_GeneralLedger = bronze_GeneralLedger
	meta [PBI_ResultType="Table"]

expression silver_RiskMetrics = bronze_RiskMetrics
	meta [PBI_ResultType="Table"]
```

- [ ] **Step 4: Now rewrite `DimSegment.tmdl` using Silver expression (Gold-only partition)**

```tmdl
table DimSegment

	column SegmentKey
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: SegmentKey

	column Segment
		dataType: string
		summarizeBy: none
		sourceColumn: SegmentName

	partition DimSegment = m
		mode: import
		source =
				let
					Silver = silver_Segments,
					Typed = Table.TransformColumnTypes(Silver, {{"SegmentKey", type text}, {"SegmentName", type text}})
				in
					Typed
```

- [ ] **Step 5: Write `DimIndustry.tmdl`**

```tmdl
table DimIndustry

	column IndustryKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: IndustryKey

	column NACECode
		dataType: string
		summarizeBy: none
		sourceColumn: NACECode

	column Branche
		dataType: string
		summarizeBy: none
		sourceColumn: IndustryName

	partition DimIndustry = m
		mode: import
		source =
				let
					Silver = silver_Industries,
					Typed = Table.TransformColumnTypes(Silver,
						{{"IndustryKey", Int64.Type}, {"NACECode", type text}, {"IndustryName", type text}})
				in
					Typed
```

- [ ] **Step 6: Write `DimProduct.tmdl`**

```tmdl
table DimProduct

	column ProductKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: ProductKey

	column Produkt
		dataType: string
		summarizeBy: none
		sourceColumn: ProductName

	column Produktkategorie
		dataType: string
		summarizeBy: none
		sourceColumn: ProductCategory

	column Produktunterkategorie
		dataType: string
		summarizeBy: none
		sourceColumn: ProductSubCategory

	column SegmentKey
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: SegmentKey

	partition DimProduct = m
		mode: import
		source =
				let
					Silver = silver_Products,
					Typed = Table.TransformColumnTypes(Silver,
						{{"ProductKey", Int64.Type}, {"ProductName", type text},
						 {"ProductCategory", type text}, {"ProductSubCategory", type text},
						 {"SegmentKey", type text}})
				in
					Typed
```

- [ ] **Step 7: Write `DimAccount.tmdl`**

```tmdl
table DimAccount

	column AccountKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: AccountKey

	column Kontocode
		dataType: string
		summarizeBy: none
		sourceColumn: AccountCode

	column Kontobezeichnung
		dataType: string
		summarizeBy: none
		sourceColumn: AccountName

	column Kontokategorie
		dataType: string
		summarizeBy: none
		sourceColumn: AccountCategory

	column Elternkonto
		dataType: string
		summarizeBy: none
		sourceColumn: AccountParent

	column Ebene
		dataType: int64
		summarizeBy: none
		sourceColumn: AccountLevel

	partition DimAccount = m
		mode: import
		source =
				let
					Silver = silver_GLAccounts,
					Typed = Table.TransformColumnTypes(Silver,
						{{"AccountKey", Int64.Type}, {"AccountCode", type text},
						 {"AccountName", type text}, {"AccountCategory", type text},
						 {"AccountParent", type text}, {"AccountLevel", Int64.Type}})
				in
					Typed
```

- [ ] **Step 8: Write `DimBranch.tmdl`**

```tmdl
table DimBranch

	column BranchKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: BranchKey

	column Filiale
		dataType: string
		summarizeBy: none
		sourceColumn: BranchName

	column Stadt
		dataType: string
		summarizeBy: none
		sourceColumn: City
		dataCategory: City

	column Region
		dataType: string
		summarizeBy: none
		sourceColumn: Region
		dataCategory: StateOrProvince

	column Latitude
		dataType: double
		summarizeBy: none
		sourceColumn: Latitude
		dataCategory: Latitude

	column Longitude
		dataType: double
		summarizeBy: none
		sourceColumn: Longitude
		dataCategory: Longitude

	column Eröffnet
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: OpenedDate

	partition DimBranch = m
		mode: import
		source =
				let
					Silver = silver_Branches,
					Typed = Table.TransformColumnTypes(Silver,
						{{"BranchKey", Int64.Type}, {"BranchName", type text}, {"City", type text},
						 {"Region", type text}, {"Latitude", type number}, {"Longitude", type number},
						 {"OpenedDate", type date}})
				in
					Typed
```

- [ ] **Step 9: Write `DimEmployee.tmdl`**

```tmdl
table DimEmployee

	column EmployeeKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: EmployeeKey

	column Mitarbeiter
		dataType: string
		summarizeBy: none
		sourceColumn: EmployeeName

	column Rolle
		dataType: string
		summarizeBy: none
		sourceColumn: Role

	column BranchKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: BranchKey

	column Eintrittsdatum
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: HireDate

	partition DimEmployee = m
		mode: import
		source =
				let
					Silver = silver_Employees,
					Typed = Table.TransformColumnTypes(Silver,
						{{"EmployeeKey", Int64.Type}, {"EmployeeName", type text},
						 {"Role", type text}, {"BranchKey", Int64.Type}, {"HireDate", type date}})
				in
					Typed
```

- [ ] **Step 10: Write `DimCustomer.tmdl`**

```tmdl
table DimCustomer

	column CustomerKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: CustomerKey

	column Kunde
		dataType: string
		summarizeBy: none
		sourceColumn: CustomerName

	column SegmentKey
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: SegmentKey

	column IndustryKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: IndustryKey

	column BranchKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: BranchKey

	column Altersgruppe
		dataType: string
		summarizeBy: none
		sourceColumn: AgeBand

	column Beitrittsdatum
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: JoinDate

	column Region
		dataType: string
		summarizeBy: none
		sourceColumn: Region

	column AktivStatus
		dataType: string
		summarizeBy: none
		sourceColumn: AktivStatus

	partition DimCustomer = m
		mode: import
		source =
				let
					Silver = silver_Customers,
					Typed = Table.TransformColumnTypes(Silver,
						{{"CustomerKey", Int64.Type}, {"CustomerName", type text},
						 {"SegmentKey", type text}, {"IndustryKey", Int64.Type},
						 {"BranchKey", Int64.Type}, {"AgeBand", type text},
						 {"JoinDate", type date}, {"Region", type text},
						 {"IsActive", type logical}, {"AktivStatus", type text}}),
					Kept = Table.SelectColumns(Typed,
						{"CustomerKey","CustomerName","SegmentKey","IndustryKey","BranchKey",
						 "AgeBand","JoinDate","Region","AktivStatus"})
				in
					Kept
```

- [ ] **Step 11: Commit**

```bash
git add src/AurumBank/AurumBank.SemanticModel/definition/expressions.tmdl \
        src/AurumBank/AurumBank.SemanticModel/definition/tables/Dim*.tmdl
git commit -m "feat(model): add shared Bronze/Silver M expressions and 8 dimension tables"
```

---

## Task 8: TMDL — Fact Tables (Gold partitions consuming Silver expressions)

**Files:**
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/FactGL.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/FactTransactions.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/FactLoanPortfolio.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/FactAuM.tmdl`
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/FactRiskMetrics.tmdl`

**Interfaces:**
- Consumes: silver expressions from Task 7 (`silver_GeneralLedger`, `silver_Transactions`, `silver_LoanPortfolio`, `silver_AuMSnapshots`, `silver_RiskMetrics`, `silver_Accounts`).
- Produces: 5 fact tables ready for measures. All numeric columns have German format strings and `summarizeBy` explicitly set.

- [ ] **Step 1: Write `FactGL.tmdl`**

```tmdl
table FactGL

	column SnapshotDate
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: SnapshotDate

	column AccountKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: AccountKey

	column Betrag
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: Amount

	partition FactGL = m
		mode: import
		source =
				let
					Silver = silver_GeneralLedger,
					Typed = Table.TransformColumnTypes(Silver,
						{{"SnapshotDate", type date}, {"AccountKey", Int64.Type}, {"Amount", Currency.Type}})
				in
					Typed
```

- [ ] **Step 2: Write `FactTransactions.tmdl`**

```tmdl
table FactTransactions

	column TransactionKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: TransactionKey

	column Datum
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: Date

	column AccountKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: AccountKey

	column CustomerKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: CustomerKey

	column ProductKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: ProductKey

	column BranchKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: BranchKey

	column Betrag
		dataType: decimal
		formatString: "#.##0,00 €;-#.##0,00 €;–"
		summarizeBy: sum
		sourceColumn: Amount

	column Transaktionstyp
		dataType: string
		summarizeBy: none
		sourceColumn: TransactionType

	column Kanal
		dataType: string
		summarizeBy: none
		sourceColumn: Channel

	column Vorzeichen
		dataType: string
		summarizeBy: none
		sourceColumn: Vorzeichen

	partition FactTransactions = m
		mode: import
		source =
				let
					Silver = silver_Transactions,
					Typed = Table.TransformColumnTypes(Silver,
						{{"TransactionKey", Int64.Type}, {"Date", type date},
						 {"AccountKey", Int64.Type}, {"CustomerKey", Int64.Type},
						 {"ProductKey", Int64.Type}, {"BranchKey", Int64.Type},
						 {"Amount", Currency.Type}, {"TransactionType", type text},
						 {"Channel", type text}, {"Vorzeichen", type text}})
				in
					Typed
```

- [ ] **Step 3: Write `FactLoanPortfolio.tmdl`**

```tmdl
table FactLoanPortfolio

	column LoanKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: LoanKey

	column SnapshotDate
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: SnapshotDate

	column CustomerKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: CustomerKey

	column ProductKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: ProductKey

	column SegmentKey
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: SegmentKey

	column Ursprungsbetrag
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: OriginalAmount

	column Restschuld
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: OutstandingAmount

	column Zinssatz
		dataType: double
		formatString: 0.00%
		summarizeBy: average
		sourceColumn: InterestRate

	column Endfälligkeit
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: MaturityDate

	column Rating
		dataType: string
		summarizeBy: none
		sourceColumn: RatingGrade

	column IstNPL
		dataType: boolean
		summarizeBy: none
		sourceColumn: IsNonPerforming

	column NPLKennzeichen
		dataType: string
		summarizeBy: none
		sourceColumn: NPLKennzeichen

	partition FactLoanPortfolio = m
		mode: import
		source =
				let
					Silver = silver_LoanPortfolio,
					Typed = Table.TransformColumnTypes(Silver,
						{{"LoanKey", Int64.Type}, {"SnapshotDate", type date},
						 {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type},
						 {"SegmentKey", type text}, {"OriginalAmount", Currency.Type},
						 {"OutstandingAmount", Currency.Type}, {"InterestRate", type number},
						 {"MaturityDate", type date}, {"RatingGrade", type text},
						 {"IsNonPerforming", type logical}, {"NPLKennzeichen", type text}})
				in
					Typed
```

- [ ] **Step 4: Write `FactAuM.tmdl`**

```tmdl
table FactAuM

	column SnapshotDate
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: SnapshotDate

	column CustomerKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: CustomerKey

	column EmployeeKey
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: EmployeeKey

	column AuM
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: AuMAmount

	column Anlageklasse
		dataType: string
		summarizeBy: none
		sourceColumn: AssetClass

	column NettoZufluss
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: NetInflow

	partition FactAuM = m
		mode: import
		source =
				let
					Silver = silver_AuMSnapshots,
					Typed = Table.TransformColumnTypes(Silver,
						{{"SnapshotDate", type date}, {"CustomerKey", Int64.Type},
						 {"EmployeeKey", Int64.Type}, {"AuMAmount", Currency.Type},
						 {"AssetClass", type text}, {"NetInflow", Currency.Type}})
				in
					Typed
```

- [ ] **Step 5: Write `FactRiskMetrics.tmdl`**

```tmdl
table FactRiskMetrics

	column SnapshotDate
		dataType: dateTime
		formatString: dd.MM.yyyy
		summarizeBy: none
		sourceColumn: SnapshotDate

	column CET1Quote
		dataType: double
		formatString: 0.00%
		summarizeBy: average
		sourceColumn: CET1Ratio

	column LCR
		dataType: double
		formatString: 0.00%
		summarizeBy: average
		sourceColumn: LCR

	column NSFR
		dataType: double
		formatString: 0.00%
		summarizeBy: average
		sourceColumn: NSFR

	column RWA
		dataType: decimal
		formatString: "#.##0 €;-#.##0 €;–"
		summarizeBy: sum
		sourceColumn: RWA

	partition FactRiskMetrics = m
		mode: import
		source =
				let
					Silver = silver_RiskMetrics,
					Typed = Table.TransformColumnTypes(Silver,
						{{"SnapshotDate", type date}, {"CET1Ratio", type number},
						 {"LCR", type number}, {"NSFR", type number}, {"RWA", Currency.Type}})
				in
					Typed
```

- [ ] **Step 6: Commit**

```bash
git add src/AurumBank/AurumBank.SemanticModel/definition/tables/Fact*.tmdl
git commit -m "feat(model): add 5 fact tables consuming silver expressions"
```

---

## Task 9: TMDL — Relationships

**Files:**
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/relationships.tmdl`

**Interfaces:**
- Consumes: all dim + fact tables from Tasks 7-8.
- Produces: 12 relationships wiring the star schema. All single-direction many-to-one except `DimSegment ↔ DimCustomer` (bidirectional, mandatory for cross-segment slicing).

- [ ] **Step 1: Write `relationships.tmdl`**

```tmdl
/// FactGL --> DimDate + DimAccount
relationship FactGL_DimDate
	fromColumn: FactGL.SnapshotDate
	toColumn: DimDate.Date

relationship FactGL_DimAccount
	fromColumn: FactGL.AccountKey
	toColumn: DimAccount.AccountKey

/// FactTransactions --> DimDate, DimCustomer, DimProduct, DimBranch
relationship FactTx_DimDate
	fromColumn: FactTransactions.Datum
	toColumn: DimDate.Date

relationship FactTx_DimCustomer
	fromColumn: FactTransactions.CustomerKey
	toColumn: DimCustomer.CustomerKey

relationship FactTx_DimProduct
	fromColumn: FactTransactions.ProductKey
	toColumn: DimProduct.ProductKey

relationship FactTx_DimBranch
	fromColumn: FactTransactions.BranchKey
	toColumn: DimBranch.BranchKey

/// FactLoanPortfolio --> DimDate, DimCustomer, DimProduct
relationship FactLoan_DimDate
	fromColumn: FactLoanPortfolio.SnapshotDate
	toColumn: DimDate.Date

relationship FactLoan_DimCustomer
	fromColumn: FactLoanPortfolio.CustomerKey
	toColumn: DimCustomer.CustomerKey

relationship FactLoan_DimProduct
	fromColumn: FactLoanPortfolio.ProductKey
	toColumn: DimProduct.ProductKey

/// FactAuM --> DimDate, DimCustomer, DimEmployee
relationship FactAuM_DimDate
	fromColumn: FactAuM.SnapshotDate
	toColumn: DimDate.Date

relationship FactAuM_DimCustomer
	fromColumn: FactAuM.CustomerKey
	toColumn: DimCustomer.CustomerKey

relationship FactAuM_DimEmployee
	fromColumn: FactAuM.EmployeeKey
	toColumn: DimEmployee.EmployeeKey

/// FactRiskMetrics --> DimDate
relationship FactRisk_DimDate
	fromColumn: FactRiskMetrics.SnapshotDate
	toColumn: DimDate.Date

/// Dim-to-Dim: Customer --> Segment (many-to-one, single direction)
relationship DimCustomer_DimSegment
	fromColumn: DimCustomer.SegmentKey
	toColumn: DimSegment.SegmentKey

/// Dim-to-Dim: Customer --> Industry (many-to-one, single direction)
relationship DimCustomer_DimIndustry
	fromColumn: DimCustomer.IndustryKey
	toColumn: DimIndustry.IndustryKey

/// Dim-to-Dim: Customer --> Branch (many-to-one, single direction)
relationship DimCustomer_DimBranch
	fromColumn: DimCustomer.BranchKey
	toColumn: DimBranch.BranchKey

/// Dim-to-Dim: Employee --> Branch (many-to-one, single direction)
relationship DimEmployee_DimBranch
	fromColumn: DimEmployee.BranchKey
	toColumn: DimBranch.BranchKey
```

- [ ] **Step 2: Commit**

```bash
git add src/AurumBank/AurumBank.SemanticModel/definition/relationships.tmdl
git commit -m "feat(model): add star-schema relationships"
```

---

## Task 10: TMDL — DAX Measures (`_Measures.tmdl`)

**Files:**
- Create: `src/AurumBank/AurumBank.SemanticModel/definition/tables/_Measures.tmdl`

**Interfaces:**
- Consumes: all fact tables + `DimAccount`, `DimDate`, `DimSegment`.
- Produces: ~40 DAX measures on an empty measure table, organized in 7 display folders. All display names in German, DAX variable identifiers in English.

- [ ] **Step 1: Write `_Measures.tmdl`**

```tmdl
table '_Measures'

	measure 'Bilanzsumme' =
			CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "1000")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 01 Base

	measure 'Eigenkapital' =
			CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "3000")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 01 Base

	measure 'RWA' =
			AVERAGE(FactRiskMetrics[RWA])
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 01 Base

	measure 'Kundeneinlagen' =
			CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "2100")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 01 Base

	measure 'Zinsüberschuss' =
			VAR interestIncome = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Interest Income")
			VAR interestExpense = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Interest Expense")
			RETURN interestIncome - interestExpense
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 02 GuV

	measure 'Provisionsüberschuss' =
			VAR commissionIncome = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Commission Income")
			VAR commissionExpense = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Commission Expense")
			RETURN commissionIncome - commissionExpense
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 02 GuV

	measure 'Verwaltungsaufwand' =
			CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "OpEx", DimAccount[Elternkonto] = BLANK())
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 02 GuV

	measure 'Risikovorsorge' =
			CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Risk")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 02 GuV

	measure 'Ergebnis vor Steuern' =
			[Zinsüberschuss] + [Provisionsüberschuss] - [Verwaltungsaufwand] - [Risikovorsorge]
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 02 GuV

	measure 'Cost-Income-Ratio' =
			DIVIDE([Verwaltungsaufwand], [Zinsüberschuss] + [Provisionsüberschuss])
		formatString: 0.0%
		displayFolder: 02 GuV

	measure 'Return on Equity' =
			DIVIDE([Ergebnis vor Steuern], [Eigenkapital])
		formatString: 0.00%
		displayFolder: 02 GuV

	measure 'Aktive Kunden' =
			CALCULATE(DISTINCTCOUNT(DimCustomer[CustomerKey]), DimCustomer[AktivStatus] = "Aktiv")
		formatString: "#.##0"
		displayFolder: 03 Retail

	measure 'Neukunden LTM' =
			VAR lastDay = MAX(DimDate[Date])
			VAR firstDay = EDATE(lastDay, -12) + 1
			RETURN CALCULATE(
				DISTINCTCOUNT(DimCustomer[CustomerKey]),
				DimCustomer[Beitrittsdatum] >= firstDay && DimCustomer[Beitrittsdatum] <= lastDay
			)
		formatString: "#.##0"
		displayFolder: 03 Retail

	measure 'Kontobestand Retail' =
			CALCULATE(SUM(FactTransactions[Betrag]),
				CROSSFILTER(FactTransactions[CustomerKey], DimCustomer[CustomerKey], BOTH),
				DimSegment[SegmentKey] = "RET"
			)
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 03 Retail

	measure 'Kreditvolumen Retail' =
			CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[SegmentKey] = "RET")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 03 Retail

	measure 'Firmenkredit-Exposure' =
			CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[SegmentKey] = "COR")
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 04 Corporate

	measure 'NPL-Quote' =
			VAR nplExposure = CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[IstNPL] = TRUE())
			VAR totalExposure = SUM(FactLoanPortfolio[Restschuld])
			RETURN DIVIDE(nplExposure, totalExposure)
		formatString: 0.00%
		displayFolder: 04 Corporate

	measure 'Top-20-Exposure' =
			VAR topLoans = TOPN(20, VALUES(FactLoanPortfolio[LoanKey]), [Firmenkredit-Exposure], DESC)
			RETURN CALCULATE([Firmenkredit-Exposure], KEEPFILTERS(topLoans))
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 04 Corporate

	measure 'AuM' =
			AVERAGEX(VALUES(DimDate[Date]), CALCULATE(SUM(FactAuM[AuM])))
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 05 Wealth

	measure 'Netto-Zufluss AuM' =
			SUM(FactAuM[NettoZufluss])
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 05 Wealth

	measure 'AuM YTD' =
			TOTALYTD([AuM], DimDate[Date])
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 05 Wealth

	measure 'CET1-Quote' =
			AVERAGE(FactRiskMetrics[CET1Quote])
		formatString: 0.00%
		displayFolder: 06 Risk

	measure 'LCR' =
			AVERAGE(FactRiskMetrics[LCR])
		formatString: 0.00%
		displayFolder: 06 Risk

	measure 'NSFR' =
			AVERAGE(FactRiskMetrics[NSFR])
		formatString: 0.00%
		displayFolder: 06 Risk

	measure 'RWA-Dichte' =
			DIVIDE([RWA], [Bilanzsumme])
		formatString: 0.00%
		displayFolder: 06 Risk

	measure 'Zinsüberschuss YoY' =
			VAR curr = [Zinsüberschuss]
			VAR prev = CALCULATE([Zinsüberschuss], SAMEPERIODLASTYEAR(DimDate[Date]))
			RETURN DIVIDE(curr - prev, prev)
		formatString: +0.0%;-0.0%;0.0%
		displayFolder: 07 Time Intelligence

	measure 'Bilanzsumme YoY' =
			VAR curr = [Bilanzsumme]
			VAR prev = CALCULATE([Bilanzsumme], SAMEPERIODLASTYEAR(DimDate[Date]))
			RETURN DIVIDE(curr - prev, prev)
		formatString: +0.0%;-0.0%;0.0%
		displayFolder: 07 Time Intelligence

	measure 'Ergebnis YTD' =
			TOTALYTD([Ergebnis vor Steuern], DimDate[Date])
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 07 Time Intelligence

	measure 'Kreditvolumen LTM' =
			VAR lastDay = MAX(DimDate[Date])
			VAR firstDay = EDATE(lastDay, -12) + 1
			RETURN CALCULATE(
				SUM(FactLoanPortfolio[Restschuld]),
				DimDate[Date] >= firstDay && DimDate[Date] <= lastDay
			)
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 07 Time Intelligence

	measure 'Transaktionsvolumen' =
			SUM(FactTransactions[Betrag])
		formatString: "#.##0 €;-#.##0 €;–"
		displayFolder: 03 Retail

	measure 'Anzahl Transaktionen' =
			COUNTROWS(FactTransactions)
		formatString: "#.##0"
		displayFolder: 03 Retail

	partition '_Measures' = m
		mode: import
		source =
				let
					Source = #table({"Dummy"}, {})
				in
					Source

	annotation PBI_ResultType = Table
```

- [ ] **Step 2: Commit**

```bash
git add src/AurumBank/AurumBank.SemanticModel/definition/tables/_Measures.tmdl
git commit -m "feat(model): add ~30 DAX measures organized in display folders"
```

---

## Task 11: Report Shell — report.json Extension, pages.json, Empty Page Files

**Files:**
- Modify: `src/AurumBank/AurumBank.Report/definition/report.json` (already created in Task 5; ensure theme registered)
- Create: `src/AurumBank/AurumBank.Report/definition/pages/pages.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/01_Overview/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/02_GuV/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/03_Retail/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/04_Corporate/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/05_Wealth/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/06_Risiko/page.json`
- Create: `src/AurumBank/AurumBank.Report/definition/pages/07_Details/page.json`

**Interfaces:**
- Consumes: nothing new.
- Produces: page shells with 1440×900 canvas, Aurum theme reference, page names in German. Visuals added per page in Tasks 12–18.

- [ ] **Step 1: Create `pages/pages.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesFolder/1.0.0/schema.json",
  "pageOrder": [
    "01_Overview",
    "02_GuV",
    "03_Retail",
    "04_Corporate",
    "05_Wealth",
    "06_Risiko",
    "07_Details"
  ],
  "activePageName": "01_Overview"
}
```

- [ ] **Step 2: Create `01_Overview/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "01_Overview",
  "displayName": "Übersicht",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440,
  "visualInteractions": []
}
```

- [ ] **Step 3: Create `02_GuV/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "02_GuV",
  "displayName": "GuV & Ertragslage",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

- [ ] **Step 4: Create `03_Retail/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "03_Retail",
  "displayName": "Retail Banking",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

- [ ] **Step 5: Create `04_Corporate/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "04_Corporate",
  "displayName": "Corporate Banking",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

- [ ] **Step 6: Create `05_Wealth/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "05_Wealth",
  "displayName": "Wealth Management",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

- [ ] **Step 7: Create `06_Risiko/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "06_Risiko",
  "displayName": "Risiko & Regulatorik",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

- [ ] **Step 8: Create `07_Details/page.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
  "name": "07_Details",
  "displayName": "Details & Drill-Through",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440,
  "pageBinding": {
    "type": "Drillthrough"
  }
}
```

- [ ] **Step 9: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/
git commit -m "feat(report): scaffold 7 page shells with German display names"
```

---

## Task 12: Page 1 — Executive Overview (Visuals)

**Files:**
- Create in `src/AurumBank/AurumBank.Report/definition/pages/01_Overview/visuals/`:
  - `header.json` (Textbox: "Executive Overview" + subtitle)
  - `logo.json` (Image: Aurum logo)
  - `sidebar.json` (Shape rectangle as sidebar background)
  - `sidebar_nav.json` (Buttons: 7 nav buttons)
  - `slicer_period.json` (Slicer: year buttons 2021–2025, default 2025)
  - `kpi_bilanzsumme.json`, `kpi_roe.json`, `kpi_cir.json`, `kpi_cet1.json`, `kpi_aum.json`, `kpi_kredite.json` (6 Card visuals)
  - `chart_pnl_trend.json` (Line & clustered column combo: monthly Ergebnis vor Steuern + Zinsüberschuss)
  - `donut_segment_split.json` (Donut: Umsatz nach Segment)
  - `map_branches.json` (Map: Filialen)
  - `footer.json` (Textbox: "Stand: 31.12.2025 | Aurum Bank | Executive Report")

**Interfaces:**
- Consumes: measures `Bilanzsumme`, `Return on Equity`, `Cost-Income-Ratio`, `CET1-Quote`, `AuM`, `Kreditvolumen Retail`, `Ergebnis vor Steuern`, `Zinsüberschuss`; dims `DimDate`, `DimSegment`, `DimBranch`.
- Produces: fully laid-out Overview page in Power BI PBIR JSON format.

**Note on PBIR verbosity:** PBIR JSON is verbose (~50–150 lines per visual). To keep this plan readable, this task provides the JSON pattern for one visual of each type (KPI card, line chart, donut, map, textbox, image, shape) plus concrete placement coordinates for all visuals. The engineer uses the pattern + coordinates to create the remaining files.

- [ ] **Step 1: Create `header.json` (Textbox pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "header_overview",
  "position": { "x": 260, "y": 24, "z": 1000, "height": 60, "width": 1156 },
  "visual": {
    "visualType": "textbox",
    "objects": {
      "general": [{
        "properties": {
          "paragraphs": [
            {
              "horizontalTextAlignment": "left",
              "textRuns": [
                { "value": "Executive Overview", "textStyle": { "fontSize": "22pt", "fontFamily": "Segoe UI Light", "color": "#1C1F26" } }
              ]
            },
            {
              "horizontalTextAlignment": "left",
              "textRuns": [
                { "value": "Aurum Private & Commercial Bank · Stand 31.12.2025", "textStyle": { "fontSize": "10pt", "fontFamily": "Segoe UI", "color": "#8A8578" } }
              ]
            }
          ]
        }
      }]
    }
  }
}
```

- [ ] **Step 2: Create `logo.json` (Image pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "logo_overview",
  "position": { "x": 24, "y": 24, "z": 1010, "height": 60, "width": 216 },
  "visual": {
    "visualType": "image",
    "objects": {
      "general": [{
        "properties": {
          "imageUrl": { "expr": { "Literal": { "Value": "'../../../StaticResources/RegisteredResources/AurumBank_Logo.svg'" } } },
          "imageScalingType": { "expr": { "Literal": { "Value": "'Fit'" } } }
        }
      }]
    }
  }
}
```

(Also copy `assets/AurumBank_Logo.svg` into `src/AurumBank/AurumBank.Report/StaticResources/RegisteredResources/AurumBank_Logo.svg` — Power BI Desktop requires images in `RegisteredResources`.)

- [ ] **Step 3: Create `sidebar.json` (Shape pattern — rectangle acting as sidebar background)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "sidebar_bg",
  "position": { "x": 0, "y": 0, "z": 100, "height": 900, "width": 240 },
  "visual": {
    "visualType": "shape",
    "objects": {
      "shape": [{ "properties": { "shapeType": { "expr": { "Literal": { "Value": "'rectangle'" } } } } }],
      "fill": [{ "properties": { "fillColor": { "solid": { "color": "#1C1F26" } } } }],
      "line": [{ "properties": { "show": { "expr": { "Literal": { "Value": "false" } } } } }]
    }
  }
}
```

- [ ] **Step 4: Create `sidebar_nav.json` (Nav button group)**

7 rectangular buttons stacked vertically, each 200×40, y-positions 100, 148, 196, 244, 292, 340, 388. Each button has an action `type: "PageNavigation"` with target page name. Labels: "Übersicht", "GuV", "Retail", "Corporate", "Wealth", "Risiko", "Details".

Pattern for one button:

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "nav_btn_overview",
  "position": { "x": 20, "y": 100, "z": 200, "height": 40, "width": 200 },
  "visual": {
    "visualType": "actionButton",
    "objects": {
      "text": [{ "properties": { "text": { "expr": { "Literal": { "Value": "'Übersicht'" } } }, "fontColor": { "solid": { "color": "#C9A961" } }, "fontFamily": "Segoe UI", "fontSize": 11, "alignment": "left" } }],
      "fill": [{ "properties": { "fillColor": { "solid": { "color": "#1C1F26" } }, "transparency": 0 } }],
      "outline": [{ "properties": { "show": { "expr": { "Literal": { "Value": "false" } } } } }],
      "visualLink": [{ "properties": { "type": { "expr": { "Literal": { "Value": "'PageNavigation'" } } }, "navigationSection": { "expr": { "Literal": { "Value": "'01_Overview'" } } } } }]
    }
  }
}
```

Create similar files: `nav_btn_guv.json`, `nav_btn_retail.json`, `nav_btn_corporate.json`, `nav_btn_wealth.json`, `nav_btn_risiko.json`, `nav_btn_details.json` — same shape, different y, text, and `navigationSection`.

- [ ] **Step 5: Create `kpi_bilanzsumme.json` (Card pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "kpi_bilanzsumme",
  "position": { "x": 260, "y": 110, "z": 300, "height": 110, "width": 180 },
  "visual": {
    "visualType": "card",
    "query": {
      "queryState": {
        "Values": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Bilanzsumme" } } }
          ]
        }
      }
    },
    "objects": {
      "background": [{ "properties": { "color": { "solid": { "color": "#FFFFFF" } }, "transparency": 0 } }],
      "border": [{ "properties": { "show": { "expr": { "Literal": { "Value": "false" } } }, "radius": 8 } }],
      "categoryLabels": [{ "properties": { "show": { "expr": { "Literal": { "Value": "true" } } }, "color": { "solid": { "color": "#8A8578" } }, "fontSize": 10, "text": { "expr": { "Literal": { "Value": "'Bilanzsumme'" } } } } }],
      "labels": [{ "properties": { "color": { "solid": { "color": "#1C1F26" } }, "fontSize": 24, "fontFamily": "Segoe UI Light", "labelDisplayUnits": { "expr": { "Literal": { "Value": "1000000000" } } }, "labelPrecision": { "expr": { "Literal": { "Value": "1" } } } } }]
    }
  }
}
```

Create the other 5 KPIs at x-positions 460, 660, 860, 1060, 1260 (all y=110, height=110, width=180). Same pattern, different measure and category label:
- `kpi_roe.json` → Measure `Return on Equity`, label "Return on Equity", displayUnits omit
- `kpi_cir.json` → Measure `Cost-Income-Ratio`, label "Cost-Income-Ratio"
- `kpi_cet1.json` → Measure `CET1-Quote`, label "CET1-Quote"
- `kpi_aum.json` → Measure `AuM`, label "AuM (Wealth)", displayUnits 1000000000
- `kpi_kredite.json` → Measure `Kreditvolumen Retail`, label "Kredite Retail", displayUnits 1000000000

- [ ] **Step 6: Create `chart_pnl_trend.json` (Combo line + column pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "chart_pnl_trend",
  "position": { "x": 260, "y": 250, "z": 400, "height": 300, "width": 760 },
  "visual": {
    "visualType": "lineClusteredColumnComboChart",
    "query": {
      "queryState": {
        "Category": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimDate" } }, "Property": "JahrMonat" } } }
          ]
        },
        "Y": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Zinsüberschuss" } } }
          ]
        },
        "Y2": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Ergebnis vor Steuern" } } }
          ]
        }
      }
    },
    "objects": {
      "title": [{ "properties": { "text": { "expr": { "Literal": { "Value": "'GuV-Entwicklung: Zinsüberschuss (Balken) & Ergebnis (Linie)'" } } }, "fontColor": { "solid": { "color": "#1C1F26" } }, "fontSize": 12, "alignment": "left" } }],
      "legend": [{ "properties": { "position": { "expr": { "Literal": { "Value": "'Top'" } } }, "fontFamily": "Segoe UI", "fontSize": 9 } }],
      "categoryAxis": [{ "properties": { "fontFamily": "Segoe UI", "fontSize": 9, "color": { "solid": { "color": "#8A8578" } } } }],
      "valueAxis": [{ "properties": { "fontFamily": "Segoe UI", "fontSize": 9, "color": { "solid": { "color": "#8A8578" } } } }]
    }
  }
}
```

- [ ] **Step 7: Create `donut_segment_split.json` (Donut pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "donut_segment_split",
  "position": { "x": 1040, "y": 250, "z": 400, "height": 300, "width": 376 },
  "visual": {
    "visualType": "donutChart",
    "query": {
      "queryState": {
        "Category": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimSegment" } }, "Property": "Segment" } } }
          ]
        },
        "Y": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Transaktionsvolumen" } } }
          ]
        }
      }
    },
    "objects": {
      "title": [{ "properties": { "text": { "expr": { "Literal": { "Value": "'Transaktionsvolumen nach Segment'" } } }, "fontSize": 12 } }],
      "legend": [{ "properties": { "position": { "expr": { "Literal": { "Value": "'Right'" } } }, "fontSize": 9 } }],
      "dataPoint": [
        { "properties": { "fillColor": { "solid": { "color": "#C9A961" } } }, "selector": { "id": 0 } },
        { "properties": { "fillColor": { "solid": { "color": "#2E5C6E" } } }, "selector": { "id": 1 } },
        { "properties": { "fillColor": { "solid": { "color": "#7A9B76" } } }, "selector": { "id": 2 } }
      ]
    }
  }
}
```

- [ ] **Step 8: Create `map_branches.json` (Map pattern)**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "map_branches",
  "position": { "x": 260, "y": 570, "z": 400, "height": 300, "width": 500 },
  "visual": {
    "visualType": "map",
    "query": {
      "queryState": {
        "Category": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimBranch" } }, "Property": "Filiale" } } }
          ]
        },
        "Latitude": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimBranch" } }, "Property": "Latitude" } } }
          ]
        },
        "Longitude": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimBranch" } }, "Property": "Longitude" } } }
          ]
        },
        "Size": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Anzahl Transaktionen" } } }
          ]
        }
      }
    },
    "objects": {
      "title": [{ "properties": { "text": { "expr": { "Literal": { "Value": "'Filialen — Aktivität nach Standort'" } } }, "fontSize": 12 } }],
      "dataPoint": [{ "properties": { "defaultColor": { "solid": { "color": "#C9A961" } } } }],
      "mapStyles": [{ "properties": { "mapStyle": { "expr": { "Literal": { "Value": "'GrayscaleMap'" } } } } }]
    }
  }
}
```

- [ ] **Step 9: Create `slicer_period.json`, `footer.json` (Textbox pattern like header)**

Footer at x=260, y=880, width=1156, height=20, text: "Stand: 31.12.2025 · Aurum Private & Commercial Bank · Executive Report · Vertraulich" fontSize 8pt color #8A8578.

Period slicer at x=780, y=110, width=240, height=110 — slicer visual filtering `DimDate.Jahr`, orientation "horizontal", buttons.

- [ ] **Step 10: Register the logo in RegisteredResources**

```powershell
New-Item -ItemType Directory -Force -Path "src/AurumBank/AurumBank.Report/StaticResources/RegisteredResources"
Copy-Item "assets/AurumBank_Logo.svg" "src/AurumBank/AurumBank.Report/StaticResources/RegisteredResources/AurumBank_Logo.svg"
```

- [ ] **Step 11: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/01_Overview/ \
        src/AurumBank/AurumBank.Report/StaticResources/RegisteredResources/
git commit -m "feat(report): page 1 Executive Overview visuals"
```

---

## Task 13: Page 2 — GuV & Ertragslage

**Files:** create in `pages/02_GuV/visuals/`:
- Header, logo, sidebar, sidebar_nav, footer (same pattern as Task 12 — **DRY: extract these into a reusable set once, copy per page**).
- `waterfall_pnl.json` (Waterfall: Zinsüberschuss → Provisionsüberschuss → -Verwaltungsaufwand → -Risikovorsorge → Ergebnis vor Steuern) — x=260, y=110, w=760, h=380.
- `bar_yoy.json` (Clustered bar: Jahr on Y, Ergebnis vor Steuern as X, colored by delta) — x=260, y=510, w=380, h=360.
- `treemap_costs.json` (Treemap: cost breakdown by `DimAccount.Kontobezeichnung` where `Kontokategorie = "OpEx"`) — x=660, y=510, w=380, h=360.
- `line_cir.json` (Line: CIR-Trend über Zeit) — x=1040, y=110, w=376, h=380.
- `card_ergebnis_ytd.json` KPI at x=1040, y=510, w=376, h=180.
- `card_cir_current.json` KPI at x=1040, y=690, w=376, h=180.

**Interfaces:** consumes measures Zinsüberschuss, Provisionsüberschuss, Verwaltungsaufwand, Risikovorsorge, Ergebnis vor Steuern, Cost-Income-Ratio, Ergebnis YTD; DimDate.Jahr, DimDate.JahrMonat, DimAccount.

- [ ] **Step 1: Create waterfall visual**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json",
  "name": "waterfall_pnl",
  "position": { "x": 260, "y": 110, "z": 400, "height": 380, "width": 760 },
  "visual": {
    "visualType": "waterfallChart",
    "query": {
      "queryState": {
        "Category": {
          "projections": [
            { "field": { "Column": { "Expression": { "SourceRef": { "Entity": "DimAccount" } }, "Property": "Kontobezeichnung" } } }
          ]
        },
        "Y": {
          "projections": [
            { "field": { "Measure": { "Expression": { "SourceRef": { "Entity": "_Measures" } }, "Property": "Ergebnis vor Steuern" } } }
          ]
        }
      }
    },
    "objects": {
      "title": [{ "properties": { "text": { "expr": { "Literal": { "Value": "'GuV-Wasserfall (LTM)'" } } }, "fontSize": 12 } }],
      "sentimentColors": [{
        "properties": {
          "increaseFill": { "solid": { "color": "#7A9B76" } },
          "decreaseFill": { "solid": { "color": "#B85450" } },
          "totalFill": { "solid": { "color": "#C9A961" } }
        }
      }]
    }
  }
}
```

- [ ] **Step 2: Copy shared page elements (header, logo, sidebar, sidebar_nav, footer)**

Copy the 5 files from `01_Overview/visuals/` to `02_GuV/visuals/`, then:
- In `header.json`: change page title to "GuV & Ertragslage".
- In each `nav_btn_*.json`: mark the "GuV" nav button as active by changing its `fillColor` to `#2E5C6E`.

- [ ] **Step 3: Create the remaining 5 visuals following the patterns from Task 12**

Use the patterns:
- KPI cards → Task 12 Step 5 pattern
- Line chart → similar to combo chart, `visualType: "lineChart"`, single Y projection
- Treemap → `visualType: "treemap"`, Category + Values
- Clustered bar → `visualType: "clusteredBarChart"`

Set titles: "GuV YoY-Vergleich", "Kostenstruktur", "Cost-Income-Ratio Trend", "Ergebnis YTD", "CIR aktuell".

- [ ] **Step 4: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/02_GuV/
git commit -m "feat(report): page 2 GuV & Ertragslage visuals"
```

---

## Task 14: Page 3 — Retail Banking

**Files:** create in `pages/03_Retail/visuals/`:
- Shared elements (header, logo, sidebar+nav [active=Retail], footer) — copy from Task 13, adjust.
- `kpi_neukunden.json`, `kpi_aktive_kunden.json`, `kpi_kontobestand.json`, `kpi_kreditvolumen.json` — 4 KPI cards row at y=110, h=110, w=270 each (x=260, 540, 820, 1100).
- `matrix_kohorten.json` (Matrix visual: rows = `DimCustomer.Altersgruppe`, columns = `DimDate.Jahr`, values = `Aktive Kunden`) — x=260, y=240, w=580, h=340.
- `stacked_products.json` (100% stacked column: `DimProduct.Produktkategorie` share by Jahr) — x=860, y=240, w=556, h=340.
- `map_kredite_region.json` (Filled map: `DimBranch.Region` colored by `Kreditvolumen Retail`) — x=260, y=600, w=580, h=280.
- `area_new_customers.json` (Area chart: `Neukunden LTM` monthly) — x=860, y=600, w=556, h=280.

**Interfaces:** consumes Aktive Kunden, Neukunden LTM, Kontobestand Retail, Kreditvolumen Retail; dims DimCustomer, DimDate, DimProduct, DimBranch.

- [ ] **Step 1: Copy shared elements + adjust active nav = Retail**
- [ ] **Step 2: Create 4 KPI cards using Task 12 Step 5 pattern**
- [ ] **Step 3: Create matrix visual** (`visualType: "pivotTable"` — has Rows/Columns/Values projections)
- [ ] **Step 4: Create stacked column** (`visualType: "columnChart"`, add `objects.dataPoint` with 100% stacking option)
- [ ] **Step 5: Create filled map** (`visualType: "filledMap"`)
- [ ] **Step 6: Create area chart** (`visualType: "areaChart"`)
- [ ] **Step 7: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/03_Retail/
git commit -m "feat(report): page 3 Retail Banking visuals"
```

---

## Task 15: Page 4 — Corporate Banking

**Files:** create in `pages/04_Corporate/visuals/`:
- Shared elements (active nav = Corporate).
- 3 KPI cards (Firmenkredit-Exposure, NPL-Quote, Top-20-Exposure) at y=110.
- `treemap_industries.json` (Treemap: `DimIndustry.Branche`, values = `Firmenkredit-Exposure`) — x=260, y=240, w=580, h=320.
- `heatmap_rating.json` (Matrix with conditional formatting: rows = `FactLoanPortfolio.Rating`, columns = maturity buckets, values = `Firmenkredit-Exposure`) — x=860, y=240, w=556, h=320.
- `table_top20.json` (Table: top 20 loans by exposure with columns Kunde, Branche, Rating, Restschuld) — x=260, y=580, w=580, h=300.
- `small_multiples_npl.json` (Line chart: `NPL-Quote` monthly, with small multiples by `DimIndustry.Branche` — top 4 industries) — x=860, y=580, w=556, h=300.

- [ ] **Step 1: Copy shared elements + active nav**
- [ ] **Step 2: Create 3 KPI cards**
- [ ] **Step 3: Create treemap** (`visualType: "treemap"`)
- [ ] **Step 4: Create heatmap matrix** (`visualType: "pivotTable"` with conditional formatting on values)
- [ ] **Step 5: Create top-20 table** (`visualType: "tableEx"`, add TopN filter)
- [ ] **Step 6: Create small-multiples line** (`visualType: "lineChart"` with `smallMultiples` projection)
- [ ] **Step 7: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/04_Corporate/
git commit -m "feat(report): page 4 Corporate Banking visuals"
```

---

## Task 16: Page 5 — Wealth Management

**Files:** create in `pages/05_Wealth/visuals/`:
- Shared elements (active nav = Wealth).
- 3 KPI cards (AuM, Netto-Zufluss AuM, AuM YTD).
- `area_aum_evolution.json` (Area chart: `AuM` monthly) — x=260, y=240, w=580, h=320.
- `sunburst_allocation.json` (Pie chart with detail — Power BI has no built-in sunburst; use hierarchical donut: outer = `DimSegment.Segment`, inner = `FactAuM.Anlageklasse`) — x=860, y=240, w=556, h=320. Actually, use `visualType: "pieChart"` with legend + details.
- `bar_advisor_ranking.json` (Bar chart top 15 advisors by `AuM`, sorted DESC) — x=260, y=580, w=580, h=300.
- `waterfall_quarterly_inflows.json` (Waterfall: `Netto-Zufluss AuM` by quarter) — x=860, y=580, w=556, h=300.

- [ ] **Step 1: Copy shared elements + active nav**
- [ ] **Step 2: Create 3 KPI cards**
- [ ] **Step 3: Create area chart**
- [ ] **Step 4: Create pie chart with detail hierarchy**
- [ ] **Step 5: Create bar ranking** (`visualType: "barChart"` with sort by value DESC + TopN filter = 15)
- [ ] **Step 6: Create waterfall**
- [ ] **Step 7: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/05_Wealth/
git commit -m "feat(report): page 5 Wealth Management visuals"
```

---

## Task 17: Page 6 — Risiko & Regulatorik

**Files:** create in `pages/06_Risiko/visuals/`:
- Shared elements (active nav = Risiko).
- `gauge_cet1.json` (Gauge: CET1-Quote, minimum 0, target 10.5% (regulatory floor), maximum 20%) — x=260, y=110, w=280, h=280.
- `gauge_lcr.json` (Gauge: LCR, minimum 0, target 1.0 (100%), maximum 2.0) — x=560, y=110, w=280, h=280.
- `gauge_nsfr.json` (Gauge: NSFR, target 1.0, max 1.5) — x=860, y=110, w=280, h=280.
- `card_rwa.json` KPI x=1160, y=110, w=256, h=140.
- `card_rwa_dichte.json` KPI x=1160, y=250, w=256, h=140.
- `line_cet1_trend.json` (Line: CET1-Quote over time + reference line at 10.5%) — x=260, y=410, w=580, h=460.
- `line_lcr_nsfr_trend.json` (Line: LCR & NSFR over time on same axis) — x=860, y=410, w=556, h=210.
- `matrix_risk_heatmap.json` (Matrix: rows=`DimSegment.Segment`, columns=`DimDate.Jahr`, values=`NPL-Quote` with color scale) — x=860, y=630, w=556, h=240.

- [ ] **Step 1: Copy shared elements + active nav**
- [ ] **Step 2: Create 3 gauges** (`visualType: "gauge"` with min/max/target/value projections)
- [ ] **Step 3: Create 2 KPI cards**
- [ ] **Step 4: Create CET1 line with reference line** (line chart + `analytics.constantLine`)
- [ ] **Step 5: Create dual line chart**
- [ ] **Step 6: Create matrix heatmap** (`visualType: "pivotTable"` with color-scale on values)
- [ ] **Step 7: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/06_Risiko/
git commit -m "feat(report): page 6 Risiko & Regulatorik visuals"
```

---

## Task 18: Page 7 — Details & Drill-Through

**Files:** create in `pages/07_Details/visuals/`:
- Shared elements (active nav = Details).
- `drill_context.json` (Textbox showing drill-through source context — "Kunde: <name>" / "Filiale: <name>") — x=260, y=110, w=1156, h=60.
- `slicer_segment.json`, `slicer_year.json`, `slicer_channel.json` (3 slicer buttons) — x=260, y=190, each w=380, h=80.
- `table_transactions.json` (Table with columns Datum, Kunde, Produkt, Filiale, Kanal, Betrag) — x=260, y=290, w=1156, h=580.

**Drill-through fields:** on this page, add `filterConfig.pageBinding.drillthrough = ["DimCustomer.Kunde", "DimBranch.Filiale"]` (already declared in Task 11 Step 8).

- [ ] **Step 1: Copy shared elements + active nav**
- [ ] **Step 2: Create drill context textbox**
- [ ] **Step 3: Create 3 slicers** (`visualType: "slicer"`, orientation "horizontal", mode "buttons")
- [ ] **Step 4: Create table** (`visualType: "tableEx"` with 6 column projections)
- [ ] **Step 5: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/pages/07_Details/
git commit -m "feat(report): page 7 Details & Drill-Through visuals"
```

---

## Task 19: Bookmarks — Sidebar Toggle, Reset Filters, Cross-page Sync

**Files:**
- Create: `src/AurumBank/AurumBank.Report/definition/bookmarks/sidebar_collapsed.json`
- Create: `src/AurumBank/AurumBank.Report/definition/bookmarks/sidebar_expanded.json`
- Create: `src/AurumBank/AurumBank.Report/definition/bookmarks/reset_filters.json`
- Modify: page json files to sync `slicer_period` across pages (add `filterConfig` with `syncSlicerGroup: "PeriodSync"`).
- Create toggle button on every page (sidebar_toggle.json in each page's visuals folder).

**Interfaces:** consumes existing visuals; produces bookmarks that hide/show sidebar visuals and reset all page-level filters.

- [ ] **Step 1: Create `sidebar_collapsed.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/1.0.0/schema.json",
  "displayName": "Sidebar zuklappen",
  "name": "sidebar_collapsed",
  "options": { "targetVisualNames": ["sidebar_bg", "nav_btn_overview", "nav_btn_guv", "nav_btn_retail", "nav_btn_corporate", "nav_btn_wealth", "nav_btn_risiko", "nav_btn_details"] },
  "explorationState": {
    "sections": {
      "01_Overview": {
        "visualContainers": {
          "sidebar_bg": { "singleVisual": { "display": { "mode": "hidden" } } },
          "nav_btn_overview": { "singleVisual": { "display": { "mode": "hidden" } } }
        }
      }
    }
  }
}
```

(Add similar entries for every page and every nav button.)

- [ ] **Step 2: Create `sidebar_expanded.json`**

Same shape as collapsed but `"mode": "visible"` for all sidebar visuals.

- [ ] **Step 3: Create `reset_filters.json`**

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/1.0.0/schema.json",
  "displayName": "Filter zurücksetzen",
  "name": "reset_filters",
  "options": { "suppressData": false, "suppressActiveSection": true },
  "explorationState": { "filters": [] }
}
```

- [ ] **Step 4: Add sidebar_toggle button visual to each page**

At x=20, y=850, w=200, h=30, action.type = "Bookmark", bookmark = "sidebar_collapsed" (or "sidebar_expanded" — the button toggles by swapping on click). Text: "▶ Menü zuklappen".

- [ ] **Step 5: Sync period slicer across pages**

Modify `pages.json` (or each page's `slicer_period.json`) to set `syncSlicerGroup: "AurumPeriod"` and `filterConfig.slicerSyncGroup.applyToAllPages: true`.

- [ ] **Step 6: Commit**

```bash
git add src/AurumBank/AurumBank.Report/definition/bookmarks/ \
        src/AurumBank/AurumBank.Report/definition/pages/*/visuals/sidebar_toggle.json
git commit -m "feat(report): bookmarks (sidebar toggle, reset filters) and cross-page slicer sync"
```

---

## Task 20: Documentation

**Files:**
- Modify: `README.md` (already stub from Task 1)
- Create: `docs/README.md`
- Create: `docs/data-model.md`
- Create: `docs/measures-glossary.md`

**Interfaces:** consumes nothing new; documents everything built.

- [ ] **Step 1: Expand top-level `README.md`**

Replace with:

```markdown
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

See [docs/README.md](docs/README.md) for the full walkthrough including data model, measure glossary, design system, and page-by-page breakdown.
```

- [ ] **Step 2: Create `docs/README.md`**

Full user documentation: architecture overview, how the PBIP folder maps to Power BI concepts, how to refresh, how the Medallion layers work, links to `data-model.md` and `measures-glossary.md`, and description of each of the 7 report pages.

- [ ] **Step 3: Create `docs/data-model.md`**

Star-schema diagram (ASCII or Mermaid), table-by-table column reference, relationships listed with cardinality and direction, walkthrough of the Bronze/Silver/Gold expressions with a specific example (e.g. `bronze_Customers → silver_Customers → DimCustomer` showing exactly what each layer does).

- [ ] **Step 4: Create `docs/measures-glossary.md`**

Every measure listed with: display name, folder, DAX code, plain-German explanation, and an example scenario. Grouped by display folder.

- [ ] **Step 5: Commit**

```bash
git add README.md docs/README.md docs/data-model.md docs/measures-glossary.md
git commit -m "docs: add comprehensive README, data-model, and measures glossary"
```

---

## Task 21: Manual Smoke Test in Power BI Desktop

This is a manual step for the user. The plan cannot automate opening Power BI Desktop.

- [ ] **Step 1: Open the PBIP**

Double-click `src/AurumBank/AurumBank.pbip`. Power BI Desktop should open showing the model view.

- [ ] **Step 2: Refresh the data**

Home → Refresh. Wait for Power Query to load all sheets. No red error banners expected.

- [ ] **Step 3: Verify semantic model**

Model view: 13 tables visible (8 dims + 5 facts + `_Measures`). Relationships lines match the spec (star schema shape).

- [ ] **Step 4: Verify each page**

Click through pages 1–7. Every visual renders (no red X). KPI values are non-zero and non-blank. Cross-filtering works when clicking a segment slice on Overview.

- [ ] **Step 5: Test bookmarks**

Sidebar collapse/expand button toggles the sidebar. Reset-filters button clears all slicers.

- [ ] **Step 6: Test drill-through**

Right-click on a customer name in Retail → "Drillthrough" → "Details" — Details page opens filtered to that customer.

- [ ] **Step 7: Sign off**

If any step fails, file a note in `docs/known-issues.md` and iterate. Otherwise, tag the commit:

```bash
git tag -a v1.0 -m "Aurum Bank Demo — v1.0 release"
```

---

## Self-Review Notes

**Spec coverage check:**
- ✅ Excel dummy data (Task 2–4)
- ✅ Medallion in Power Query (Task 6 + Task 7 Step 3, expressions.tmdl)
- ✅ Star schema (Task 7, 8, 9)
- ✅ DAX measures (Task 10)
- ✅ 7-page report (Tasks 12–18)
- ✅ Sidebar menu, bookmarks (Task 19)
- ✅ Custom theme JSON, logo SVG (Task 5)
- ✅ German frontend / English code (Global Constraints + column display names throughout)
- ✅ Documentation (Task 20)

**Known limitations of this plan:**
- Report visual tasks (12–18) use a pattern-based approach rather than fully-written JSON for every file. This is deliberate — PBIR JSON is verbose and mostly repetitive; providing all patterns + coordinates gives the implementer the tools without doubling the plan length. When implementing, keep the JSON schema URL constant across all files.
- PBIR JSON format is evolving. If Power BI Desktop rejects a visual after Task 12, open a blank PBIP in Desktop, add the same visual manually, save, and copy the resulting JSON structure as canonical. Apply the same fixup to subsequent visual tasks.
