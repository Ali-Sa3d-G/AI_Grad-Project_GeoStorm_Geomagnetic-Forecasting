# Replication checklist - Hegy & Abdelrahman (2026)

Annals of Geophysics 69(2), SA226, doi:10.4401/ag-9418. Treat as a starting point, not ground truth.
Status key: STATED = the paper says it clearly; UNCLEAR = missing or contradictory; CHECK = we must test it ourselves.
Updated 2026-12-20 for the new scope (Dst + F10.7, daily, Cycle 24 only, replication window 2009-01-01 to 2014-08-21).
Both teammates: read the paper twice, then tick and add to this list. [Added] items are my reading and need your confirmation.

## A. Data
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| A1 | Source | OMNIWeb form (dx1.html), daily averages | STATED | OMNI2 hourly (our 24.txt) averaged to days by our rule |
| A2 | Period | 2020-01-01 to 2025-08-21, "N = 2072 days" | UNCLEAR | That range has 2,060 days. **We use Cycle 24**: window 2009-01-01 to 2014-08-21 (2,059 days) |
| A3 | Which OMNI product | "Daily averages"; unclear whether OMNI daily or hourly averaged by the authors | UNCLEAR | Ours: mean of valid hours, at least 18 of 24 (D10). Ask the doctor which rule they used |
| A4 | Inputs | Bz, Ey, P, S (speed), n, T | STATED | Same six; scalar B is our extra. F10.7 is an input only for Dst models |
| A5 | Targets | Next-day Dst, Kp, Ap | STATED | **Ours: Dst + F10.7.** Kp and Ap not used. F10.7 is not in the paper |
| A6 | Kp scale | RMSE for Kp is 1.04 | n/a | Not applicable to us (no Kp) |
| A7 | Missing data | Dst none; Kp/Ap 3 missing; inputs about 0.1%, forward-filled up to 1 day | STATED | Ours differs: 18 h rule, no interpolation in v0 (Phase 2 decides). Compare effect later |
| A8 | Value counts | "4306/4308 values" unmodified | UNCLEAR | Does not reconcile with 2,072 days x 9 variables; ask |

## B. Model and training
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| B1 | Architecture | MATLAB narxnet, 15 tanh hidden neurons, linear output | STATED | Same in Python (MATLAB only if D2 says so) |
| B2 | Delays | Dst: input 1:2, feedback 1:2 | STATED, but the text also says "d_u = 2" and Fig. 2 varies delays 1-5 | Dst: 1:2 / 1:2 as in the paper. F10.7: not in the paper, so we run the delay sweep 1-5 [Added] |
| B3 | Is the current day's input excluded? | Eq. 2 uses u(t-1), u(t-2) to give y(t), called "next-day" | CHECK | Biggest leakage risk. Every row must contain only information available before the target day. Test with and without same-day inputs |
| B4 | Open vs closed loop | Not stated. MATLAB trains open-loop with TRUE past targets as feedback | UNCLEAR | Report open-loop one-step only |
| B5 | Data split | "Chronological 70/15/15" | UNCLEAR [Verify] | A MATLAB Answers thread says narxnet's default is random division unless `divideblock` is set. Ask which was used. A random split on daily data would inflate R |
| B6 | Scaling | "z-score normalization to range" | UNCLEAR | Ambiguous (z-score or min-max?). Fitted on all data or training only? Ours: training only |
| B7 | Optimiser | trainlm, "learning rate 0.01", "L2 1e-4", max 1000 epochs, early stopping | UNCLEAR [Verify] | Levenberg-Marquardt is not normally set by a learning rate; check MATLAB docs |
| B8 | Epochs and time | Table 2: 14 / 30 / 35 epochs; 60-75 min | UNCLEAR | 14 epochs taking 60 min is odd for 15 neurons and about 1,400 training rows |
| B9 | Seeds and repeats | Not stated | UNCLEAR | We run 10+ seeds and report mean and spread |
| B10 | Hyperparameter search | Fig. 2 sweeps hidden size and "feedback layer size" | UNCLEAR | "Feedback layers" is not a standard term; ask. Tune on validation data only |
| B11 | F10.7 model inputs | not in the paper | [Added] | Own past F10.7 (feedback) + solar-wind drivers; never same-day F10.7 |

## C. Evaluation
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| C1 | Baselines | Abstract claims gains over baselines; none shown | UNCLEAR | Persistence, ridge, Burton-type (Dst); persistence, ridge (F10.7) |
| C2 | Units | None stated. Dst RMSE 0.051 cannot be nT | UNCLEAR | Likely normalised units. Ask |
| C3 | Table 1 consistency | MSE != RMSE squared: Dst 0.051 vs 0.37 (0.051 squared = 0.0026); Kp 1.04 vs 0.74 (1.04 squared = 1.08); Ap 2.88 vs 1.62 (2.88 squared = 8.29) | UNCLEAR | Compute all metrics ourselves from predictions |
| C4 | Abstract vs table | Abstract: RMSE as low as 0.011; Table 1: 0.05 | UNCLEAR | Ask |
| C5 | Table 1 caption | Says "for Dst" but lists three indices | minor | - |
| C6 | R = 0.99 level | Same R in train, validation, test | CHECK | Our daily persistence: Dst R = 0.674 (RMSE 11.21 nT, N = 4,379, 2008-2019) and R = 0.644 (RMSE 11.43 nT, N = 2,058, window). F10.7 persistence R = 0.982 (RMSE 5.67 sfu) and 0.983 in the window |
| C7 | Figure 4 | Caption: autocorrelation of errors; text: autocorrelation of indices; values up to about 3 | UNCLEAR | Autocorrelation cannot exceed 1. Ask |
| C8 | Case studies | 1 Jan, 10 May, 10 Oct 2024, visual only | UNCLEAR | Kp panels discuss 3-hour intervals although the model is daily. We report storm metrics numerically |
| C9 | Storm-level skill | None | UNCLEAR | Our storm metrics (RQ5) |

## D. Differences between the paper and our project (from the doctor's notes) [Added]
| Item | Paper | Ours |
|---|---|---|
| Solar cycle | 25 (rising phase) | 24 (rising phase = replication window; full cycle = main study) |
| Years | about 5.6 | window 5.6 years; main study 12 years |
| Targets | Dst, Kp, Ap | Dst, F10.7 |
| Resolution | daily | daily (hourly optional) |
| Consequence | | Method replication only; the paper's numbers cannot be confirmed directly |

## E. Questions to ask the doctor (short list, edit before sending)
1. Is the data division chronological (divideblock) or the MATLAB default?
2. Are the reported RMSE/MSE in nT or normalised units, and which scaling (fitted on which data)?
3. Table 1: MSE does not equal RMSE squared; which is correct?
4. Is the input at day t excluded from the forecast of day t (Eq. 2)?
5. Daily averages: from the OMNI daily product, or averaged from hourly? Minimum valid hours per day?
6. N = 2072 or 2060 days?
7. For F10.7 as a target: which inputs and delays do you recommend?
8. Can you share the code or the exact data file?
