\- \*\*2026-12-24 (Ali — Day 2):\*\* Applied Update 5 (`src/features.py`, `src/splits.py`, updated `src/run\_all.py`) and verified all 6 feature tables, leakage self-tests, and split/scaler self-tests passed.

\- Consolidated repository to a single active `phase2` branch and deleted old branches (`phase2-clean-and-tables`, `phase2-features-splits`, `phase2-narx-docs`) locally and on GitHub.

\- Added `.gitignore` entries for `data/processed/feat\_\*.csv` and `data/processed/sup\_\*.csv` and documented the D15 update in `docs/decisions\_log.md`.

\- Verified A1 hand-check for `2015-03-17` (`bz\_south = -8.98` nT from hourly OMNI data) and checked F10.7 feature groups for ablations.

\- Documented data source, daily/fill rules, and cleaning rules R1–R6 in `docs/report\_notes.md`.




- 2026-12-30 (phase3-narx): Reviewed src/narx.py (301 params, open-loop, validation-only early stopping, seed reproducibility) and passed all self-tests including validation-noise independence.
- Ran validation-only NARX check (seeds 0-9): Dst RMSE 10.399 ± 0.064 nT (skill +0.417), F10.7 RMSE 5.205 ± 0.048 sfu (skill -0.014); saved docs/narx_check_val.md and results/narx_check_val.csv.
- Added Phase 3 NARX section and pre-test leakage check plan (B3 same-day inputs, B5 random split, B6 global scaling) to docs/report_notes.md.
- Pushed commits 5f0ed31, 5aba634, and fbc9b07 to origin/phase3-narx; noted src/__pycache__ and scratch files for cleanup in a follow-up PR check.
- Prepared unassisted answers for the 4 closing review questions and queued clean-clone cross-review with Ali.

- 2026-12-30 (phase3-narx): Reviewed src/narx.py (301 params, open-loop, validation-only early stopping, seed reproducibility) and passed all self-tests including validation-noise independence.
- Ran validation-only NARX check (seeds 0-9): Dst RMSE 10.399 ± 0.064 nT (skill +0.417), F10.7 RMSE 5.205 ± 0.048 sfu (skill -0.014); saved docs/narx_check_val.md and results/narx_check_val.csv.
- Added Phase 3 NARX section and pre-test leakage check plan (B3 same-day inputs, B5 random split, B6 global scaling) to docs/report_notes.md.
- Pushed commits 5f0ed31, 5aba634, and fbc9b07 to origin/phase3-narx; noted src/__pycache__ and scratch files for cleanup in a follow-up PR check.
- Prepared unassisted answers for the 4 closing review questions and queued clean-clone cross-review with Ali.
