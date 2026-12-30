# Revised schedule from Dec 30 to the Jan 8 deadline

Written 2026-12-30. By the calendar, Dec 30 is day 8 of the original 17-day plan, and Phase 3 (replication) is not finished, so the plan is compressed.
If you already did some of this offline, tell me and the plan will be adjusted. This file replaces the day table of docs/schedule_to_jan8.md.

## Cuts applied (decision D18, confirm)
- Dashboard: **cut**. Results are shown as static figures and tables in the report.
- Split B: **4 test years (2016-2019)** instead of 8.
- Modern models (XGBoost, GRU): **horizon 1 day** only; 2 and 3 days only for persistence, ridge and NARX if time remains.
- F10.7: persistence, ridge, NARX and XGBoost; GRU only if time remains.
- Never cut: persistence and skill scores, leakage checks, chronological splits, storm counts and units in every table, honest limitations.

## Day table (hours = per person)
| Date | Phase | Ali | Mennatollah | Hours | Gate |
|---|---|---|---|---|---|
| Wed Dec 30 | 3 finish | Run replication, interpret Dst, replication findings (sections 1-2, 4) | Run sweep, interpret, findings (sections 3, 5-6), message to the doctor | 6 | replication report written |
| Thu Dec 31 | 4 | XGBoost, Split A window and full, both targets, 1 day | GRU, Split A window and full, Dst (F10.7 if time), 1 day | 6 | first model numbers |
| Fri Jan 1 | 4 | Split B (2016-2019) for persistence, ridge, XGBoost | Split B for NARX (tuned on validation) and GRU; comparison table | 6 | model comparison table |
| Sat Jan 2 | 5 | Storm metrics (hit and false-alarm rates at -50 and -100 nT, storm-day RMSE) | Error analysis (2015-03-17 storm, worst days), final figures | 6 | **FREEZE: no new experiments** |
| Sun Jan 3 | 7 | Report: data, cleaning, features, baselines | Report: methods, NARX replication, evaluation protocol | 6 | report sections 1-4 |
| Mon Jan 4 | 7 | Report: results, storm evaluation | Report: discussion, limitations, conclusion | 6 | report draft 1 |
| Tue Jan 5 | 7 | Clean-clone reproducibility test; README; slides (half) | Slides (half); report edit | 6 | report and slides draft |
| Wed Jan 6 | 7 | Doctor/supervisor review; fixes; rehearsal | Rehearsal; fixes | 5 | reviewed draft |
| Thu Jan 7 | 7 | Final checks, package | Final checks, PDF export | 3 | submission-ready |
| Fri Jan 8 | - | Submit / present | Submit / present | 2 | **DEADLINE** |

Total about 52 hours per person. If you cannot give about 6 hours a day, cut in this order: horizons beyond 1 day, GRU for F10.7, Split B to 3 folds, slides animation.
