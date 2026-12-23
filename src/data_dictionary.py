"""Day 3: generate docs/data_dictionary.md (hourly + daily) from src/config.py.

Run:  python -m src.data_dictionary
"""
import pandas as pd
from src.config import (DOCS_DIR, MAX_FILL_DAYS, MIN_VALID_HOURS_PER_DAY, REPLICATION_WINDOW, VARIABLES)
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
    clean = pd.DataFrame([
        {"Column": "all columns of table B", "Meaning": f"Same meaning. The 7 solar-wind columns are forward-filled for at most {MAX_FILL_DAYS} day(s); Dst is never edited", "Unit": "as table B"},
        {"Column": "f107", "Meaning": "F10.7 as TARGET: raw, never filled (missing days stay NaN)", "Unit": "sfu"},
        {"Column": "f107_in", "Meaning": "F10.7 as INPUT for Dst models: forward-filled copy", "Unit": "sfu"},
        {"Column": "n_filled", "Meaning": "Number of cells filled in this row (7 solar-wind + f107_in)", "Unit": "count"},
        {"Column": "complete_inputs", "Meaning": "1 if all 7 solar-wind columns and f107_in are present after filling, else 0 (row excluded from model tables)", "Unit": "0/1"},
        {"Column": "f107_target_ok", "Meaning": "1 if the F10.7 target exists that day, else 0", "Unit": "0/1"},
    ])
    sup = pd.DataFrame([
        {"Column": "origin_date (index)", "Meaning": "Forecast origin = last day whose data is known", "Unit": "date"},
        {"Column": "target_date", "Meaning": "origin + horizon (1, 2 or 3 days): the day being forecast", "Unit": "date"},
        {"Column": "y", "Meaning": "Target value on target_date (daily mean Dst, or daily F10.7)", "Unit": "nT / sfu"},
        {"Column": "<variable>_lag0, _lag1", "Meaning": "Input on the origin day and the day before (2 lags = the paper's delays 1:2)", "Unit": "as table B"},
        {"Column": "y_lag0, y_lag1", "Meaning": "The target's own past values on the origin day and the day before (NARX feedback)", "Unit": "nT / sfu"},
        {"Column": "label_dst_min, label_storm50, label_storm100", "Meaning": "SCORING ONLY, from the target day: lowest hourly Dst; 1 if any hour <= -50 / -100 nT. Never features", "Unit": "nT / 0-1"},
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

## C. Clean daily table (data/processed/daily_clean_v1.csv) - Phase 2, step 1
Built by `src/clean_daily.py` from table B. Rules R1-R6 are in that file's header.

{md_table(clean)}

## D. Supervised tables (data/processed/sup_<target>_h<H>_l2.csv) - Phase 2, step 2
Built by `src/dataset.py`. Targets dst and f107; horizons 1, 2, 3 days. Dst models also use f107_in as an input; F10.7 models use only solar-wind inputs plus their own past values.

{md_table(sup)}

## Conventions
- Missing values are NaN. Dst is integer nT in the hourly table.
- F10.7 as target: only its own past values may be used as inputs (same-day F10.7 would be the answer itself).
"""
    (DOCS_DIR / "data_dictionary.md").write_text(text)
    print("Wrote docs/data_dictionary.md")


if __name__ == "__main__":
    main()
