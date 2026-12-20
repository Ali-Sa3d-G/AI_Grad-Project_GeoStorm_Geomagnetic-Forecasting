"""Day 3: generate docs/data_dictionary.md and the fill-code table from src/config.py.

Run:  python -m src.data_dictionary
"""
import pandas as pd
from src.config import DOCS_DIR, VARIABLES
from src.data_io import md_table

UNIT_NOTES = {
    "pressure": "[Verify] unit not in file header; internal check in quality report",
    "ey": "[Verify] unit not in file header; internal check in quality report",
}


def main():
    DOCS_DIR.mkdir(exist_ok=True)
    rows = [{"Variable": v.name, "File column": v.file_col, "Description": v.description,
             "Unit": v.unit, "Fill code (= missing)": "none" if v.fill is None else f"{v.fill:g}",
             "Role": v.role, "Note": UNIT_NOTES.get(v.name, "")} for v in VARIABLES]
    fill = pd.DataFrame([{"Variable": v.name, "Fill code in file": f"{v.fill:g}",
                          "Our treatment": "converted to NaN (no interpolation in v0)"}
                         for v in VARIABLES if v.fill is not None])
    text = f"""# Data dictionary - OMNI hourly, Solar Cycle 24 (24.txt), parsed v0

Source: NASA OMNIWeb Plus, omni2 hourly listing, 2008-01-04 to 2019-12-31 (see data/raw/manifest.json).
Generated from `src/config.py` - edit the table there, not here.

## Time index
- Column `time_utc`: built from YEAR, DOY, HR; hourly, UTC, 105,120 rows, no gaps or duplicates.
- [Verify] Whether the OMNI hourly value is stamped at the start or the centre of the averaging hour (check OMNI documentation).

## Variables
{md_table(pd.DataFrame(rows))}

## Fill codes
{md_table(fill)}

Dst has no fill code in this file and no missing values. Dst is never edited.

## Conventions
- Missing values are NaN in `data/interim/omni_hourly_v0.csv`.
- Dst is stored as integer nT; all other variables as floats.
- Kp and Ap are not in this file. They come with the extended download (see docs/extended_download_guide.md).
  [Verify] OMNI stores Kp multiplied by 10 (27 means 2.7).
"""
    (DOCS_DIR / "data_dictionary.md").write_text(text)
    print("Wrote docs/data_dictionary.md")


if __name__ == "__main__":
    main()
