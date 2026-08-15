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
