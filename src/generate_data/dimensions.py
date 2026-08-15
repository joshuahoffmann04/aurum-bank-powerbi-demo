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
