\## Data \& Cleaning (Ali)



\### Data Source \& Resolution

\- \*\*Source:\*\* NASA/GSFC OMNI hourly data (Solar Cycle 24).

\- \*\*Period:\*\* `2008-01-04 00:00` to `2019-12-31 23:00` UTC (`105,120` hourly rows; `4,380` daily rows, no gaps or duplicates).

\- \*\*Replication window:\*\* `2009-01-01` to `2014-08-21` (`2,059` days).

\- \*\*Targets:\*\* Daily mean Dst (primary, nT) and daily F10.7 (secondary, sfu). Hourly Dst is preserved to build the storm catalogue because daily averaging hides short storm peaks.



\### Daily Aggregation \& Fill Rules

\- \*\*Daily rule:\*\* UTC daily averages require at least \*\*18 valid hours\*\* per day; otherwise the daily value is set to `NaN` (D10).

\- \*\*Fill rule:\*\* Input gaps up to \*\*1 day\*\* are filled (`88` of `111` missing daily cells filled). The remaining `11` incomplete input rows (`0.25%`) are excluded from model tables.

\- \*\*Target rule:\*\* Targets (\*\*Dst\*\* and \*\*F10.7\*\*) are never filled (`0` missing Dst days; `5` missing F10.7 target days dropped from F10.7 supervised tables).



\### Cleaning Rules (R1–R6)

\- \*\*R1 — Fill codes to NaN:\*\* Replace OMNI sentinel fill values (`999.9`, `9999`, `99.99`, `999.99`, `1e+07`) with `NaN`.

\- \*\*R2 — 18-hour validity rule:\*\* Set daily solar-wind aggregates to `NaN` if fewer than 18 valid hourly observations exist in a UTC day.

\- \*\*R3 — Short gap filling (inputs only):\*\* Interpolate/fill missing daily input values up to a maximum gap of 1 day (`88/111` cells filled).

\- \*\*R4 — Never edit targets:\*\* Assert that `Dst` is never edited and `F10.7` target values are never imputed (`5` missing days kept as `NaN` and excluded).

\- \*\*R5 — Exclude incomplete rows:\*\* Drop rows with missing lag/feature inputs or missing targets when building supervised and feature tables (`4,338`–`4,336` rows for Dst; `4,333`–`4,331` for F10.7).

\- \*\*R6 — Range verification:\*\* Verify all remaining values lie within physically plausible bounds (`0` values outside plausible ranges).

## Phase 3 — NARX replication
- Protocol locked before scoring test: 10 seeds (0-9), early stopping on validation only, scaler fitted on training only, open-loop NARX (15 tanh neurons, delays 1:2).
- Honest Dst (E1) beats persistence on A-window (skill 0.277, R_test 0.697, RMSE 9.208 nT) and A-full (skill 0.352), but trails ridge_l2 on A-window (0.299).
- Honest F10.7 loses to persistence on A-window (skill -0.161) and A-full (skill -0.559); A-window test reaches 253.30 sfu vs train max 191.60 sfu (10 days above train_max from 2014-01-04 to 2014-07-09).
- Failing to reproduce R ≈ 0.99 across train/val/test is a documented finding; E2 same-day leakage reaches R_test = 0.864 at most.

