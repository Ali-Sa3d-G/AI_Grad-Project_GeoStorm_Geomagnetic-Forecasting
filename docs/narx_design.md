# NARX Model Design — Phase 2 (M3)

- **Inputs (Dst, 18 columns):** 8 solar-wind variables across 2 prior lags (`lag0`, `lag1` = 16 columns) + 2 observed `Dst` feedback lags (`y_lag0`, `y_lag1` = 2 columns). (For `F10.7`, 16 columns without an extra target feedback column under this layout.)
- **Open-loop training/evaluation:** Feed observed historical `Dst` values into the feedback lags during training/initial checks rather than model rollouts, avoiding error accumulation at this stage.
- **No same-day input:** Exclude same-day features for future target dates because they are unavailable operationally at forecast time (prevents data leakage).
- **Train-only scaling:** Fit scalers (e.g., mean/std) strictly on the training split, then transform validation/test splits so test statistics never leak.
- **Dec 27 comparisons:** Chronological split vs. random split (leakage check), and with vs. without same-day inputs.
