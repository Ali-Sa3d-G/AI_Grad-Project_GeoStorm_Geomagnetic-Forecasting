"""Phase 2, Step 1: clean the daily table -> data/processed/daily_clean_v1.csv

Run (from the repository root):
    python -m src.clean_daily                    # uses MAX_FILL_DAYS from src/config.py (1)
    python -m src.clean_daily --max-fill-days 2  # sensitivity check

Input : data/interim/omni_daily_v0.csv   (never modified)
Output: data/processed/daily_clean_v1.csv and daily_clean_v1_log.json

Rules
  R1  Dst is never edited.                                   (asserted)
  R2  F10.7 as a TARGET (`f107`) is never edited. Missing days stay NaN and are skipped in evaluation.
  R3  INPUT columns (7 solar-wind variables) and the INPUT copy of F10.7 (`f107_in`) are filled with
      the last known value for at most MAX_FILL_DAYS consecutive days (causal forward fill).
      Why not interpolate? Interpolation uses the NEXT day's value, which for a forecast is
      information from the future (leakage). Forward fill only looks back.
  R4  Longer gaps stay NaN; those rows are marked complete_inputs = 0 and are excluded from model tables.
  R5  Values outside generous physical limits are COUNTED and reported, never deleted.
  R6  Every row says how many cells were filled (n_filled) and whether its inputs are complete.
"""
import argparse
import json

import numpy as np
import pandas as pd

from src.config import (CLEAN_CSV, CLEAN_LOG, MAX_FILL_DAYS, PLAUSIBLE_RANGES, PROCESSED_DIR,
                        REPLICATION_WINDOW, SECOND_TARGET, SOLAR_WIND_NAMES)
from src.data_io import load_daily

INPUT_COLS = SOLAR_WIND_NAMES + ["f107_in"]


def clean(day: pd.DataFrame, max_fill_days: int):
    out = day.copy()
    out["f107_in"] = out[SECOND_TARGET]            # input copy of F10.7; the target column stays raw
    before = out[INPUT_COLS].copy()
    na_before = before.isna()

    filled = before.ffill(limit=max_fill_days)     # causal: last known value, limited run length
    out[INPUT_COLS] = filled

    # integrity: only cells that were NaN may have changed
    assert np.array_equal(filled.to_numpy()[~na_before.to_numpy()], before.to_numpy()[~na_before.to_numpy()]), \
        "a non-missing value was changed"
    assert out["dst"].equals(day["dst"]), "Dst changed"
    assert out[SECOND_TARGET].equals(day[SECOND_TARGET]), "F10.7 target changed"

    was_filled = na_before & filled.notna()
    out["n_filled"] = was_filled.sum(axis=1).astype(int)
    out["complete_inputs"] = (~filled.isna().any(axis=1)).astype(int)
    out["f107_target_ok"] = out[SECOND_TARGET].notna().astype(int)
    return out, was_filled


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-fill-days", type=int, default=MAX_FILL_DAYS)
    args = ap.parse_args(argv)
    k = args.max_fill_days
    assert k >= 1, "max-fill-days must be at least 1"

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    day = load_daily()
    out, was_filled = clean(day, k)

    # range flags (count only)
    out_of_range = {}
    for c, (lo, hi) in PLAUSIBLE_RANGES.items():
        out_of_range[c] = int(((out[c] < lo) | (out[c] > hi)).sum())

    out.to_csv(CLEAN_CSV, date_format="%Y-%m-%d")

    w0, w1 = REPLICATION_WINDOW
    win = out.loc[w0:w1]
    bad = out[out["complete_inputs"] == 0]
    log = {
        "max_fill_days": k, "rows": len(out), "start": str(out.index[0].date()), "end": str(out.index[-1].date()),
        "cells_missing_before": int(day[SOLAR_WIND_NAMES].isna().sum().sum() + day[SECOND_TARGET].isna().sum()),
        "cells_filled_total": int(was_filled.sum().sum()),
        "cells_filled_per_column": {c: int(was_filled[c].sum()) for c in INPUT_COLS},
        "rows_with_incomplete_inputs": int(len(bad)),
        "rows_with_incomplete_inputs_in_window": int((win["complete_inputs"] == 0).sum()),
        "incomplete_input_dates": [str(d.date()) for d in bad.index],
        "rows_f107_target_missing": int((out["f107_target_ok"] == 0).sum()),
        "out_of_plausible_range": out_of_range,
    }
    CLEAN_LOG.write_text(json.dumps(log, indent=2) + "\n")

    print(f"Clean daily table: {len(out):,} days, {log['start']} -> {log['end']}   (max fill = {k} day(s))")
    print(f"Cells filled: {log['cells_filled_total']} of {log['cells_missing_before']} missing "
          f"(per column: { {c: n for c, n in log['cells_filled_per_column'].items() if n} })")
    print(f"Rows with incomplete inputs (excluded from model tables): {log['rows_with_incomplete_inputs']} "
          f"({100 * log['rows_with_incomplete_inputs'] / len(out):.2f}%); in replication window: "
          f"{log['rows_with_incomplete_inputs_in_window']} of {len(win):,}")
    print(f"Days where the F10.7 TARGET is missing (never filled): {log['rows_f107_target_missing']}")
    print(f"Dst edited: no (asserted). Values outside plausible ranges: {sum(out_of_range.values())}")
    print(f"Saved: {CLEAN_CSV.relative_to(CLEAN_CSV.parents[2])}")


if __name__ == "__main__":
    main()
