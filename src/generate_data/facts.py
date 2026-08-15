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
            tx_date = pd.Timestamp(config.START_DATE + timedelta(days=day_offset))
            if tx_date < pd.Timestamp(acct["OpenedDate"]):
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
