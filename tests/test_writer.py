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
