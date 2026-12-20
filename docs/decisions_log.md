# Decisions log

Update this file the moment a decision is settled. Status: Open / Decided.
Until changed, the team works on the recommended defaults.

| # | Decision | Choice / recommended default | Status | Decided on | Notes |
|---|----------|------------------------------|--------|------------|-------|
| D1 | Extended OMNIWeb download (Kp, Ap, 2020-2025) | **Not needed** | **Decided** | 2026-12-20 | Kp/Ap dropped (D4) and Cycle 25 dropped (D11) |
| D2 | Replication tool | Python (MATLAB only if needed) | Open | | |
| D3 | Resolution | **Daily is the main dataset; hourly kept as optional extension** (option 2B) | **Decided** | 2026-12-20 | Doctor's notes |
| D4 | Targets | **Dst (main) + F10.7 (second). Kp and Ap not used** (option 1A) | **Decided** | 2026-12-20 | F10.7 judged by skill vs persistence |
| D5 | Real deadline | Needed to scale the plan | Open | | |
| D6 | Dashboard stack | Streamlit | Open | | |
| D7 | Team roles | See Master Document, Section 13 | Open | | |
| D8 | Deep-learning framework (PyTorch or TensorFlow/Keras) | One, agreed by the team | Open | | |
| D9 | Time span | **Full 2008-2019 for the main study + paper-length replication window 2009-01-01 to 2014-08-21 (2,059 days)** (option 3B) | **Decided** (window dates: confirm) | 2026-12-20 | Window dates are my proposal [Decide] |
| D10 | Daily aggregation rule | Daily mean only if at least 18 of 24 hours are valid | Open | | Affects about 100 variable-days; see quality report A2 |
| D11 | Solar cycle | **Cycle 24 only; no cross-cycle test** (option 4A) | **Decided** | 2026-12-20 | Method replication, not result replication |
| D12 | Storm-day label for daily evaluation | Day is a storm day if any hourly Dst <= threshold (alternative: daily mean <= threshold) | Open | | 327 vs 71 days at -50 nT |
| D13 | Wording of the 48 h episode rule | 48 h time difference | Open | | Counts change only at 47 h |
| D14 | Interpolation limit for hourly gaps | Up to about 3 h | Open | | Hourly extension only |
| D15 | data/raw in Git | Track it (7.4 MB) | Open | | |
