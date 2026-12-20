# Data-quality report - OMNI hourly, Solar Cycle 24 (parsed v0)

Input: `data/interim/omni_hourly_v0.csv` (fill codes already converted to NaN; nothing interpolated).

## 1. Structure
| Check | Result |
|---|---|
| Rows | 105,120 |
| Span (UTC) | 2008-01-04 00:00 to 2019-12-31 23:00 |
| Duplicate timestamps | 0 |
| Distinct time steps | 1 h |
| Dst missing values | 0 |
| Dst is integer-valued | True |

## 2. Completeness and gaps (hours)
| Variable | Missing hours | Missing % | Gaps | Longest gap (h) | Gaps <= 3 h | Gaps > 3 h | Hours in gaps > 3 h |
|---|---|---|---|---|---|---|---|
| b_scalar | 7 | 0.007 | 2 | 6 | 1 | 1 | 6 |
| bz_gsm | 33 | 0.031 | 3 | 20 | 1 | 2 | 32 |
| temperature | 270 | 0.257 | 64 | 24 | 46 | 18 | 206 |
| density | 808 | 0.769 | 104 | 54 | 52 | 52 | 728 |
| speed | 15 | 0.014 | 5 | 6 | 3 | 2 | 10 |
| pressure | 816 | 0.776 | 108 | 54 | 56 | 52 | 728 |
| ey | 41 | 0.039 | 6 | 20 | 3 | 3 | 36 |
| f107 | 120 | 0.114 | 5 | 24 | 0 | 5 | 120 |
| ANY input | 993 | 0.945 | 139 | 54 | 81 | 58 | 879 |

Reading: almost all gaps are short. The rule "interpolate gaps up to about 3 h, mark longer ones"
can be judged from the two right-hand columns. Longer gaps stay NaN and those hours are excluded from training/testing windows that need them. [Decide] final interpolation limit.

### Hours with at least one missing input, by year
| Year | Hours missing >=1 input | Hours | %  |
|---|---|---|---|
| 2008 | 97 | 8712 | 1.11 |
| 2009 | 84 | 8760 | 0.96 |
| 2010 | 139 | 8760 | 1.59 |
| 2011 | 101 | 8760 | 1.15 |
| 2012 | 109 | 8784 | 1.24 |
| 2013 | 8 | 8760 | 0.09 |
| 2014 | 263 | 8760 | 3.00 |
| 2015 | 63 | 8760 | 0.72 |
| 2016 | 28 | 8784 | 0.32 |
| 2017 | 38 | 8760 | 0.43 |
| 2018 | 6 | 8760 | 0.07 |
| 2019 | 57 | 8760 | 0.65 |

## 3. Ranges (units as in the data dictionary)
| Variable | Unit | Min | Median | Max |
|---|---|---|---|---|
| b_scalar | nT | 0.400 | 4.600 | 40.100 |
| bz_gsm | nT | -26.200 | 0.000 | 33.700 |
| temperature | K | 3299.000 | 59401.000 | 3381460.000 |
| density | cm^-3 | 0.100 | 4.800 | 137.200 |
| speed | km/s | 233.000 | 393.000 | 878.000 |
| pressure | nPa | 0.040 | 1.470 | 40.930 |
| ey | mV/m | -17.320 | 0.000 | 17.700 |
| dst | nT | -234.000 | -8.000 | 77.000 |
| f107 | sfu | 63.400 | 83.300 | 255.000 |

F10.7 is a daily value: 100.0% of days have a single F10.7 value repeated over the day.

## 4. Internal unit checks (evidence only) [Verify]
- Ey vs -V x Bz x 1e-3 (V in km/s, Bz in nT gives mV/m): correlation 0.9998, slope 1.000 (N = 104,277).
- Flow pressure vs 1.6726e-6 x N x V^2 (proton mass; N in cm^-3, V in km/s gives nPa): correlation 0.9919, median ratio 1.121.
  A ratio slightly above 1 is expected if the listed pressure also includes a helium (alpha-particle) contribution [Verify].
Correlations near 1 and ratios near 1 mean nT, km/s, cm^-3, mV/m and nPa are consistent with each other.
This does not replace reading the OMNIWeb documentation.

## 5. Persistence baselines (reference scores; whole 2008-2019 file)
| Baseline | N | R | RMSE (nT) | MAE (nT) |
|---|---|---|---|---|
| Hourly Dst, repeat last hour (1 h ahead) | 105119 | 0.974 | 3.642 | 2.408 |
| Daily-mean Dst, repeat today (1 day ahead) | 4379 | 0.674 | 11.214 | 7.118 |

Storm context for these numbers: 2,549 hours at Dst <= -50 nT in the file; 161 episodes <= -50 nT, 26 <= -100 nT, 1 <= -200 nT (see storm catalogue summary).
These are not test-set scores. Test-set persistence for each split is computed in Phase 3.
Compare with the paper: it reports R about 0.99 for next-day Dst; our daily persistence R is 0.67.
