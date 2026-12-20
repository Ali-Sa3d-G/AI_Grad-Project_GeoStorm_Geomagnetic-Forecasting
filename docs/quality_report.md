# Data-quality report - OMNI, Solar Cycle 24 (parsed v0)

Inputs: `data/interim/omni_hourly_v0.csv` and `omni_daily_v0.csv` (fill codes already NaN; nothing interpolated).
Scope: targets Dst (main) and F10.7 (second); daily is the main resolution; hourly is kept as an extension.

# PART A - DAILY dataset (main)

## A1. Structure
| Check | Result |
|---|---|
| Rows (days) | 4,380 |
| Span (UTC days) | 2008-01-04 to 2019-12-31 |
| Distinct time steps | 1 day |
| Replication window | 2009-01-01 to 2014-08-21: 2,059 days |
| Dst (daily mean) missing days | 0 |
| F10.7 missing days | 5 |

## A2. Missing days per variable
| Variable | Missing days | Missing % | Days lost only to the 18 h rule |
|---|---|---|---|
| b_scalar | 0 | 0.00 | 0 |
| bz_gsm | 2 | 0.05 | 2 |
| temperature | 12 | 0.27 | 12 |
| density | 45 | 1.03 | 42 |
| speed | 0 | 0.00 | 0 |
| pressure | 45 | 1.03 | 42 |
| ey | 2 | 0.05 | 2 |
| f107 | 5 | 0.11 | 0 |

The last column counts days that have some valid hours but fewer than 18, so the validity rule set them to NaN [Decide] D10.

### F10.7 missing runs (days)
| From | To | Days |
|---|---|---|
| 2008-02-03 | 2008-02-03 | 1 |
| 2008-12-21 | 2008-12-21 | 1 |
| 2011-01-01 | 2011-01-01 | 1 |
| 2012-01-01 | 2012-01-01 | 1 |
| 2015-01-13 | 2015-01-13 | 1 |

## A3. Storm days (counts come from the hourly Dst)
| Period | Days | Days with any hour <= -50 nT | Days with any hour <= -100 nT | Days with daily mean <= -50 nT | Days with daily mean <= -100 nT | Lowest daily mean (nT) |
|---|---|---|---|---|---|---|
| 2008-2019 | 4380 | 327 | 35 | 71 | 4 | -127.0 |
| 2009-01-01 to 2014-08-21 | 2059 | 141 | 16 | 36 | 0 | -97.8 |

Daily averaging hides storms: compare "any hour" counts with "daily mean" counts.

## A4. Persistence baselines (reference scores; "repeat the previous value")
| Target | Period | Horizon | Unit | N | R | RMSE | MAE | Target std |
|---|---|---|---|---|---|---|---|---|
| Dst hourly | 2008-2019 | 1 h | nT | 105119 | 0.974 | 3.642 | 2.408 | 15.848 |
| Dst daily mean | 2008-2019 | 1 day | nT | 4379 | 0.674 | 11.214 | 7.118 | 13.890 |
| F10.7 daily | 2008-2019 | 1 day | sfu | 4369 | 0.982 | 5.672 | 2.848 | 29.859 |
| Dst daily mean | 2009-01-01 to 2014-08-21 | 1 day | nT | 2058 | 0.644 | 11.425 | 7.332 | 13.552 |
| F10.7 daily | 2009-01-01 to 2014-08-21 | 1 day | sfu | 2054 | 0.983 | 5.655 | 3.444 | 30.292 |

These are whole-period reference scores, NOT test-set scores. Skill score of persistence is 0 by definition; every model is judged against these rows (skill = 1 - model MSE / persistence MSE).
- Dst, daily: R = 0.674, RMSE = 11.21 nT (N = 4,379). Target std = 13.9 nT.
- F10.7, daily: R = 0.982, RMSE = 5.67 sfu (N = 4,369). Target std = 29.9 sfu.
  Because F10.7 changes slowly, a high R (such as the paper's 0.99 for other indices) is almost automatic. Judge F10.7 by skill score and RMSE vs persistence, never by R alone.

# PART B - HOURLY table (extension, and source of the storm catalogue)

## B1. Structure
| Check | Result |
|---|---|
| Rows | 105,120 |
| Span (UTC) | 2008-01-04 00:00 to 2019-12-31 23:00 |
| Duplicate timestamps | 0 |
| Distinct time steps | 1 h |
| Dst missing values | 0 |
| Dst is integer-valued | True |

## B2. Completeness and gaps (hours)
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

Almost all gaps are short. The rule "interpolate gaps up to about 3 h, mark longer ones" can be judged from the right-hand columns.
Longer gaps stay NaN. [Decide] final interpolation limit.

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

## B3. Ranges (units as in the data dictionary)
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

## B4. Internal unit checks (evidence only) [Verify]
- Ey vs -V x Bz x 1e-3 (V in km/s, Bz in nT gives mV/m): correlation 0.9998, slope 1.000 (N = 104,277).
- Flow pressure vs 1.6726e-6 x N x V^2 (proton mass; N in cm^-3, V in km/s gives nPa): correlation 0.9919, median ratio 1.121.
  A ratio slightly above 1 is expected if the listed pressure also includes a helium (alpha-particle) contribution [Verify].
Correlations near 1 and ratios near 1 mean nT, km/s, cm^-3, mV/m and nPa are consistent with each other.
This does not replace reading the OMNIWeb documentation.
