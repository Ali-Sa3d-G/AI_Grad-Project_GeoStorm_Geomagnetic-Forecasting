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
| E1 honest | correct chronological forecast | Dst: `0.697` / F10.7: `0.927` | Dst: `0.277` / F10.7: `-0.161` | no |
| E2 same-day inputs | the target day's own inputs leak in (checklist B3) | Dst: up to `0.864` |see `replication_report.md` | no |
| E3 random split | rows shuffled instead of cut in time (B5) |F10.7: `0.986`| F10.7: `0.028` | no (near 0.99 on F10.7 only) |
| E4 scaler on all data | scaling statistics include the test part (B6) | Dst: `0.696` / F10.7: `0.928` | Dst: `0.274` / F10.7: `-0.145` | no |

_Which mistake inflates the score most? Does any of them explain R = 0.99?_
**Answer:** **E3 (random split)** inflates `R` the most on `F10.7` (`0.986`), and **E2 (same-day leakage)** raises `Dst` the most among the diagnostics (up to `0.864`), while **E4** leaves scores virtually unchanged (`0.696` / `0.928`). **None** of them cleanly explains `R ≈ 0.99` across `train/val/test` on `Dst`, so the gap to the reference paper remains an open question.
## 4. What we found
1. Dst: _is the honest NARX better than persistence and ridge? by how much (skill)?_
  | Honest NARX (E1) beats persistence on A-window (N_test = 308, 19 storm days <= -50 nT; skill 0.277 vs 0.000, R_test 0.697 vs 0.623, RMSE 9.208 vs 10.83 nT) and on A-full (N_test = 651, 18 storm days; skill 0.352, R_test 0.760, RMSE 6.822 vs 8.47 nT), but does not beat ridge_l2 on A-window (skill 0.277 vs 0.299, R 0.707, RMSE 9.07 nT) and only matches it on A-full (skill 0.352, R 0.758, RMSE 6.82 nT) |

3. F10.7: _does the NARX beat persistence? why not (look at the target range in train vs test: train max 191.6 sfu, test max 253.3 sfu)?_
  | Honest NARX loses to persistence on both A-window (N_test = 308; skill -0.161, R_test 0.927 vs 0.930, RMSE 10.118 vs 9.39 sfu) and A-full (N_test = 650; skill -0.559, R_test 0.881 vs 0.917, RMSE 1.490 vs 1.19 sfu). Extrapolation above the training range is confirmed on A-window (train max 191.60 sfu vs test max 253.30 sfu; 10 test days above train_max from 2014-01-04 to 2014-07-09), whereas A-full has no days above train_max (255.00 sfu) and 5 days below train_min (63.40 vs 65.20 sfu); whether saturation explains the loss remains a hypothesis, not proof. E3 random split (R 0.986 vs persistence 0.985, skill 0.028) shows why skill matters more than R |


5. Delays and hidden size: _does the paper's setting (delays 2, 15 neurons) differ from the best validation setting by more than the seed spread?
   | On validation (N ~ 308), the paper setting (delays 2, 15 neurons) gives 10.373 nT for Dst vs 10.282 nT for the best cell (delays 3, 25 neurons), a 0.092 nT difference comparable to the seed spread (0.062 nT), so it is not meaningfully different. For F10.7, best is 4.947 sfu (delays 3, 5 neurons) vs 5.217 sfu for the paper setting (difference 0.270 sfu, seed spread 0.093 sfu) |

   
7. Seeds: _how much do the 10 seeds differ?
   | Seed-to-seed spread across the 10 seeds is small: R_test std is 0.003 (RMSE std 0.067 nT) on Dst A-window, 0.004 (0.050 nT) on Dst A-full, and 0.003-0.006 on F10.7 |

## 5. Limitations and Unexplained Gaps

1. **Gap to the reference paper (`R ≈ 0.99`):** We could not reproduce `R ≈ 0.99` across train/val/test on Dst. Honest NARX achieves `R_train = 0.798` and `R_test = 0.697`, and even adding same-day leakage (E2) only reaches `R_test = 0.864`. The exact source of the remaining gap in the reference paper is still unresolved.
2. **F10.7 extrapolation vs saturation:** For `F10.7` on `A-window`, numerical verification confirms extrapolation above the training range (`train_max = 191.60 sfu` vs `test_max = 253.30 sfu`; `10` test days exceed `train_max` between `2014-01-04` and `2014-07-09`). However, `A-full` has no days above `train_max` (`255.00 sfu`, with `5` days below `train_min`: `63.40` vs `65.20 sfu`) and still loses to persistence (`skill = -0.559`). Whether `tanh` saturation alone explains the loss remains a hypothesis, not a proven cause.
3. **Small storm sample & split differences:** Evaluation results differ between `A-window` (`N_test = 308`) and `A-full` (`N_test = 650–651`), and the scarcity of intense geomagnetic storms limits how reliably storm-focused metrics generalize.

## 6. Open Questions for Supervisor

- **B3 / B5 / B6 / C2:** Confirm the methodological choices and reference-paper assumptions for Phase 4 before freezing the final modeling protocol.
- **Model choice for F10.7:** Given that the simplest validation-sweep configuration (`delays = 3, 5 neurons`, `4.947 sfu`) clearly outperforms the paper setting (`delays = 2, 15 neurons`, `5.217 sfu`), should we drop the paper-setting NARX for F10.7 in favor of simpler baselines/architectures?
- **Extrapolation handling:** Should Phase 4 test alternative output activations / unbounded scalers or linear-residual architectures to handle F10.7 values exceeding the training maximum?
