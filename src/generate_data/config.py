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
