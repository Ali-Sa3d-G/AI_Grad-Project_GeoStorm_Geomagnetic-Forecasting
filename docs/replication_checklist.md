# Replication checklist - Hegy & Abdelrahman (2026)

Annals of Geophysics 69(2), SA226, doi:10.4401/ag-9418. Treat as a starting point, not ground truth.
Status key: STATED = the paper says it clearly; UNCLEAR = missing or contradictory; CHECK = we must test it ourselves.
Both teammates: read the paper twice, then tick and add to this list. [Added] items are my reading and need your confirmation.

## A. Data
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| A1 | Source | OMNIWeb form (dx1.html), daily averages | STATED | Same form |
| A2 | Period | 2020-01-01 to 2025-08-21, "N = 2072 days" | UNCLEAR | That range has 2,060 days (calendar count). Ask authors; use 2,060 unless told otherwise |
| A3 | Which OMNI product | "Daily averages"; not stated whether OMNI daily resolution or hourly averaged by the authors | UNCLEAR | Test both when 2020-2025 is downloaded; compare Dst daily means |
| A4 | Inputs | Bz, Ey, P, S (speed), n, T | STATED | Same; F10.7 and scalar B are our extras, not in the paper |
| A5 | Targets | Next-day Dst, Kp, Ap | STATED | Dst first; Kp, Ap after download |
| A6 | Kp scale | RMSE for Kp is 1.04; OMNI stores Kp x 10 [Verify] | UNCLEAR | Test both scalings; check which makes 1.04 plausible |
| A7 | Missing data | Dst none; Kp/Ap 3 missing (15-17 May 2022); inputs ~0.1% (21 values), forward-filled up to 1 day | STATED | Same rule for replication only. [Verify] cause "GOES-16 transition" - Kp is not a GOES product |
| A8 | Value counts | "4306/4308 values" unmodified | UNCLEAR | Does not reconcile with 2,072 days x 9 variables; ask authors |

## B. Model and training
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| B1 | Architecture | MATLAB narxnet, 15 tanh hidden neurons, linear output | STATED | Same in Python (MATLAB only if D2 says so) |
| B2 | Delays | Dst: input 1:2, feedback 1:2; Kp, Ap: 1 and 1 | STATED, but text also says "d_u = 2" and Fig. 2 varies delays 1-5 | Use 1:2 / 1:2; run the delay sweep |
| B3 | Is the current day's input excluded? | Eq. 2 uses u(t-1), u(t-2) to give y(t), called "next-day" | CHECK | Biggest leakage risk. Build the table so every row has only information available before the target day. Test with and without same-day inputs |
| B4 | Open vs closed loop | Not stated. MATLAB trains open-loop with TRUE past targets as feedback | UNCLEAR | Report open-loop (one-step) only; never present closed-loop as the same thing |
| B5 | Data split | "Chronological 70/15/15" | UNCLEAR [Verify] | A MATLAB Answers thread says narxnet's default is random division unless `divideblock` is set. Ask the authors which was used. A random split on daily data would inflate R |
| B6 | Scaling | "z-score normalization to range" | UNCLEAR | Ambiguous (z-score or min-max?). Fit on all data or training only? Ours: training only |
| B7 | Optimiser | trainlm, "learning rate 0.01", "L2 1e-4", max 1000 epochs, early stopping | UNCLEAR [Verify] | Levenberg-Marquardt is not normally set by a learning rate; check MATLAB docs for what they really set |
| B8 | Epochs and time | Table 2: 14 / 30 / 35 epochs; 60-75 min | UNCLEAR | 14 epochs taking 60 min is odd for 15 neurons and ~1,400 training rows. Ask hardware/setup |
| B9 | Seeds and repeats | Not stated | UNCLEAR | We run 10+ seeds and report mean and spread |
| B10 | Hyperparameter search | Fig. 2 sweeps hidden size and "feedback layer size" (5 to 20+) | UNCLEAR | "Feedback layers" is not a standard term; ask. Tuning must use validation data only |

## C. Evaluation
| # | Item | What the paper says | Status | What we do |
|---|------|---------------------|--------|------------|
| C1 | Baselines | Abstract claims gains over baselines; none shown | UNCLEAR | Persistence, ridge, Burton-type (ours) |
| C2 | Units | None stated. Dst RMSE 0.051 cannot be nT | UNCLEAR | Likely normalised units. Ask |
| C3 | Table 1 consistency | MSE != RMSE squared: Dst 0.051 vs 0.37 (0.051 squared = 0.0026); Kp 1.04 vs 0.74 (1.04 squared = 1.08); Ap 2.88 vs 1.62 (2.88 squared = 8.29) | UNCLEAR | Compute all metrics ourselves from predictions |
| C4 | Abstract vs table | Abstract: RMSE as low as 0.011; Table 1: 0.05 | UNCLEAR | Ask |
| C5 | Table 1 caption | Says "for Dst" but lists three indices | minor | - |
| C6 | R = 0.99 level | Same R in train, validation, test for all three indices | CHECK | Our daily-mean Dst persistence has R = 0.674, RMSE = 11.2 nT (whole 2008-2019 file; quality report). Replicate and compare per split |
| C7 | Figure 4 | Caption: autocorrelation of errors; text: autocorrelation of indices; values up to about 3 | UNCLEAR | Autocorrelation cannot exceed 1. Ask |
| C8 | Case studies | 1 Jan, 10 May, 10 Oct 2024, visual only | UNCLEAR | Kp panels discuss 3-hour intervals although the model is daily. We report storm metrics numerically |
| C9 | Storm-level skill | None | UNCLEAR | Our storm metrics (RQ4) |

## D. Availability
- Code and data availability: not stated in the paper [Verify]. Corresponding author: Mostafa Hegy (e-mail in the paper).

### Draft e-mail to the corresponding author (edit before sending) [Added]
> Subject: Questions about "Performance evaluation of Neural Network Model ... Solar Cycle 25" (Annals of Geophysics 69, 2)
>
> Dear Dr. Hegy,
> We are two diploma students reproducing your NARX results as a graduation project. Could you share the code or help with these points?
> 1. Is the data division chronological (divideblock) or the MATLAB default? 2. Are the reported RMSE/MSE values in nT or normalised units, and which scaling was used (and fitted on which data)? 3. Table 1: MSE does not equal RMSE squared; which is correct? 4. Is the input at day t excluded from the forecast of day t (Eq. 2)? 5. Is N = 2072 or 2060 days? 6. How were Kp and Ap scaled (OMNI stores Kp x 10)? 
> Thank you, Ali Saad and Mennatollah
