# Schedule to the Jan 8 deadline (D5)

Written 2026-12-23. This replaces the 14-week plan and the day numbers in docs/phase2_plan.md.
Today is day 1 of 17 (Dec 23 to Jan 8). The original plan needed about 14 weeks, so scope is cut to the core (section 2).

## 1. Status today
| Phase | Status |
|---|---|
| 1 Setup and data foundation | **Done** (steps 1-12 signed off) |
| 2 Cleaning, features, EDA | Step 1 file delivered (src/clean_daily.py); run and confirm today |
| 3-7 | Not started |

Decided today: D2 Python, D5 Jan 8, D8 PyTorch, D10 18 h, D12 any-hour label, D13 48 h, D15 track data/raw.
Working defaults (not confirmed): D6 Streamlit minimal, D7 roles, D16 fill 1 day. Proposed: D14 close, D18 scope cuts.

## 2. What fits in 16 days
| Keep (core) | Stretch (only if on schedule) | Cut |
|---|---|---|
| Clean daily data, leakage-safe tables, features | Minimal dashboard (1 day, Jan 3) | Hourly modelling extension |
| Baselines: persistence, ridge with lags (both targets) | 2-day fill sensitivity check | Random Forest |
| NARX replication on the window (Dst, then F10.7) with leakage and split checks | | Burton-type physics baseline |
| Two modern models: XGBoost and GRU (or LSTM) | | Uncertainty, hybrid model |
| Horizons 1, 2, 3 days | | Cross-cycle test (already dropped) |
| Split A (window and full) + Split B (yearly expanding window) | | |
| Storm evaluation with storm-day labels (D12) | | |
| Final report, slides, README, reproducible repo | | |

## 3. Assumptions
- Jan 8 is the final submission day (report, code, presentation ready). Jan 6-7 are buffer.
- About 5 hours per person per day on average (80 hours each, 160 team-hours), including weekends. Tell me if you have exams or other deadlines in this window and I will re-balance.
- Compute is not the bottleneck: daily data has 4,380 rows, so every model trains in minutes on a laptop.

## 4. Day-by-day plan (hours = per person)
Leads (D7): Ali = data, features, baselines, XGBoost, dashboard. Mennatollah = NARX, GRU, evaluation. Report is shared.
Every day: 10-minute start check, commit at the end of the day, 5 lines in docs/work_log.md, and 30 minutes of "write as you go" into docs/report_notes.md.

| Day | Date | Phase | Ali | Mennatollah | Hours | Gate / output |
|---|---|---|---|---|---|---|
| 1 | Wed Dec 23 | 2 | Run clean_daily (Step 1); build supervised table (Step 2); send the doctor the question list | Set up PyTorch; write splits skeleton; update decisions log | 3 | daily_clean_v1.csv; D-log updated |
| 2 | Thu Dec 24 | 2 | Finish Step 2; features (Step 3) + feature list | Splits A, B and scaler (fit on train only) + tests (Step 4) | 5 | dataset.py, features.py, splits.py |
| 3 | Fri Dec 25 | 2 | EDA figures 1-3 | EDA figures 4-6; findings page | 5 | **Gate: Phase 2 done** (EDA notebook + report) |
| 4 | Sat Dec 26 | 3 | Baselines: persistence + ridge, both targets, Split A (window and full), skill scores | PyTorch NARX class (15 tanh neurons, delays 1:2) | 5 | baseline table |
| 5 | Sun Dec 27 | 3 | Help with the leakage test; F10.7 baselines | NARX on window Split A, 10 seeds; test with and without same-day input; compare chronological vs random split | 5 | first NARX numbers |
| 6 | Mon Dec 28 | 3 | NARX replication write-up (2 pages) | NARX for F10.7; send results to the doctor | 5 | **Gate: Phase 3 done** (replication report) |
| 7 | Tue Dec 29 | 4 | XGBoost, horizons 1-3 days, both targets | GRU, horizons 1-3 days, both targets | 5 | first model results |
| 8 | Wed Dec 30 | 4 | Tune XGBoost on validation only; Split B runs | Tune GRU on validation only; Split B runs | 5 | Split B results |
| 9 | Thu Dec 31 | 4 | Comparison table with skill scores | Seeds, spread, plots | 5 | **Gate: Phase 4 done** (model comparison) |
| 10 | Fri Jan 1 | 5 | Storm-day labels (D12); hit and false-alarm rates at -50 and -100 nT | RMSE on storm days; peak-day error; per-year counts | 5 | storm metrics |
| 11 | Sat Jan 2 | 5 | Error analysis: 2015-03-17 storm, worst days | Robustness (2-day fill); final figures | 5 | **FREEZE: no new experiments after today** |
| 12 | Sun Jan 3 | 6 | Minimal Streamlit dashboard (stretch) | Report: data, methods, results sections | 5 | dashboard v1 or static figures |
| 13 | Mon Jan 4 | 7 | Dashboard polish; code cleanup; README | Report: discussion, limitations, conclusions | 6 | report draft 1 |
| 14 | Tue Jan 5 | 7 | Reproducibility test on a clean clone; slides (half) | Slides (half); report edit | 6 | **Gate: report + slides draft** |
| 15 | Wed Jan 6 | 7 | Rehearsal; supervisor/doctor review of the draft | Rehearsal; fix comments | 5 | reviewed draft |
| 16 | Thu Jan 7 | 7 | Final checks; package | Final checks; PDF export | 3 | **submission-ready** |
| 17 | Fri Jan 8 | - | Submit / present | Submit / present | 2 | **DEADLINE** |

## 5. Hours by phase (per person)
| Phase | Days | Hours |
|---|---|---|
| 2 Cleaning, features, EDA | 1-3 | 13 |
| 3 Baselines and replication | 4-6 | 15 |
| 4 Modern models | 7-9 | 15 |
| 5 Storm evaluation | 10-11 | 10 |
| 6 Dashboard (stretch) | 12 | 5 |
| 7 Report, slides, submission | 13-17 | 22 |
| **Total** | | **80** |

## 6. If you fall behind: cut in this order
1. Dashboard becomes static figures in the report (frees day 12).
2. Split B uses 4 test years instead of 8.
3. F10.7: keep baselines, NARX and XGBoost only (drop GRU for F10.7).
4. Horizons: keep 1 day; 2 and 3 days only if time.
5. Seeds: 5 instead of 10.
Never cut: persistence and skill scores, the leakage check, chronological splits, storm counts and units in every table, honest limitations.

## 7. Checkpoints
Dec 25 Phase 2 done · Dec 28 replication done · Dec 31 models done · **Jan 2 freeze** · Jan 5 drafts done · Jan 7 submission-ready.
If a checkpoint is missed by more than half a day, apply the cut list the same day.
