# Data Generation for Demo Reports

Generating realistic-looking demo data for a Power BI report. Aurum Bank uses this pattern to produce 15k customers, 75k transactions, 42k loan snapshots, deterministically, in under 30 seconds.

## Design Principles

1. **Deterministic** — same seed → byte-identical output. Enables git-versioned data (`data/*.xlsx` in repo).
2. **Layered generation** — dimensions first, then facts that reference dimensions.
3. **Realistic pools** — hand-curated German names, cities, industries beat Faker's generic output.
4. **Baked-in macro narrative** — trends should tell a real story (rate hike, market drawdown, recovery) so screenshots are compelling.

## Structure

```
src/generate_data/
├── __init__.py
├── __main__.py              # Entry: `python -m generate_data`
├── config.py                # Constants (seed, dates, volumes)
├── name_pools.py            # Static German names, cities, products
├── dimensions.py            # Dim builders (customers, branches, employees, products)
├── facts.py                 # Fact builders (transactions, loans, AuM, GL, risk)
└── writer.py                # Excel multi-sheet writer
```

## Config Pattern

```python
# config.py
from datetime import date
from pathlib import Path

SEED: int = 42
START_DATE: date = date(2021, 1, 1)
END_DATE: date = date(2025, 12, 31)
AS_OF_DATE: date = date(2025, 12, 31)   # Static anchor for report

N_CUSTOMERS: int = 15_000
N_BRANCHES: int = 25
N_EMPLOYEES: int = 180

OUTPUT_PATH: Path = Path(__file__).resolve().parents[2] / "data" / "MyBank_RawData.xlsx"
```

## Single RNG Pattern

Thread ONE `np.random.default_rng(SEED)` through the pipeline. Every generator consumes from it in a fixed order — that guarantees reproducibility.

```python
# __main__.py
import numpy as np
from . import config, dimensions, facts, writer

rng = np.random.default_rng(config.SEED)

# Dimensions first (some consume rng)
segments = dimensions.build_segments()
industries = dimensions.build_industries()
products = dimensions.build_products()
branches = dimensions.build_branches(rng)               # consumes ~25 draws
employees = dimensions.build_employees(rng, branches)   # consumes ~180 draws
customers = dimensions.build_customers(rng, branches, industries)  # 15k draws

# Facts consume LOTS of rng draws
accounts = facts.build_accounts(rng, customers, products)
transactions = facts.build_transactions(rng, accounts, products, customers)
loans = facts.build_loan_portfolio(rng, customers, products)
aum = facts.build_aum_snapshots(rng, customers, employees)
gl = facts.build_general_ledger(rng, gl_accounts)
risk = facts.build_risk_metrics(rng)

writer.write_excel({
    "Segments": segments,
    "Customers": customers,
    ...
    "RiskMetrics": risk,
}, config.OUTPUT_PATH)
```

## Realistic Names — Static Pools Beat Faker

```python
# name_pools.py — small excerpt
FIRST_NAMES_M = [
    "Alexander", "Andreas", "Benjamin", "Christian", "Daniel", "Fabian",
    "Felix", "Florian", "Frank", "Hans", "Jan", "Jens", ...
]
FIRST_NAMES_F = [
    "Andrea", "Angelika", "Anja", "Anke", "Anna", "Barbara", "Beate",
    "Birgit", "Bettina", "Carolin", "Christina", "Claudia", ...
]
LAST_NAMES = [
    "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer",
    "Wagner", "Becker", "Schulz", "Hoffmann", "Schäfer", "Koch", ...
]

# Cities with real lat/lon for map visuals
CITIES = [
    ("Berlin",       "Berlin",              52.5200, 13.4050),
    ("Hamburg",      "Hamburg",             53.5511,  9.9937),
    ("München",      "Bayern",              48.1351, 11.5820),
    ...
]
```

Curated pools produce diverse but plausible names. Faker often clusters weirdly.

## Corporate Names

```python
def _generate_customer_name(rng, is_corporate):
    if is_corporate:
        root = rng.choice(COMPANY_ROOTS)       # "Bavaria", "Meridian", "Alpen"
        suffix = rng.choice(COMPANY_SUFFIXES)  # "Industries", "Consulting", "Chemie"
        legal = rng.choice(LEGAL_FORMS)        # "GmbH", "AG", "GmbH & Co. KG"
        return f"{root} {suffix} {legal}"
    else:
        first = rng.choice(FIRST_NAMES_F if rng.random() < 0.5 else FIRST_NAMES_M)
        last = rng.choice(LAST_NAMES)
        return f"{first} {last}"
```

## Baked-in Macro Narrative

Real reports show narrative:

```python
def _macro_rate_curve():
    """ECB-like short rate: 0% until 2022-06, ramps to 4% by 2023-09,
    holds, eases to 3% by 2025-12."""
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
```

Then use the curve to scale flow values:
```python
for snap_end in MONTH_ENDS:
    rate = RATE_CURVE[snap_end.replace(day=1)]
    for _, acc in gl_accounts.iterrows():
        if acc["Kategorie"] == "Interest Income":
            factor = 0.6 + rate * 20    # Interest income scales with rate
```

## Stress Windows for Credit Risk

```python
stress = 1.0
if pd.Timestamp("2023-07-01") <= snap_end < pd.Timestamp("2024-04-01"):
    stress = 2.5   # NPL peak in 2023-Q3 to 2024-Q1
is_npl = bool(rng.random() < base_pd * stress)
```

## Snapshot Facts (Monthly Loan Portfolio)

For balance-sheet-like facts, generate ONE row per loan per month:

```python
loans_df = <initial loan universe>

snapshots = []
for snap_end in MONTH_ENDS:
    for _, loan in loans_df.iterrows():
        if snap_end < loan["OriginationDate"] or snap_end > loan["MaturityDate"]:
            continue    # loan not active yet or already matured
        elapsed = (snap_end - loan["OriginationDate"]).days
        total_days = (loan["MaturityDate"] - loan["OriginationDate"]).days
        outstanding = loan["OriginalAmount"] * (1 - elapsed/total_days * 0.9)
        snapshots.append({
            "LoanKey": loan["LoanKey"],
            "SnapshotDate": snap_end.date(),
            "OutstandingAmount": round(outstanding, 2),
            "IsNonPerforming": <stochastic>,
            ...
        })
```

This produces `n_loans × 60 months` rows. Power BI's [snapshot-vs-flow measure patterns](dax-measure-patterns.md#pattern-1-snapshot-vs-flow--balance-sheet-items-need-latest-only) then correctly show the "latest snapshot" number.

## Excel Writer

```python
# writer.py
import pandas as pd
from pathlib import Path

SHEET_ORDER = ["Segments", "Industries", "Products", "GLAccounts",
               "Branches", "Employees", "Customers", "Accounts",
               "Transactions", "LoanPortfolio", "AuMSnapshots",
               "GeneralLedger", "RiskMetrics"]

def write_excel(sheets: dict[str, pd.DataFrame], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = {name: sheets[name] for name in SHEET_ORDER if name in sheets}
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        for name, df in ordered.items():
            df.to_excel(w, sheet_name=name, index=False)
```

Keep sheets plain (no styling) so Power Query has an easy time parsing them.

## Testing

Every dimension and fact builder gets a pytest that verifies:
- Determinism: two calls with same seed produce `df1.equals(df2)`
- Shape: expected row count and columns
- Business rules: NPL rate higher in stress window, dates within range, etc.

```python
def test_customers_deterministic():
    rng1 = np.random.default_rng(config.SEED)
    branches = dimensions.build_branches(rng1)
    industries = dimensions.build_industries()
    df1 = dimensions.build_customers(rng1, branches, industries)

    rng2 = np.random.default_rng(config.SEED)
    branches2 = dimensions.build_branches(rng2)
    df2 = dimensions.build_customers(rng2, branches2, industries)

    assert df1.equals(df2)
```

## Runtime & Size Targets

For a demo report to feel snappy in Desktop:
- Excel file **< 15 MB** (loads in seconds)
- Data generation **< 60 seconds** on modern laptop
- ~15k customers, ~50-100k transactions, 5 years of monthly snapshots

For real analytical work, use tens of millions of rows in a real database with DirectQuery — but that's a different design pattern.
