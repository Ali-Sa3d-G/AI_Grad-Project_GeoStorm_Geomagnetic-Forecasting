"""Day 3: generate docs/data_dictionary.md (hourly + daily) from src/config.py.

Run:  python -m src.data_dictionary
"""
import pandas as pd
from src.config import (DOCS_DIR, MIN_VALID_HOURS_PER_DAY, REPLICATION_WINDOW, VARIABLES)
from src.data_io import md_table

UNIT_NOTES = {
    "pressure": "[Verify] unit not in file header; internal check in quality report",
    "ey": "[Verify] unit not in file header; internal check in quality report",
    "f107": "Second target. One value per day, repeated hourly in the file",
    "dst": "Main target",
}


def main():
    DOCS_DIR.mkdir(exist_ok=True)
    rows = [{"Variable": v.name, "File column": v.file_col, "Description": v.description,
             "Unit": v.unit, "Fill code (= missing)": "none" if v.fill is None else f"{v.fill:g}",
             "Role": v.role, "Note": UNIT_NOTES.get(v.name, "")} for v in VARIABLES]
    fill = pd.DataFrame([{"Variable": v.name, "Fill code in file": f"{v.fill:g}",
                          "Our treatment": "converted to NaN (no interpolation in v0)"}
                         for v in VARIABLES if v.fill is not None])
    daily = pd.DataFrame([
        {"Column": "date_utc", "Meaning": "UTC calendar day (index)", "Unit": "date"},
        {"Column": "b_scalar, bz_gsm, temperature, density, speed, pressure, ey",
         "Meaning": f"Daily mean of the valid hourly values; NaN if fewer than {MIN_VALID_HOURS_PER_DAY} valid hours",
         "Unit": "as hourly table"},
        {"Column": "dst", "Meaning": "Daily mean of the 24 hourly Dst values (TARGET 1, main)", "Unit": "nT"},
        {"Column": "dst_min", "Meaning": "Lowest hourly Dst of the day (labels storm days; daily mean hides peaks)", "Unit": "nT"},
        {"Column": "f107", "Meaning": "Daily F10.7 value (TARGET 2); NaN on days it is missing", "Unit": "sfu"},
        {"Column": "valid_hours_min", "Meaning": "Smallest number of valid hours among the 7 solar-wind variables that day", "Unit": "hours (0-24)"},
        {"Column": "storm_hour_le_m50 / storm_hour_le_m100",
         "Meaning": "1 if any hourly Dst of the day is <= -50 / <= -100 nT, else 0", "Unit": "0/1"},
    ])
    text = f"""# Data dictionary - OMNI Solar Cycle 24 (24.txt), parsed v0

Source: NASA OMNIWeb Plus, omni2 hourly listing, 2008-01-04 to 2019-12-31 (see data/raw/manifest.json).
Generated from `src/config.py` - edit the table there, not here.

## Project scope (decided 2026-12-20)
- Targets: **Dst (main)** and **F10.7 (second)**. Kp and Ap are not used.
- Main resolution: **daily**. The hourly table is kept as an optional extension and to label storms.
- Data: Solar Cycle 24 only. Replication window (paper length): {REPLICATION_WINDOW[0]} to {REPLICATION_WINDOW[1]}.

## A. Hourly table (data/interim/omni_hourly_v0.csv)
Index `time_utc`: built from YEAR, DOY, HR; hourly, UTC, 105,120 rows, no gaps or duplicates.
[Verify] Whether the OMNI hourly value is stamped at the start or the centre of the averaging hour.

{md_table(pd.DataFrame(rows))}

### Fill codes
{md_table(fill)}

Dst has no fill code in this file and no missing values. Dst is never edited.

## B. Daily table (data/interim/omni_daily_v0.csv) - main dataset
4,380 UTC days. Built by `src/build_daily.py` from the hourly table.

{md_table(daily)}

Rules: no interpolation in v0. The {MIN_VALID_HOURS_PER_DAY}-hour validity rule is [Decide] D10.
Storm flags use HOURLY Dst, so a day with a short, strong storm is still flagged even though its daily mean looks mild.

## Conventions
- Missing values are NaN. Dst is integer nT in the hourly table.
- F10.7 as target: only its own past values may be used as inputs (same-day F10.7 would be the answer itself).
"""
    (DOCS_DIR / "data_dictionary.md").write_text(text)
    print("Wrote docs/data_dictionary.md")


if __name__ == "__main__":
    main()
