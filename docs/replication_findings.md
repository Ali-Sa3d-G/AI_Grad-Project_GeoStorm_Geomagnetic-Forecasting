# NARX replication - findings (written by the team, about 2 pages)

Source of numbers: docs/replication_report.md (generated), docs/narx_sweep_val.md, docs/baselines_split_a.md.
Rules: every statement has a number with its unit and N. Say clearly what is a result and what is only a hypothesis [Verify].
Delete the prompts in italics when you answer.

## 1. What we did
_Paper recipe (15 tanh neurons, delays 1:2, open loop), Dst and F10.7, next day, Cycle 24 window 2009-01-01 to 2014-08-21 (and the full 2008-2019 split for comparison).
Protocol fixed before scoring the test part: seeds 0-9, early stopping on validation only, scaler fitted on training only, test scored once per seed._

## 2. Paper vs ours (fill the right-hand column from the report)
| Item | Paper (Cycle 25, 2020-2025) | Ours, Dst, window (Cycle 24) |
|N_test = 308|
| R train / validation / test | 0.99 / 0.99 / 0.99 |0.798 / 0.742 / 0.697 |
| Test RMSE | 0.051 (units not stated) | 9.208 nT (std = 0.067 nT) |
| Persistence R on the same test rows | not reported | 0.623 (RMSE = 10.83 nT) |
| Skill vs persistence | not reported | 0.277 |
| Spread across seeds | not reported | R_test std = 0.003; RMSE_test std = 0.067 nT |

## 3. Candidate explanations we tested
| Test | What it simulates | R_test | Skill | Reaches R = 0.99? |
|---|---|---|---|---|
| E1 honest | correct chronological forecast | _..._ | _..._ | no/yes |
| E2 same-day inputs | the target day's own inputs leak in (checklist B3) | _..._ | _..._ | _..._ |
| E3 random split | rows shuffled instead of cut in time (B5) | _..._ | _..._ | _..._ |
| E4 scaler on all data | scaling statistics include the test part (B6) | _..._ | _..._ | _..._ |

_Which mistake inflates the score most? Does any of them explain R = 0.99?_

## 4. What we found
1. Dst: _is the honest NARX better than persistence and ridge? by how much (skill)?_
  | Honest NARX (E1) beats persistence on A-window (N_test = 308, 19 storm days <= -50 nT; skill 0.277 vs 0.000, R_test 0.697 vs 0.623, RMSE 9.208 vs 10.83 nT) and on A-full (N_test = 651, 18 storm days; skill 0.352, R_test 0.760, RMSE 6.822 vs 8.47 nT), but does not beat ridge_l2 on A-window (skill 0.277 vs 0.299, R 0.707, RMSE 9.07 nT) and only matches it on A-full (skill 0.352, R 0.758, RMSE 6.82 nT) |

3. F10.7: _does the NARX beat persistence? why not (look at the target range in train vs test: train max 191.6 sfu, test max 253.3 sfu)?_
  | Honest NARX loses to persistence on both A-window (N_test = 308; skill -0.161, R_test 0.927 vs 0.930, RMSE 10.118 vs 9.39 sfu) and A-full (N_test = 650; skill -0.559, R_test 0.881 vs 0.917, RMSE 1.490 vs 1.19 sfu). Extrapolation above the training range is confirmed on A-window (train max 191.60 sfu vs test max 253.30 sfu; 10 test days above train_max from 2014-01-04 to 2014-07-09), whereas A-full has no days above train_max (255.00 sfu) and 5 days below train_min (63.40 vs 65.20 sfu); whether saturation explains the loss remains a hypothesis, not proof. E3 random split (R 0.986 vs persistence 0.985, skill 0.028) shows why skill matters more than R |


5. Delays and hidden size: _does the paper's setting (delays 2, 15 neurons) differ from the best validation setting by more than the seed spread?
   | On validation (N ~ 308), the paper setting (delays 2, 15 neurons) gives 10.373 nT for Dst vs 10.282 nT for the best cell (delays 3, 25 neurons), a 0.092 nT difference comparable to the seed spread (0.062 nT), so it is not meaningfully different. For F10.7, best is 4.947 sfu (delays 3, 5 neurons) vs 5.217 sfu for the paper setting (difference 0.270 sfu, seed spread 0.093 sfu) |

   
7. Seeds: _how much do the 10 seeds differ?
   | Seed-to-seed spread across the 10 seeds is small: R_test std is 0.003 (RMSE std 0.067 nT) on Dst A-window, 0.004 (0.050 nT) on Dst A-full, and 0.003-0.006 on F10.7 |

## 5. What we cannot explain / limits
_The paper's R = 0.99 in train, validation and test. Different cycle, different data window, unknown scaling, unknown split. Test set sizes and storm counts: ..._

## 6. For the doctor
_Which of the questions in the checklist (B3, B5, B6, C2, C3) are still open after these results? What do we want to ask?_
