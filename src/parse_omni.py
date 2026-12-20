"""Day 2: parse the OMNIWeb listing 24.txt, convert fill codes to missing, save.

Run from the repository root:
    python -m src.parse_omni

Input : data/raw/24.txt                      (never modified)
Output: data/interim/omni_hourly_v0.csv      (clean table, hourly, UTC)
        data/interim/omni_hourly_v0.parquet  (same table, only if pyarrow is installed)
        data/interim/omni_hourly_v0_parse_log.json

Rules applied (Master Document, Section 5):
  * fill codes -> NaN (one code per variable, from src/config.py)
  * NO interpolation here (that is Phase 2) and Dst is never edited
  * strict structural checks: any surprise stops the script
"""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from src.config import (FILL_CODES, INPUT_NAMES, INTERIM_DIR, PARSE_LOG,
                        PARSED_CSV, PARSED_PARQUET, RAW_FILE, VAR_NAMES, VARIABLES)

HEADER_MARK = "YEAR DOY HR"
# a data row = year, doy, hour, then 9 numeric fields
DATA_ROW = re.compile(r"^\s*\d{4}\s+\d{1,3}\s+\d{1,2}(\s+-?\d+\.?\d*){9}\s*$")


def read_listing(path):
    """Return (rows, skipped_lines). Text mode handles the CRLF line endings."""
    rows, skipped, header_seen = [], [], False
    with open(path, "r", encoding="ascii") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.strip().startswith(HEADER_MARK):
                header_seen = True
                skipped.append(line)
            elif DATA_ROW.match(line):
                if not header_seen:
                    raise ValueError("data row found before the column header")
                rows.append(line.split())
            else:
                skipped.append(line)
    if not header_seen:
        raise ValueError(f"column header '{HEADER_MARK}' not found")
    return rows, skipped


def build_table(rows):
    cols = ["year", "doy", "hour"] + VAR_NAMES
    df = pd.DataFrame(rows, columns=cols).astype(float)
    t = (pd.to_datetime(df["year"].astype(int).astype(str), format="%Y")
         + pd.to_timedelta(df["doy"] - 1, unit="D")
         + pd.to_timedelta(df["hour"], unit="h"))
    df = df.drop(columns=["year", "doy", "hour"])
    df.index = pd.DatetimeIndex(t, name="time_utc")
    return df


def check_time_axis(df):
    assert df.index.is_monotonic_increasing, "timestamps not sorted"
    assert not df.index.duplicated().any(), "duplicate timestamps"
    steps = df.index.to_series().diff().dropna().unique()
    assert len(steps) == 1 and steps[0] == pd.Timedelta("1h"), f"gaps or irregular steps: {steps}"


def apply_fill_codes(df):
    """Replace each variable's fill code by NaN; return counts. Dst has no fill code."""
    counts = {}
    for name, code in FILL_CODES.items():
        mask = df[name] == code        # exact match is safe: same decimal text -> same float
        counts[name] = int(mask.sum())
        df.loc[mask, name] = np.nan
    # Dst: OMNI's usual fill would be 99999; the header lists none. Make sure none exist.
    assert not (df["dst"] >= 9999).any(), "Dst contains a fill-like value"
    return counts


def main():
    if not RAW_FILE.exists():
        sys.exit(f"{RAW_FILE} not found. Run: python setup_project.py --source <path to 24.txt>")
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)

    rows, skipped = read_listing(RAW_FILE)
    df = build_table(rows)
    check_time_axis(df)
    n_rows = len(df)

    fill_counts = apply_fill_codes(df)

    # Sanity: no fill-like values may remain (all remaining values must be below the code)
    for name, code in FILL_CODES.items():
        assert df[name].max() < code, f"{name}: value >= fill code remains"

    df["dst"] = df["dst"].astype("int16")  # Dst is an integer index with no missing values

    # ---- save -------------------------------------------------------------
    df.to_csv(PARSED_CSV, date_format="%Y-%m-%d %H:%M")
    parquet_saved = False
    try:
        df.to_parquet(PARSED_PARQUET)
        parquet_saved = True
    except ImportError:
        pass  # CSV is the master copy; install pyarrow to also get parquet

    # ---- log + printed summary -------------------------------------------
    miss_any = df[INPUT_NAMES].isna().any(axis=1)
    log = {
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_file": RAW_FILE.name,
        "source_sha256": hashlib.sha256(RAW_FILE.read_bytes()).hexdigest(),
        "rows": n_rows,
        "start": str(df.index[0]), "end": str(df.index[-1]),
        "skipped_non_data_lines": len(skipped),
        "fill_code_counts": fill_counts,
        "missing_pct": {c: round(100 * float(df[c].isna().mean()), 3) for c in VAR_NAMES},
        "hours_missing_any_input": int(miss_any.sum()),
        "hours_missing_any_input_pct": round(100 * float(miss_any.mean()), 3),
        "dst_min_nT": int(df["dst"].min()), "dst_min_time": str(df["dst"].idxmin()),
        "dst_max_nT": int(df["dst"].max()),
        "parquet_saved": parquet_saved,
    }
    PARSE_LOG.write_text(json.dumps(log, indent=2) + "\n")

    print(f"Rows: {n_rows:,}   {log['start']} -> {log['end']} (UTC, hourly, no gaps/duplicates)")
    print(f"Non-data lines skipped (header/footer): {len(skipped)}")
    print("\nVariable      unit    fill code   fill count   missing %   min .. max")
    for v in VARIABLES:
        c = df[v.name]
        code = "none" if v.fill is None else f"{v.fill:g}"
        print(f"{v.name:<13} {v.unit:<7} {code:<11} {fill_counts.get(v.name, 0):>10,}   "
              f"{100 * c.isna().mean():>8.3f}   {c.min():g} .. {c.max():g}")
    print(f"\nHours missing at least one input: {log['hours_missing_any_input']:,} "
          f"({log['hours_missing_any_input_pct']}%)")
    print(f"Dst range: {log['dst_min_nT']} to {log['dst_max_nT']} nT; "
          f"minimum at {log['dst_min_time']}")
    print(f"\nSaved: {PARSED_CSV.relative_to(PARSED_CSV.parents[2])}"
          + (f" and {PARSED_PARQUET.name}" if parquet_saved else " (install pyarrow for parquet)"))


if __name__ == "__main__":
    main()
