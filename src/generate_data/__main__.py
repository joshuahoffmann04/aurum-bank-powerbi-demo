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
