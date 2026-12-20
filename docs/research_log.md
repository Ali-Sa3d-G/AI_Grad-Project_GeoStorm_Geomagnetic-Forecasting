# Research log

Columns: date | question | source | finding | idea sparked | status.
"Secondhand" means we only know it from the Hegy & Abdelrahman reference text, not from the paper itself - [Verify] after reading.
The Findings column stays empty until a teammate has read the source. Do not copy secondhand claims into the report.
Updated 2026-12-20: new row 9 for the F10.7 target; the rest is unchanged.

| # | Date read | Question | Source | Finding (from the source itself) | Idea sparked | Status |
|---|-----------|----------|--------|----------------------------------|--------------|--------|
| 1 | | How are storms defined and classified by Dst? Do -50/-100/-200 nT match? | Gonzalez et al. (1994), JGR 99, 5771-5792, doi:10.1029/93JA02867 | | | To read |
| 2 | | Exact Burton equation: injection term, decay time, pressure correction, coefficients | Burton, McPherron and Russell (1975), JGR 80, 4204-4214, doi:10.1029/JA080i031p04204 | | Needed for our physics baseline | To read |
| 3 | | Inputs, horizons, metrics for Elman/GRU/LSTM; did they compare with persistence? Secondhand: GRU and LSTM did best [Verify] | Wintoft and Wik (2021), Front. Astron. Space Sci. 8, 664483, doi:10.3389/fspas.2021.664483 | | | To read |
| 4 | | Multi-hour Dst horizons, scores, storm results (hourly extension benchmark) | Hu, Camporeale and Swiger (2023), Space Weather 21, e2022SW003286, doi:10.1029/2022SW003286 | | | To read |
| 5 | | Probabilistic Dst forecasts: how are intervals built and scored? | Chandorkar, Camporeale and Wing (2017), Space Weather 15, 1004-1019, doi:10.1002/2017SW001651 | | Uncertainty extension | To read |
| 6 | | Skill-score definition and storm-time evaluation. Secondhand: FSS 0.343 vs 0.074 for a GBM on one large SYM-H storm [Verify] | Abduallah et al. (2024), Space Weather 22, doi:10.1029/2023SW003824 | | Borrow skill-score definition | To read |
| 7 | | NARX for SYM-H incl. the 17 March 2015 storm: open vs closed loop, delays, leakage | Bhaskar and Vichare (2019), J. Space Weather Space Clim. 9, A12, doi:10.1051/swsc/2019034 | | Same storm is our Dst minimum (2015-03-17) | To read |
| 8 | | Gradient boosting for SYM-H: features, horizons, explainability | Iong et al. (2022), Space Weather 20, e2021SW002928, doi:10.1029/2021SW002928 | | Feature ideas for XGBoost | To read |
| 9 | | F10.7 forecasting: which methods, horizons and skill vs persistence? Which inputs are used (solar-wind drivers are not expected to matter)? | **To find** (no source yet; do not invent one). Search terms: "F10.7 forecast", "solar radio flux prediction neural network", "F10.7 27-day forecast" | | Baselines for F10.7 (persistence; recurrence) | To find |

## Open research questions
- What does the OMNIWeb documentation say about units (flow pressure, electric field), the hour stamp, and Dst provisional vs final? [Verify] on omniweb.gsfc.nasa.gov
- Which published Dst forecasts can serve as benchmarks (rows 3, 4, 7)?
- Why is F10.7 so persistent (R = 0.982 at 1 day) and what do forecasters use as a stronger baseline? (row 9)

## Pending finds
Add 1-2 sources on forecast verification and event-detection scores (Phase 5 topic). Search terms from the Master Document: "forecast verification skill score", "Dst storm event forecast".
