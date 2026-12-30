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




## Phase 3: NARX Baseline & Validation Check

### Architecture & Training Setup (`src/narx.py`)
- **Architecture (Dst):** 18 inputs (solar-wind and target delays 1:2) -> 15 `tanh` hidden neurons -> 1 linear output = **301 parameters** (`18*15 + 15 + 15 + 1`).
- **Open-loop mode:** Uses true past target values as feedback during one-step-ahead forecasting (teacher forcing), preventing error accumulation during training. *(Note: open-loop scores are more optimistic than closed-loop multi-step forecasting).*
- **Test isolation:** Early stopping tracks **validation loss only** (`patience=50`) and restores the best validation epoch weights. The test split is never passed to `fit_narx`.
- **Reproducibility:** `set_seed(seed)` fixes Python, NumPy, and PyTorch CPU seeds so initialization is repeatable and seed spread can be measured.
- **Self-tests (`python -m src.narx`):** Passed all checks (301 parameters, reproducibility, early stopping on validation only, learning capability). In particular, **test 4** confirms that replacing validation data with random noise does not change the first epochs of training loss.

### Validation-Only Results (`src/narx_check.py`, Seeds 0–9, Split A-window)
| Target | Unit | N train / val | Persistence RMSE | Ridge L2 RMSE | NARX RMSE mean ± std | Best / Worst seed | NARX val skill | Median best epoch |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `dst` | nT | 1435 / 308 | 13.615 | 10.731 | 10.399 ± 0.064 | 10.301 / 10.516 | +0.417 | 56.0 |
| `f107` | sfu | 1434 / 307 | 5.169 | 4.978 | 5.205 ± 0.048 | 5.151 / 5.284 | -0.014 | 351.5 |

- **Interpretation:** `Dst` clearly beats persistence and slightly beats `ridge_l2` with tight seed spread (`±0.064 nT`). `F10.7` shows no advantage over persistence (`skill ≈ -0.014`) or `ridge_l2`. These are **validation-only** numbers and must not be compared directly to the paper's `R ≈ 0.99` before running the leakage checks and final test evaluation.

### Leakage Check Plan (Before Touching Test)
| Check | Paper Checklist Item | Confirms Leakage If | Denies / Controls Leakage If |
|---|---|---|---|
| **Same-day inputs** | **B3** | Sharp, unrealistic jump in `R` / drop in `RMSE` when concurrent same-day features are included instead of lagged inputs only. | Performance stays within physically realistic bounds when inputs are strictly lagged (`1:2`). |
| **Random split** | **B5** | Artificially inflated score compared to a contiguous chronological split due to temporal autocorrelation. | Performance matches or drops below the chronological/block split without autocorrelation boost. |
| **Global scaling** | **B6** | Noticeable unfair gain on val/test when scaler is fitted on the full dataset vs. train only. | Consistent results when scaler is fitted strictly on the training split only. |
