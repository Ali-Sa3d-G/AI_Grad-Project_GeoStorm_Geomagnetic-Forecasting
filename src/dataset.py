"""Phase 2, Step 2: leakage-safe supervised tables from the clean daily table.

Run:  python -m src.dataset
Input : data/processed/daily_clean_v1.csv
Output: data/processed/sup_<target>_h<H>_l<L>.csv   (targets dst, f107; horizons 1, 2, 3 days; L = 2 lags)
        results/supervised_summary.csv

HOW A ROW IS BUILT (this is the whole point of the file)
  * One row = one FORECAST ORIGIN, the last day whose data we know (index `origin_date`).
  * Target y = the target's daily value on day  origin + H  (H = 1, 2 or 3 days).
  * Inputs = values on days origin, origin-1, ..., origin-(L-1)   (suffix _lag0, _lag1, ...).
    Nothing from the target day or later is ever an input.
  * y_lag0, y_lag1 ... are the target's own past values (the "feedback" of a NARX model).
  * With L = 2 this is the paper's setting "input delays 1:2, feedback delays 1:2"
    (to predict day t it uses days t-1 and t-2).
  * Columns starting with label_ are for SCORING ONLY (storm labels of the target day). Never features.
  * same_day_inputs=True adds the target day's own inputs (suffix _sameday). It is a DIAGNOSTIC for the
    leakage check (checklist B3), never used for real results.

Rows are dropped, and counted, when: not enough history, target day beyond the data, target missing
(F10.7 only), or any input missing after cleaning (rule R4).
"""
import numpy as np
import pandas as pd

from src.config import PROCESSED_DIR, REPLICATION_WINDOW, SOLAR_WIND_NAMES, ROOT
from src.data_io import load_clean

TARGETS = ("dst", "f107")
HORIZONS = (1, 2, 3)
N_LAGS = 2
RESULTS_DIR = ROOT / "results"


def _spec(target: str):
    """(input columns, column that is the label, column used as feedback)."""
    if target == "dst":
        return SOLAR_WIND_NAMES + ["f107_in"], "dst", "dst"
    if target == "f107":
        return list(SOLAR_WIND_NAMES), "f107", "f107_in"
    raise ValueError(target)


def build_supervised(clean: pd.DataFrame, target: str, horizon: int = 1, n_lags: int = N_LAGS,
                     same_day_inputs: bool = False, return_drops: bool = False):
    steps = clean.index.to_series().diff().dropna().unique()
    assert len(steps) == 1 and steps[0] == pd.Timedelta("1D"), "daily index must be regular"
    inputs, ycol, fb = _spec(target)

    feats = {}
    for k in range(n_lags):
        for c in inputs:
            feats[f"{c}_lag{k}"] = clean[c].shift(k)
        feats[f"y_lag{k}"] = clean[fb].shift(k)
    if same_day_inputs:                                   # DIAGNOSTIC ONLY
        for c in inputs:
            feats[f"{c}_sameday"] = clean[c].shift(-horizon)
    X = pd.DataFrame(feats)

    t = pd.DataFrame(index=clean.index)
    t["target_date"] = clean.index + pd.Timedelta(days=horizon)
    t["y"] = clean[ycol].shift(-horizon)
    t["label_dst_min"] = clean["dst_min"].shift(-horizon)
    t["label_storm50"] = clean["storm_hour_le_m50"].shift(-horizon)
    t["label_storm100"] = clean["storm_hour_le_m100"].shift(-horizon)
    tab = pd.concat([t, X], axis=1)
    tab.index.name = "origin_date"

    n0 = len(tab)
    no_hist = tab.index < clean.index[0] + pd.Timedelta(days=n_lags - 1)
    beyond = tab["target_date"] > clean.index[-1]
    tgt_nan = tab["y"].isna() & ~beyond
    inc = X.isna().any(axis=1) & ~no_hist & ~beyond & ~tgt_nan
    drops = {"rows_before": n0, "no_history": int(no_hist.sum()), "target_beyond_data": int((beyond & ~no_hist).sum()),
             "target_missing": int((tgt_nan & ~no_hist).sum()), "inputs_incomplete": int(inc.sum())}
    keep = ~(no_hist | beyond | tgt_nan | inc)
    out = tab[keep].copy()
    for c in ("label_storm50", "label_storm100"):
        out[c] = out[c].astype(int)
    drops["rows_kept"] = len(out)
    return (out, drops) if return_drops else out


def leakage_selftest(clean: pd.DataFrame, target: str, horizon: int, n_lags: int = N_LAGS) -> None:
    """Corrupt every value AFTER a cut date; features of rows with origin <= cut date must not change.
    The same-day diagnostic variant MUST fail this test, which proves the test can catch leakage."""
    cut = pd.Timestamp("2015-06-01")
    cols = SOLAR_WIND_NAMES + ["f107_in", "f107", "dst", "dst_min"]
    bad = clean.copy()
    later = bad.index > cut
    bad.loc[later, cols] = bad.loc[later, cols] * 7.0 + 123.0

    def feat_cols(tab):
        return [c for c in tab.columns if "_lag" in c or "_sameday" in c]

    a = build_supervised(clean, target, horizon, n_lags)
    b = build_supervised(bad, target, horizon, n_lags)
    idx = a.index.intersection(b.index)
    idx = idx[idx <= cut]
    fc = feat_cols(a)
    assert a.loc[idx, fc].equals(b.loc[idx, fc]), f"LEAK: features of {target} h={horizon} use future data"

    a2 = build_supervised(clean, target, horizon, n_lags, same_day_inputs=True)
    b2 = build_supervised(bad, target, horizon, n_lags, same_day_inputs=True)
    idx2 = a2.index.intersection(b2.index)
    idx2 = idx2[idx2 <= cut]
    fc2 = feat_cols(a2)
    assert not a2.loc[idx2, fc2].equals(b2.loc[idx2, fc2]), "self-test is blind: same-day variant did not fail"

    # alignment: target and lags recomputed by hand for a few rows
    ycol = _spec(target)[1]
    fb = _spec(target)[2]
    for d in a.index[[0, len(a) // 2, -1]]:
        assert a.loc[d, "target_date"] == d + pd.Timedelta(days=horizon)
        assert a.loc[d, "y"] == clean.loc[d + pd.Timedelta(days=horizon), ycol]
        assert a.loc[d, "y_lag0"] == clean.loc[d, fb]
        assert a.loc[d, "y_lag1"] == clean.loc[d - pd.Timedelta(days=1), fb]


def _persistence(tab: pd.DataFrame) -> dict:
    e = tab["y"] - tab["y_lag0"]
    return {"R": float(np.corrcoef(tab["y"], tab["y_lag0"])[0, 1]), "RMSE": float(np.sqrt((e ** 2).mean()))}


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(exist_ok=True)
    clean = load_clean()
    w0, w1 = REPLICATION_WINDOW
    rows = []
    print(f"{'target':<6} {'h':>2} {'rows':>6} {'in window':>9} {'storm days -50/-100 (all)':>26}   "
          f"persistence R / RMSE (this table)   dropped: hist/tail/target/inputs")
    for target in TARGETS:
        unit = "nT" if target == "dst" else "sfu"
        for h in HORIZONS:
            tab, dr = build_supervised(clean, target, h, N_LAGS, return_drops=True)
            leakage_selftest(clean, target, h)
            tab.to_csv(PROCESSED_DIR / f"sup_{target}_h{h}_l{N_LAGS}.csv", date_format="%Y-%m-%d")
            win = tab[(tab["target_date"] >= w0) & (tab["target_date"] <= w1)]
            p = _persistence(tab)
            s50, s100 = int(tab["label_storm50"].sum()), int(tab["label_storm100"].sum())
            rows.append({"target": target, "unit": unit, "horizon_days": h, "lags": N_LAGS, "rows": len(tab),
                         "rows_in_window": len(win), "storm_days_le_-50": s50, "storm_days_le_-100": s100,
                         "persistence_R": p["R"], "persistence_RMSE": p["RMSE"],
                         **{f"drop_{k}": v for k, v in dr.items() if k not in ("rows_before", "rows_kept")}})
            print(f"{target:<6} {h:>2} {len(tab):>6,} {len(win):>9,} {s50:>14,} /{s100:>5,}   "
                  f"{p['R']:.3f} / {p['RMSE']:.2f} {unit:<4}   "
                  f"{dr['no_history']}/{dr['target_beyond_data']}/{dr['target_missing']}/{dr['inputs_incomplete']}")
    pd.DataFrame(rows).to_csv(RESULTS_DIR / "supervised_summary.csv", index=False)
    print("\nLeakage self-test passed for all 6 tables. Saved sup_*.csv in data/processed and results/supervised_summary.csv")


if __name__ == "__main__":
    main()
