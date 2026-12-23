# Phase 2 - Data cleaning, features and exploration (Dec 23-25, compressed for the Jan 8 deadline)

Deadline D5 = Jan 8: Phase 2 now takes 3 days; see docs/schedule_to_jan8.md. Roles (default D7): Member A = Ali (data, features), Member B = Mennatollah (splits, evaluation); EDA shared.

## Goal
By the end of Week 3 we have a clean daily dataset (v1), leakage-safe model tables for both targets, a documented feature list, split and scaling tools that are tested, and an EDA notebook whose findings are written down.

## Steps
| Step | Day | Task | Output | Lead |
|---|---|---|---|---|
| 1 | Dec 23 | **Clean the daily table** (rules R1-R6, decision D16) | data/processed/daily_clean_v1.csv + log | A |
| 2 | Dec 23-24 | **Build the supervised table**: one row per forecast day, inputs from earlier days only; horizons 1, 2, 3 days; both targets; leakage test | src/dataset.py, tables in data/processed | A |
| 3 | Dec 24 | **Features**: southward Bz, lags, rolling means; F10.7 as input only for Dst models; feature list with formula and unit | src/features.py, docs/feature_list.md | A |
| 4 | Dec 24 | **Splits and scaling tools**: Split A (full and window), Split B (yearly expanding), scaler fitted on training only; tests | src/splits.py, tests | B |
| 5 | Dec 25 | **EDA notebook(s)** for both targets (sections below) | notebooks/01_eda.ipynb, figures in results/ | A + B |
| 6 | Dec 25 | **Phase 2 review and sign-off**: findings summary, update checklist/decisions, report | docs/phase2_report.md | both |

## Step 1 in detail - clean the daily table
Purpose: turn omni_daily_v0 (parsed, with gaps) into a table that can be used for models, without changing the truth.
Run: `python -m src.clean_daily`  (also runs inside `python -m src.run_all`).

Rules
- R1 Dst is never edited. R2 F10.7 as a target is never edited (missing days stay NaN and are skipped when scoring).
- R3 Input gaps are filled with the last known value for at most MAX_FILL_DAYS (D16, default 1 day). Forward fill only looks back; interpolation would use tomorrow's value, which is leakage in a forecast.
- R4 Longer gaps stay NaN; the row is marked complete_inputs = 0 and excluded from model tables.
- R5 Values outside generous physical limits are counted, never deleted. R6 Every row records n_filled and complete_inputs.

Expected result (default 1 day): 88 of 111 missing cells filled; 11 rows (0.25%) with incomplete inputs, 4 of them in the window; F10.7 target missing on 5 days; 0 values out of range; rerun gives an identical file.
Sensitivity: `python -m src.clean_daily --max-fill-days 2` gives 105 filled and 3 incomplete rows (run it once, then run the default again).

## Step 5 EDA notebook contents (plan; core = items 1-5 and 7, the rest only if time)
1 Overview of all series per year. 2 Target distributions; storm days. 3 Autocorrelation of both targets to 30 days (compare with the paper's Figure 4 claim). 4 Correlation of each input with the NEXT-day target at lags 1-5 days. 5 Storm composites around storm onset (hourly catalogue). 6 Solar-cycle dependence (annual F10.7 vs storm counts). 7 Does F10.7 relate to the solar-wind inputs (expected: little [Verify])? 8 Missing-data patterns. 9 Findings and what they mean for features.

## Definition of done - Phase 2
- Clean data v1 comes from a script; a rerun is identical; targets never filled.
- Model tables pass the leakage test (no row uses information from its own target day or later).
- Feature list documents every feature (formula, unit, reason).
- Splits tested: chronological, no overlap; scaler fitted on training only.
- EDA notebook runs top to bottom; every figure states units and N; findings written in docs.
