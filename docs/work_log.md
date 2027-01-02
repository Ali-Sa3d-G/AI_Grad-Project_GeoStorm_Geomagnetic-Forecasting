\- \*\*2026-12-24 (Ali — Day 2):\*\* Applied Update 5 (`src/features.py`, `src/splits.py`, updated `src/run\_all.py`) and verified all 6 feature tables, leakage self-tests, and split/scaler self-tests passed.

\- Consolidated repository to a single active `phase2` branch and deleted old branches (`phase2-clean-and-tables`, `phase2-features-splits`, `phase2-narx-docs`) locally and on GitHub.

\- Added `.gitignore` entries for `data/processed/feat\_\*.csv` and `data/processed/sup\_\*.csv` and documented the D15 update in `docs/decisions\_log.md`.

\- Verified A1 hand-check for `2015-03-17` (`bz\_south = -8.98` nT from hourly OMNI data) and checked F10.7 feature groups for ablations.

\- Documented data source, daily/fill rules, and cleaning rules R1–R6 in `docs/report\_notes.md`.


## 2027-01-02 — Phase 3 wrap-up (Mennatallah & Ali)
- Finalized `docs/replication_findings.md` (Sections 3, 5, and 6): added the `E1–E4` comparison table (including `E4` scaler-leakage results from `results/replication_split_a.csv` and `docs/replication_report.md`), documented unexplained gaps (`R ≈ 0.99`, `F10.7` extrapolation vs saturation hypothesis), and listed open questions for the supervisor.
- Reviewed `docs/narx_sweep_val.md` (validation-only sweep, no test peeking): confirmed `delays = 3, 5 neurons` (`4.947 sfu`) clearly beats the paper setting (`5.217 sfu`) on `F10.7`, and `delays = 3, 10–15 neurons` matches the best `Dst` cell within seed spread (`0.062 nT`).
- Verified `F10.7` range on `A-window` (`train_max = 191.60 sfu` vs `test_max = 253.30 sfu`; 10 days above `train_max`) and updated `docs/report_notes.md`.
