"""Build the DAILY dataset from the hourly table (main resolution of the project).

Run:  python -m src.build_daily
Input : data/interim/omni_hourly_v0.csv
Output: data/interim/omni_daily_v0.csv  and  omni_daily_v0_build_log.json

Rules
  * Day = UTC calendar day (24 hourly values).
  * Solar-wind variables: mean of the valid hours; set to NaN if fewer than
    MIN_VALID_HOURS_PER_DAY (18) hours are valid.            [Decide] D10
  * dst  : mean of the 24 hourly Dst values (Dst has no missing values) = the daily target.
  * dst_min : lowest hourly Dst of the day (kept to label storm days; the daily mean hides storm peaks).
  * f107 : the daily value (F10.7 is one value per day, repeated hourly; checked, not averaged).
  * storm flags come from HOURLY Dst: 1 if any hour of the day is <= -50 (or <= -100) nT.
  * No interpolation here (Phase 2).
"""
import json

import numpy as np
import pandas as pd

from src.config import (DAILY_CSV, DAILY_LOG, INTERIM_DIR, MIN_VALID_HOURS_PER_DAY,
                        REPLICATION_WINDOW, SOLAR_WIND_NAMES)
from src.data_io import load_parsed


def build_daily(df: pd.DataFrame):
    days = df.index.normalize()
    g_all = df.groupby(days)

    hours_per_day = g_all["dst"].size()
    assert (hours_per_day == 24).all(), "a day with fewer than 24 hourly rows"

    sw = df[SOLAR_WIND_NAMES].groupby(days)
    n_valid = sw.count()                               # valid hours per day and variable
    means_any = sw.mean()                              # mean of whatever hours exist
    means = means_any.where(n_valid >= MIN_VALID_HOURS_PER_DAY)

    out = means.copy()
    out["dst"] = g_all["dst"].mean()
    out["dst_min"] = g_all["dst"].min()
    f = g_all["f107"].agg(["nunique", "first"])
    assert (f["nunique"] <= 1).all(), "F10.7 changes within a day - not a daily value"
    out["f107"] = f["first"]
    out["valid_hours_min"] = n_valid.min(axis=1).astype(int)
    out["storm_hour_le_m50"] = (out["dst_min"] <= -50).astype(int)
    out["storm_hour_le_m100"] = (out["dst_min"] <= -100).astype(int)
    out.index.name = "date_utc"

    affected = {c: int(((n_valid[c] > 0) & (n_valid[c] < MIN_VALID_HOURS_PER_DAY)).sum())
                for c in SOLAR_WIND_NAMES}      # days that the 18 h rule turns into NaN
    return out, affected


def main():
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    df = load_parsed()
    day, affected = build_daily(df)

    steps = day.index.to_series().diff().dropna().unique()
    assert len(steps) == 1 and steps[0] == pd.Timedelta("1D"), "gaps in the daily index"
    assert not day.index.duplicated().any()

    day.to_csv(DAILY_CSV, date_format="%Y-%m-%d")

    w = day.loc[REPLICATION_WINDOW[0]:REPLICATION_WINDOW[1]]
    log = {
        "rows_days": len(day), "start": str(day.index[0].date()), "end": str(day.index[-1].date()),
        "min_valid_hours_per_day": MIN_VALID_HOURS_PER_DAY,
        "missing_days": {c: int(day[c].isna().sum()) for c in SOLAR_WIND_NAMES + ["f107"]},
        "days_turned_to_nan_by_validity_rule": affected,
        "replication_window": {"start": REPLICATION_WINDOW[0], "end": REPLICATION_WINDOW[1], "days": len(w)},
    }
    DAILY_LOG.write_text(json.dumps(log, indent=2) + "\n")

    print(f"Daily rows: {len(day):,}  {log['start']} -> {log['end']}  (UTC days, no gaps)")
    print(f"Replication window {REPLICATION_WINDOW[0]} -> {REPLICATION_WINDOW[1]}: {len(w):,} days")
    print(f"\nVariable      missing days   days set to NaN only by the {MIN_VALID_HOURS_PER_DAY}-hour rule")
    for c in SOLAR_WIND_NAMES + ["f107"]:
        print(f"{c:<13} {log['missing_days'][c]:>10,}   {affected.get(c, 0):>10,}")
    print(f"\nDaily Dst (mean) range: {day['dst'].min():.1f} to {day['dst'].max():.1f} nT; "
          f"lowest hourly Dst in any day: {day['dst_min'].min():.0f} nT")
    print(f"Days with any hour <= -50 nT: {int(day['storm_hour_le_m50'].sum())}; "
          f"<= -100 nT: {int(day['storm_hour_le_m100'].sum())}")
    print(f"Saved: {DAILY_CSV.name}")


if __name__ == "__main__":
    main()
