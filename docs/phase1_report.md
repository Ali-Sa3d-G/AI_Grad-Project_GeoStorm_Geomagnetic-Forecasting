# Phase 1 report - Setup and data foundation (updated 2026-12-20 for the new scope)

Team: Ali Saad + Mennatollah · Status: **everything that can be done from our file is done; open items below need the team.**
Scope: see docs/scope_change_2026-12-20.md (targets Dst + F10.7, daily main data, Cycle 24 only, replication window 2009-01-01 to 2014-08-21).

## 1. Deliverables
| Deliverable (Master Document 9.2) | Status | File |
|---|---|---|
| Repository with README and environment file | Done (push to GitHub) | README.md, requirements.txt |
| Parsed hourly dataset, raw untouched | Done | data/raw/24.txt (read-only, SHA-256 in manifest.json); data/interim/omni_hourly_v0.csv |
| **Daily dataset (main)** | Done | data/interim/omni_daily_v0.csv |
| Extended datasets (Kp, Ap, 2020-2025) | **Cancelled by scope change** | - |
| Data dictionary and fill-code table | Done (hourly + daily) | docs/data_dictionary.md |
| Data-quality report | Done (daily part A, hourly part B) | docs/quality_report.md, results/quality_*.csv |
| Storm catalogue v1 (hourly source) | Done | data/processed/storm_catalogue_v1.csv, docs/storm_catalogue_summary.md |
| Replication checklist | Updated; **both teammates must read the paper and confirm** | docs/replication_checklist.md |
| Research log, at least 6 sources | 8 sources + 1 to find, **findings empty until read** | docs/research_log.md |
| Decisions log | Updated: D1, D3, D4, D9, D11 decided | docs/decisions_log.md |
| Scope addendum | New | docs/scope_change_2026-12-20.md |

## 2. Verified facts about our data (units, N, storms)
- Hourly: 105,120 rows, 2008-01-04 00:00 to 2019-12-31 23:00 UTC, no gaps or duplicates. 993 hours (0.945%) miss at least one input. Dst none missing; -234 to +77 nT, minimum 2015-03-17 22:00 UTC.
- Daily (main): 4,380 UTC days. Replication window 2009-01-01 to 2014-08-21: 2,059 days.
- Daily missing (18 h rule): density and pressure 45 days each (1.03%), temperature 12, Bz and Ey 2 each, scalar B and speed 0. F10.7: 5 days (single days), Dst: none.
- Storm episodes from hourly Dst (48 h separation): 161 at <= -50 nT, 26 at <= -100 nT, 1 at <= -200 nT. Window: 68 and 13.
- Daily mean hides storms: lowest daily mean -127 nT (hourly -234 nT); days with daily mean <= -50 nT: 71; days with any hour <= -50 nT: 327 (<= -100 nT: 35).
- Split A (plain 70/15/15 on days): full period test = 657 days from 2018-03-15 with 14 and 1 episodes; window test = 309 days from 2013-10-17 with 7 and 1.
- Persistence (reference, whole period, not test): Dst daily R = 0.674, RMSE = 11.21 nT (N = 4,379); F10.7 daily R = 0.982, RMSE = 5.67 sfu (N = 4,369). Window: Dst R = 0.644, RMSE = 11.43 nT (N = 2,058); F10.7 R = 0.983, RMSE = 5.66 sfu (N = 2,054). Hourly Dst 1 h: R = 0.974, RMSE = 3.64 nT.
- Units: Ey and pressure match physical formulas (r = 0.9998 and 0.992) - still [Verify] against OMNI documentation.

## 3. Open items (the team)
1. Both teammates read the paper twice, confirm the checklist, send the questions to the doctor.
2. Read the 8 sources and fill the research log; find a source for F10.7 forecasting (row 9).
3. Decisions still Open: D2, D5 (real deadline), D6, D7, D8, D10, D12-D15. Confirm the window dates in D9.
4. [Verify] OMNI hour-stamp convention, pressure/Ey units, Dst provisional vs final.

## 4. Definition of done check
- Raw data read-only; cleaning is a script: yes.
- Re-running rebuilds the clean datasets: yes (`python -m src.run_all`).
- Every variable has a unit, fill code and description: yes (two units still [Verify]).
- Both teammates can explain the data, the targets and the planned splits: **for you two to confirm.**

## 5. Next: Phase 2 (Weeks 2-3)
Cleaning rules (gaps, validity rule D10), features (southward Bz, lags, rolling means) for the daily data, EDA notebook for both targets.
