# Storm catalogue v1 - summary (Dst, hourly, 2008-2019)

Catalogue file: `data/processed/storm_catalogue_v1.csv` (one row per episode and threshold).
Sample: 105,120 hourly Dst values, units nT. Dst has no missing values.
Episodes separated by at least 48 h (rule: time from last below-threshold hour to the next one is >= 48 h).

## Episode counts (whole file)
| Threshold | Episodes |
|---|---|
| Dst <= -50 nT (moderate) | 161 |
| Dst <= -100 nT (intense) | 26 |
| Dst <= -200 nT (very intense) | 1 |

Master Document / Proposal values (my earlier count): 161 / 26 / 1.

## Sensitivity to the wording of the 48 h rule [Decide]
| separation rule (h) | <= -50 nT | <= -100 nT | <= -200 nT |
|---|---|---|---|
| 47 | 163 | 26 | 1 |
| 48 | 161 | 26 | 1 |
| 49 | 161 | 26 | 1 |

## Episodes per year (by peak time)
| Year (peak) | <= -200 nT | <= -100 nT | <= -50 nT | Hours in year |
|---|---|---|---|---|
| 2008 | 0 | 0 | 5 | 8712 |
| 2009 | 0 | 0 | 1 | 8760 |
| 2010 | 0 | 0 | 8 | 8760 |
| 2011 | 0 | 3 | 12 | 8760 |
| 2012 | 0 | 6 | 21 | 8784 |
| 2013 | 0 | 3 | 22 | 8760 |
| 2014 | 0 | 1 | 13 | 8760 |
| 2015 | 1 | 7 | 28 | 8760 |
| 2016 | 0 | 3 | 18 | 8784 |
| 2017 | 0 | 2 | 19 | 8760 |
| 2018 | 0 | 1 | 7 | 8760 |
| 2019 | 0 | 0 | 7 | 8760 |

## Split A test period (last 15% of rows)
Test set starts 2018-03-15 00:00 UTC and runs to 2019-12-31 23:00 UTC
(N = 15,768 hourly values). Validation starts 2016-05-27 00:00 UTC.
Episodes with peak in the test period: **14** at <= -50 nT, **1** at <= -100 nT,
0 at <= -200 nT. (Master Document: 14 and 1.)

## Ten strongest episodes (<= -100 nT list)
| peak_time | peak_dst_nT | duration_h | hours_below |
|---|---|---|---|
| 2015-03-17 22:00 | -234 | 20 | 20 |
| 2015-06-23 04:00 | -198 | 22 | 19 |
| 2018-08-26 07:00 | -176 | 10 | 10 |
| 2015-12-20 22:00 | -166 | 19 | 19 |
| 2017-09-08 01:00 | -148 | 24 | 18 |
| 2011-10-25 01:00 | -147 | 9 | 9 |
| 2017-05-28 07:00 | -146 | 7 | 7 |
| 2012-03-09 08:00 | -145 | 11 | 11 |
| 2012-07-15 16:00 | -139 | 26 | 26 |
| 2013-03-17 20:00 | -132 | 5 | 5 |
