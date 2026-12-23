# Data dictionary - OMNI Solar Cycle 24 (24.txt), parsed v0

Source: NASA OMNIWeb Plus, omni2 hourly listing, 2008-01-04 to 2019-12-31 (see data/raw/manifest.json).
Generated from `src/config.py` - edit the table there, not here.

## Project scope (decided 2026-12-20)
- Targets: **Dst (main)** and **F10.7 (second)**. Kp and Ap are not used.
- Main resolution: **daily**. The hourly table is kept as an optional extension and to label storms.
- Data: Solar Cycle 24 only. Replication window (paper length): 2009-01-01 to 2014-08-21.

## A. Hourly table (data/interim/omni_hourly_v0.csv)
Index `time_utc`: built from YEAR, DOY, HR; hourly, UTC, 105,120 rows, no gaps or duplicates.
[Verify] Whether the OMNI hourly value is stamped at the start or the centre of the averaging hour.

| Variable | File column | Description | Unit | Fill code (= missing) | Role | Note |
|---|---|---|---|---|---|---|
| b_scalar | 1 | Scalar B, magnitude of the IMF | nT | 999.9 | input |  |
| bz_gsm | 2 | Bz, north-south IMF component (GSM) | nT | 999.9 | input (key driver) |  |
| temperature | 3 | Solar wind plasma temperature | K | 1e+07 | input |  |
| density | 4 | Solar wind proton density | cm^-3 | 999.9 | input |  |
| speed | 5 | Solar wind plasma speed | km/s | 9999 | input |  |
| pressure | 6 | Flow (dynamic) pressure | nPa | 99.99 | input | [Verify] unit not in file header; internal check in quality report |
| ey | 7 | Electric field Ey (header says 'E electric field') | mV/m | 999.99 | input (key driver) | [Verify] unit not in file header; internal check in quality report |
| dst | 8 | Dst index | nT | none | TARGET 1 (main) | Main target |
| f107 | 9 | F10.7 solar radio flux | sfu | 999.9 | TARGET 2 (second) | Second target. One value per day, repeated hourly in the file |

### Fill codes
| Variable | Fill code in file | Our treatment |
|---|---|---|
| b_scalar | 999.9 | converted to NaN (no interpolation in v0) |
| bz_gsm | 999.9 | converted to NaN (no interpolation in v0) |
| temperature | 1e+07 | converted to NaN (no interpolation in v0) |
| density | 999.9 | converted to NaN (no interpolation in v0) |
| speed | 9999 | converted to NaN (no interpolation in v0) |
| pressure | 99.99 | converted to NaN (no interpolation in v0) |
| ey | 999.99 | converted to NaN (no interpolation in v0) |
| f107 | 999.9 | converted to NaN (no interpolation in v0) |

Dst has no fill code in this file and no missing values. Dst is never edited.

## B. Daily table (data/interim/omni_daily_v0.csv) - main dataset
4,380 UTC days. Built by `src/build_daily.py` from the hourly table.

| Column | Meaning | Unit |
|---|---|---|
| date_utc | UTC calendar day (index) | date |
| b_scalar, bz_gsm, temperature, density, speed, pressure, ey | Daily mean of the valid hourly values; NaN if fewer than 18 valid hours | as hourly table |
| dst | Daily mean of the 24 hourly Dst values (TARGET 1, main) | nT |
| dst_min | Lowest hourly Dst of the day (labels storm days; daily mean hides peaks) | nT |
| f107 | Daily F10.7 value (TARGET 2); NaN on days it is missing | sfu |
| valid_hours_min | Smallest number of valid hours among the 7 solar-wind variables that day | hours (0-24) |
| storm_hour_le_m50 / storm_hour_le_m100 | 1 if any hourly Dst of the day is <= -50 / <= -100 nT, else 0 | 0/1 |

Rules: no interpolation in v0. The 18-hour validity rule is [Decide] D10.
Storm flags use HOURLY Dst, so a day with a short, strong storm is still flagged even though its daily mean looks mild.

## C. Clean daily table (data/processed/daily_clean_v1.csv) - Phase 2, step 1
Built by `src/clean_daily.py` from table B. Rules R1-R6 are in that file's header.

| Column | Meaning | Unit |
|---|---|---|
| all columns of table B | Same meaning. The 7 solar-wind columns are forward-filled for at most 1 day(s); Dst is never edited | as table B |
| f107 | F10.7 as TARGET: raw, never filled (missing days stay NaN) | sfu |
| f107_in | F10.7 as INPUT for Dst models: forward-filled copy | sfu |
| n_filled | Number of cells filled in this row (7 solar-wind + f107_in) | count |
| complete_inputs | 1 if all 7 solar-wind columns and f107_in are present after filling, else 0 (row excluded from model tables) | 0/1 |
| f107_target_ok | 1 if the F10.7 target exists that day, else 0 | 0/1 |

## D. Supervised tables (data/processed/sup_<target>_h<H>_l2.csv) - Phase 2, step 2
Built by `src/dataset.py`. Targets dst and f107; horizons 1, 2, 3 days. Dst models also use f107_in as an input; F10.7 models use only solar-wind inputs plus their own past values.

| Column | Meaning | Unit |
|---|---|---|
| origin_date (index) | Forecast origin = last day whose data is known | date |
| target_date | origin + horizon (1, 2 or 3 days): the day being forecast | date |
| y | Target value on target_date (daily mean Dst, or daily F10.7) | nT / sfu |
| <variable>_lag0, _lag1 | Input on the origin day and the day before (2 lags = the paper's delays 1:2) | as table B |
| y_lag0, y_lag1 | The target's own past values on the origin day and the day before (NARX feedback) | nT / sfu |
| label_dst_min, label_storm50, label_storm100 | SCORING ONLY, from the target day: lowest hourly Dst; 1 if any hour <= -50 / -100 nT. Never features | nT / 0-1 |

## Conventions
- Missing values are NaN. Dst is integer nT in the hourly table.
- F10.7 as target: only its own past values may be used as inputs (same-day F10.7 would be the answer itself).
