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
