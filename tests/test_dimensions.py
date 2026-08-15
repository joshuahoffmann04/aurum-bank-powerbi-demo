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
