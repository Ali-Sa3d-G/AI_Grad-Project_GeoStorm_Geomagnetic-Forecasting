# Phase 1 report - Setup and data foundation

Date: 2026-12-19 · Team: Ali Saad + Mennatollah · Status: **everything that can be done from the file we have is done; 4 items need the team (see section 3).**

## 1. Deliverables
| Deliverable (Master Document 9.2) | Status | File |
|---|---|---|
| Repository with README and environment file | Done (create GitHub repo and push) | README.md, requirements.txt |
| Parsed dataset, raw untouched | Done | data/raw/24.txt (read-only, SHA-256 in manifest.json); data/interim/omni_hourly_v0.csv |
| Extended datasets (Kp, Ap, 2020-2025) | **Waiting on team** | docs/extended_download_guide.md |
| Data dictionary and fill-code table | Done | docs/data_dictionary.md |
| Data-quality report | Done | docs/quality_report.md, results/quality_*.csv |
| Storm catalogue v1 | Done | data/processed/storm_catalogue_v1.csv, docs/storm_catalogue_summary.md |
| Replication checklist | Drafted; **both teammates must read the paper and confirm** | docs/replication_checklist.md |
| Research log, at least 6 sources | 8 sources listed, **findings empty until read** | docs/research_log.md |
| Decisions log | Created, all Open | docs/decisions_log.md |

## 2. Verified facts about our data (N, units, storms)
- 105,120 hourly rows, 2008-01-04 00:00 to 2019-12-31 23:00 UTC; no gaps, no duplicates.
- Missing after fill-code conversion: 0.007% to 0.776% per input variable; Dst none; 993 hours (0.945%) miss at least one input.
- Dst: -234 to +77 nT; minimum 2015-03-17 22:00 UTC.
- Storm episodes (48 h separation): 161 at <= -50 nT, 26 at <= -100 nT, 1 at <= -200 nT. Same as the Proposal. The 47 h reading gives 163 at <= -50 nT; the 48 h and 49 h readings agree.
- Split A test period (last 15% of rows, from 2018-03-15, N = 15,768 hours): 14 episodes <= -50 nT, 1 <= -100 nT. Confirms the split warning.
- Persistence (whole file, not test only): hourly 1 h ahead R = 0.974, RMSE = 3.64 nT (N = 105,119); daily-mean 1 day ahead R = 0.674, RMSE = 11.2 nT (N = 4,379).
- Units: Ey matches -V x Bz x 1e-3 (r = 0.9998, slope 1.000); pressure matches the proton-mass formula (r = 0.992). Still [Verify] against OMNI documentation.
- The paper's daily R about 0.99 for next-day Dst is far above our daily persistence R of 0.67. That is not a finding yet; it is the reason B3, B5 and B6 in the replication checklist come first in Phase 3.

## 3. Open items (the team)
1. **D1 extended download** (needs your browser). Upload the file; I then add the parser for Kp, Ap and 2020-2025 (Cycle 25 is needed for Split C and the paper comparison).
2. **D5 real deadline**: not given, so the 14-week plan is unscaled.
3. **Both teammates read the paper twice** and confirm/extend the replication checklist; read the 8 sources and fill the research log findings.
4. **[Decide] D1-D8** in docs/decisions_log.md. Working assumption until you change it: recommended defaults (download yes, Python, hourly + daily, Dst core, Streamlit).
5. [Decide] 48 h rule wording, interpolation limit (3 h), and whether data/raw goes into Git.
6. [Verify] OMNI hour-stamp convention, pressure/Ey units, Kp x 10, Dst provisional vs final.

## 4. Definition of done check
- Raw data read-only; cleaning is a script: yes.
- Re-running rebuilds the clean dataset: yes (`python -m src.run_all`).
- Every variable has a unit, fill code and description: yes (two units still [Verify]).
- Both teammates can explain the data, the target and the planned splits: **for you two to confirm.**

## 5. Next: Phase 2 (Weeks 2-3)
Cleaning rules and features (southward Bz, lags, rolling means), hourly and daily datasets, EDA notebook. Scaled once D5 is known.
