# Decisions log

Update this file the moment a decision is settled. Status: Open / Decided / Proposed.
Last update: 2026-12-23. "Working default" = not yet confirmed by the team, but the plan assumes it.

| # | Decision | Choice | Status | Decided on | Notes |
|---|----------|--------|--------|------------|-------|
| D1 | Extended OMNIWeb download (Kp, Ap, 2020-2025) | **Not needed** | **Decided** | 2026-12-20 | Kp/Ap dropped (D4), Cycle 25 dropped (D11) |
| D2 | Replication tool | **Python** (build the NARX-style network ourselves) | **Decided** | 2026-12-23 | MATLAB not used |
| D3 | Resolution | **Daily is the main dataset; hourly kept only as the source of the storm catalogue** | **Decided** | 2026-12-20 | Hourly modelling extension is out of scope before Jan 8 (see D18) |
| D4 | Targets | **Dst (main) + F10.7 (second). Kp and Ap not used** | **Decided** | 2026-12-20 | F10.7 judged by skill vs persistence |
| D5 | Real deadline | **Jan 8th (2027)** | **Decided** | 2026-12-23 | Assumed: final submission. Confirm if the presentation is on another day |
| D6 | Dashboard stack | Streamlit, minimal version | Working default | | A stretch item: cut first if behind (see schedule) |
| D7 | Team roles | Ali = A (data, features, baselines, XGBoost, dashboard); Mennatollah = B (NARX, GRU/LSTM, evaluation); report shared | Working default | | Both must understand the whole pipeline |
| D8 | Deep-learning framework | **PyTorch** | **Decided** | 2026-12-23 | |
| D9 | Time span | **Full 2008-2019 for the main study + replication window 2009-01-01 to 2014-08-21 (2,059 days)** | **Decided** | 2026-12-20 | Window dates assumed confirmed |
| D10 | Daily aggregation rule | **Daily mean only if at least 18 of 24 hours are valid** | **Decided** | 2026-12-23 | Affects about 100 variable-days |
| D11 | Solar cycle | **Cycle 24 only; no cross-cycle test** | **Decided** | 2026-12-20 | Method replication, not result replication |
| D12 | Storm-day label for daily evaluation | **Day is a storm day if any hourly Dst <= threshold** (327 days at -50 nT, 35 at -100 nT) | **Decided** | 2026-12-23 | Also report daily-mean error on those days |
| D13 | Wording of the 48 h episode rule | **48 h time difference** | **Decided** | 2026-12-23 | Counts 161 / 26 / 1 |
| D14 | Interpolation limit for hourly gaps | Not needed (no hourly modelling before Jan 8) | Proposed: close | | Confirm with D18 |
| D15 | (updated, 2026-12-24): Rebuildable processed tables (`data/processed/feat_*.csv` and `data/processed/sup_*.csv`, ~23 MB combined) are excluded from Git via `.gitignore` to keep the repository light and avoid merge conflicts. Anyone pulling the repo regenerates them locally with `python -m src.run_all`. `daily_clean_v1.csv`, logs, and `storm_catalogue_v1.csv` remain tracked |

| D16 | Maximum forward-fill length for daily inputs | 1 day (paper's rule); targets never filled | Working default | | 11 rows excluded; 2-day sensitivity in Phase 3 |
| D17 | Clean daily data v1 | daily_clean_v1.csv built by src/clean_daily.py | **Decided** | 2026-12-22 | Rules R1-R6 |
| D18 | Scope cuts for the Jan 8 deadline | Cut: hourly modelling extension, Random Forest, Burton-type baseline, uncertainty and hybrid models. Dashboard minimal (stretch) | Proposed: confirm | | See docs/schedule_to_jan8.md |
