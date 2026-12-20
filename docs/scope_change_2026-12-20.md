# Addendum A to the Master Document - Scope change (2026-12-20)

Source: notes from the doctor (paper author side) discussed with Ali. This addendum overrides the Master Document and
Proposal wherever they disagree. Attach it to the Master Document until the next full edition.

## 1. What changed
| Topic | Before | Now (choice made) |
|---|---|---|
| Targets | Dst core; Kp, Ap extensions | **Dst (main) + F10.7 (second target).** Kp and Ap are not used (1A) |
| Resolution | Hourly main + daily for the paper | **Daily is the main dataset.** Hourly stays as an optional extension and as the source of the storm catalogue (2B) |
| Time span | 2008-2019 hourly; paper uses about 5.6 years | **Full 2008-2019 for the main study + a paper-length window 2009-01-01 to 2014-08-21 (2,059 days) for the replication** (3B) |
| Solar cycle | Cycle 24 for training, Cycle 25 for testing | **Cycle 24 only.** No Cycle 25 data, no cross-cycle test (4A) |
| Extended download | Kp, Ap, 2020-2025 | **Cancelled** |

## 2. Honest consequences [Added]
1. **This is a method replication, not a result replication.** The paper's numbers are for Cycle 25 and for Dst, Kp, Ap. We cannot confirm or reject them directly.
   We can ask a narrower question: does the paper's recipe (NARX, 15 tanh neurons, delays 1-2, chronological 70/15/15) reach R about 0.99 on our Cycle 24 data, and how does it compare with persistence?
2. **F10.7 is not in the paper.** Its persistence R is already 0.982 (RMSE 5.67 sfu, N = 4,369 days), so a high R means nothing. We judge F10.7 by skill score vs persistence. Solar wind at Earth is not expected to drive F10.7 [Verify], so the solar-wind inputs may add little; finding that out is a valid result.
3. **Daily averaging hides storms.** Lowest hourly Dst: -234 nT. Lowest daily mean: -127 nT. Days with daily mean <= -50 nT: 71 (4 at <= -100 nT). So storm evaluation labels storm days from the hourly catalogue (a day is a storm day if any hour reaches the threshold: 327 days at <= -50 nT, 35 at <= -100 nT). [Decide] D12.
4. **Small test sets stay a problem.** Plain 70/15/15 on daily data: full period test = 657 days from 2018-03-15 with 14 episodes <= -50 nT and 1 <= -100 nT; window test = 309 days from 2013-10-17 with 7 and 1. Hence Split B (yearly expanding window) stays the main evaluation.

## 3. Updated research questions
| # | Question |
|---|---|
| RQ1 | Can a NARX-style next-day forecast of daily Dst be reproduced on the replication window, and how does it compare with persistence and a linear model? |
| RQ2 | Same question for F10.7 (second target): does any model beat persistence (skill score > 0)? |
| RQ3 | Do XGBoost and LSTM/GRU beat NARX and the baselines on daily Dst (and F10.7)? |
| RQ4 | How does skill change at 1, 2 and 3 days ahead? (Hourly horizons 1-24 h are an optional extension.) |
| RQ5 | How accurately do models forecast storm days and daily-mean depth during storms (labels from the hourly catalogue)? |
| ~~RQ5 old~~ | Cross-cycle transfer to Cycle 25: **dropped**; listed as future work |

## 4. Updated plan (14-week default; scale when D5 is known)
Phases keep their order. Changes: Phase 1 no longer downloads data; Phase 3 replicates NARX on the window and runs baselines for both targets; Phase 4 models run on daily data
(hourly only as an extension); Phase 5 uses Split A and Split B only (Split C removed).

## 5. Metrics and rules that do not change
Persistence baseline and skill score for every model; no random splits; scaling fitted on training data only; tuning on validation only;
always report units, sample size and storm-episode counts.
