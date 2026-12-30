# NARX replication - findings (written by the team, about 2 pages)

Source of numbers: docs/replication_report.md (generated), docs/narx_sweep_val.md, docs/baselines_split_a.md.
Rules: every statement has a number with its unit and N. Say clearly what is a result and what is only a hypothesis [Verify].
Delete the prompts in italics when you answer.

## 1. What we did
_Paper recipe (15 tanh neurons, delays 1:2, open loop), Dst and F10.7, next day, Cycle 24 window 2009-01-01 to 2014-08-21 (and the full 2008-2019 split for comparison).
Protocol fixed before scoring the test part: seeds 0-9, early stopping on validation only, scaler fitted on training only, test scored once per seed._

## 2. Paper vs ours (fill the right-hand column from the report)
| Item | Paper (Cycle 25, 2020-2025) | Ours, Dst, window (Cycle 24) |
|---|---|---|
| R train / validation / test | 0.99 / 0.99 / 0.99 | _..._ |
| Test RMSE | 0.051 (units not stated) | _... nT_ |
| Persistence R on the same test rows | not reported | _..._ |
| Skill vs persistence | not reported | _..._ |
| Spread across seeds | not reported | _..._ |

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
2. F10.7: _does the NARX beat persistence? why not (look at the target range in train vs test: train max 191.6 sfu, test max 253.3 sfu)?_
3. Delays and hidden size: _does the paper's setting (delays 2, 15 neurons) differ from the best validation setting by more than the seed spread?_
4. Seeds: _how much do the 10 seeds differ?_

## 5. What we cannot explain / limits
_The paper's R = 0.99 in train, validation and test. Different cycle, different data window, unknown scaling, unknown split. Test set sizes and storm counts: ..._

## 6. For the doctor
_Which of the questions in the checklist (B3, B5, B6, C2, C3) are still open after these results? What do we want to ask?_
