# Storm catalogue v1 - summary (Dst, hourly source, 2008-2019)

Catalogue file: `data/processed/storm_catalogue_v1.csv` (one row per episode and threshold).
Sample: 105,120 hourly Dst values, units nT. Dst has no missing values.
Episodes separated by at least 48 h (time from last below-threshold hour to the next one is >= 48 h).
The catalogue is built from HOURLY Dst because daily means hide storms. It is used to label storm days in the daily models.

## Episode counts (whole file)
| Threshold | Episodes |
|---|---|
| Dst <= -50 nT (moderate) | 161 |
| Dst <= -100 nT (intense) | 26 |
| Dst <= -200 nT (very intense) | 1 |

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

## Split A (chronological 70/15/15 on DAILY rows): full period and replication window
Episodes are counted by peak time. "all" = whole dataset, "test" = from the test start date to the end.
| Dataset | Days | Train days | Val days | Test days | Test starts | Episodes <= -50 (all) | <= -100 (all) | Episodes <= -50 (test) | <= -100 (test) |
|---|---|---|---|---|---|---|---|---|---|
| Full 2008-2019 | 4380 | 3066 | 657 | 657 | 2018-03-15 | 161 | 26 | 14 | 1 |
| Window 2009-01-01 to 2014-08-21 | 2059 | 1441 | 309 | 309 | 2013-10-17 | 68 | 13 | 7 | 1 |

Reading: the test part of a plain 70/15/15 split holds very few storms in both datasets (see the "test" columns).
Results must always report these counts. The main evaluation (Split B, yearly expanding window) is built in Phase 5.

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
