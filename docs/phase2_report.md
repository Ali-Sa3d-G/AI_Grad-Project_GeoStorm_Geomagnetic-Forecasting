# Phase 2 report - Data cleaning, features and exploration

Dates: Dec 23-25, 2026 · Team: Ali Saad + Mennatollah · Status: fill in the checkboxes at the end of Day 3.

## 1. Deliverables
| Step | Output | Where |
|---|---|---|
| 1 Clean the daily table | clean data v1 (rules R1-R6, forward fill 1 day, targets never filled) | data/processed/daily_clean_v1.csv, daily_clean_v1_log.json |
| 2 Supervised tables | 6 tables (Dst, F10.7 x 1, 2, 3 days), 2 lags, leakage self-test | data/processed/sup_*.csv |
| 3 Features | 6 feature tables, 36 (Dst) and 31 (F10.7) features, documented | data/processed/feat_*.csv, docs/feature_list.md |
| 4 Splits and scaler | Split A (full, window), Split B (2012-2019), train-only scaler, self-tests | src/splits.py, docs/splits_summary.md |
| 5 EDA | notebook with 6 figures, numbers file, findings | notebooks/01_eda.ipynb, results/figures, docs/eda_numbers.md, docs/eda_findings.md |

## 2. Key facts (units, N, storms)
- Clean daily table: 4,380 days; 88 of 111 missing cells filled; 11 days (0.25%) with incomplete inputs; F10.7 target missing on 5 days.
- Feature tables, horizon 1 day: Dst 4,338 rows x 36 features; F10.7 4,333 rows x 31 features.
- Split A (Dst, h1): full 3,036 / 651 / 651 rows, test from 2018-03-19 with 18 storm days <= -50 nT, 1 <= -100 nT (14 and 1 episodes); window 1,435 / 308 / 308, test from 2013-10-18 (7 and 1 episodes).
- Split B test years 2012-2019 (8 folds). Strongest test year 2015 (28 and 7 episodes); weakest 2019 (7 and 0 episodes), 2018 (7 and 1), 2014 (13 and 1).
- Persistence reference: Dst daily R = 0.674, RMSE = 11.2 nT; F10.7 daily R = 0.982, RMSE = 5.67 sfu.
- EDA: key numbers are in docs/eda_numbers.md. Our interpretation: docs/eda_findings.md.

## 3. Findings summary (paste the 5 lines from the Summary section of eda_findings.md)
1.
2.
3.
4.
5.

## 4. Open issues for Phase 3
- Waiting for the doctor's answers (split type, units and scaling, same-day input, daily-average rule).
- D6, D7, D16 still working defaults.
- [Verify] OMNI hour stamp; pressure and Ey units; which F10.7 (observed or adjusted); read Stevenson et al. 2022 in full.

## 5. Definition of done - Phase 2 (tick when true)
- [ ] Clean data v1 comes from a script; a rerun gives an identical file; targets never filled.
- [ ] Model tables pass the leakage self-test (6 supervised + 6 feature tables).
- [ ] Feature list documents every feature (formula, unit, reason).
- [ ] Splits are chronological and tested; scaler fitted on training only.
- [ ] EDA notebook runs top to bottom; every figure states units and N; findings written in docs/eda_findings.md.
- [ ] Both teammates can explain the six figures and the four questions on the day-2 list.

## 6. Next: Phase 3 (Dec 26-28)
Baselines (persistence, ridge) for both targets; NARX replication on the window with 10 seeds; same-day-input and random-split checks; replication report.
