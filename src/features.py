"""Phase 2, Step 3: feature tables for the models (daily, leakage-safe).

Run:  python -m src.features
Input : data/processed/daily_clean_v1.csv and data/interim/omni_hourly_v0.csv
Output: data/processed/feat_<target>_h<H>.csv   (targets dst, f107; horizons 1, 2, 3 days)
        docs/feature_list.md                     (every feature: formula, unit, reason)

Alignment is the same as src/dataset.py: one row = one forecast origin d, the label is the value on
day d+H, every feature uses days <= d only. Rolling windows END on the origin day.

Extra features (on top of the NARX inputs of src/dataset.py)
  * bz_south, ey_pos : computed from HOURLY data (daily mean of min(Bz,0) and max(Ey,0)), because the
    daily mean of Bz hides a few strongly southward hours. Same 18-hour validity rule and same
    forward-fill rule (MAX_FILL_DAYS) as the other inputs.
  * temperature_log10 replaces raw temperature (it spans 1e4 to 8e5 K).
  * rolling means (3, 7, 27 days) with a minimum number of valid days, so a single gap does not delete a row.
  * seasonal terms of the TARGET day for Dst (the calendar is known in advance).
"""
import numpy as np
import pandas as pd

from src.config import (MAX_FILL_DAYS, MIN_VALID_HOURS_PER_DAY, PROCESSED_DIR, DOCS_DIR, ROOT)
from src.data_io import load_clean, load_parsed, md_table

TARGETS = ("dst", "f107")
HORIZONS = (1, 2, 3)
SW_RAW = ["b_scalar", "bz_gsm", "density", "speed", "pressure", "ey"]
PHYS = ["bz_south", "ey_pos"]
ROLL_VARS = ["speed", "bz_south", "ey_pos", "pressure"]
WINDOWS = {3: 2, 7: 5, 27: 20}          # window (days) -> minimum valid days required
META = {"target_date", "y"}


def prepare_daily(clean: pd.DataFrame) -> pd.DataFrame:
    """Clean daily table plus bz_south, ey_pos and temperature_log10."""
    out = clean.copy()
    hourly = load_parsed()
    days = hourly.index.normalize()
    derived = {"bz_south": hourly["bz_gsm"].clip(upper=0.0),     # NaN stays NaN
               "ey_pos": hourly["ey"].clip(lower=0.0)}
    for name, s in derived.items():
        g = s.groupby(days)
        m = g.mean().where(g.count() >= MIN_VALID_HOURS_PER_DAY)
        out[name] = m.reindex(out.index).ffill(limit=MAX_FILL_DAYS)
    out["temperature_log10"] = np.log10(out["temperature"])
    return out


def is_feature(c: str) -> bool:
    return c not in META and not c.startswith("label_")


def feature_columns(tab: pd.DataFrame) -> list:
    return [c for c in tab.columns if is_feature(c)]


def feature_groups(cols) -> dict:
    """Column groups for ablation studies (for example F10.7 with and without solar-wind inputs)."""
    g = {"own_history": [], "solar_wind": [], "physics": [], "solar_activity": [], "calendar": []}
    for c in cols:
        if c.startswith("y_"):
            g["own_history"].append(c)
        elif c.startswith("f107_in"):
            g["solar_activity"].append(c)
        elif c.startswith("doy_"):
            g["calendar"].append(c)
        elif c.startswith(("bz_south", "ey_pos")):
            g["physics"].append(c)
        else:
            g["solar_wind"].append(c)
    return g


def _inputs(target: str):
    base = SW_RAW + ["temperature_log10"] + PHYS + (["f107_in"] if target == "dst" else [])
    ycol = "dst" if target == "dst" else "f107"
    fb = "dst" if target == "dst" else "f107_in"
    return base, ycol, fb


def build_features(daily: pd.DataFrame, target: str, horizon: int, return_drops: bool = False):
    base, ycol, fb = _inputs(target)
    f = {}
    for k in (0, 1):
        for c in base:
            f[f"{c}_lag{k}"] = daily[c].shift(k)
        f[f"y_lag{k}"] = daily[fb].shift(k)
    for w, mp in WINDOWS.items():
        if w in (3, 7):
            for c in ROLL_VARS:
                f[f"{c}_roll{w}"] = daily[c].rolling(w, min_periods=mp).mean()
        f[f"y_roll{w}"] = daily[fb].rolling(w, min_periods=mp).mean()
    if target == "dst":
        f["f107_in_roll27"] = daily["f107_in"].rolling(27, min_periods=WINDOWS[27]).mean()
    X = pd.DataFrame(f)

    t = pd.DataFrame(index=daily.index)
    t["target_date"] = daily.index + pd.Timedelta(days=horizon)
    t["y"] = daily[ycol].shift(-horizon)
    t["label_dst_min"] = daily["dst_min"].shift(-horizon)
    t["label_storm50"] = daily["storm_hour_le_m50"].shift(-horizon)
    t["label_storm100"] = daily["storm_hour_le_m100"].shift(-horizon)
    if target == "dst":
        doy = t["target_date"].dt.dayofyear.to_numpy()
        X["doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
        X["doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
    tab = pd.concat([t, X], axis=1)
    tab.index.name = "origin_date"

    beyond = tab["target_date"] > daily.index[-1]
    tgt_nan = tab["y"].isna() & ~beyond
    feat_nan = X.isna().any(axis=1) & ~beyond & ~tgt_nan
    drops = {"rows_before": len(tab), "target_beyond_data": int(beyond.sum()),
             "target_missing": int(tgt_nan.sum()), "features_missing": int(feat_nan.sum())}
    out = tab[~(beyond | tgt_nan | feat_nan)].copy()
    for c in ("label_storm50", "label_storm100"):
        out[c] = out[c].astype(int)
    drops["rows_kept"] = len(out)
    return (out, drops) if return_drops else out


def leakage_selftest(daily: pd.DataFrame, target: str, horizon: int) -> None:
    """Corrupt all values after 2015-06-01. Features of rows with origin <= that date must not change.
    A deliberately leaky feature (centred rolling mean) MUST change, which proves the test can see leaks."""
    cut = pd.Timestamp("2015-06-01")
    base, ycol, fb = _inputs(target)
    cols = list(dict.fromkeys(base + ["dst", "f107", "f107_in", "dst_min"]))   # no duplicates
    bad = daily.copy()
    later = bad.index > cut
    bad.loc[later, cols] = bad.loc[later, cols] * 7.0 + 123.0
    a = build_features(daily, target, horizon)
    b = build_features(bad, target, horizon)
    idx = a.index.intersection(b.index)
    idx = idx[idx <= cut]
    fc = feature_columns(a)
    assert a.loc[idx, fc].equals(b.loc[idx, fc]), f"LEAK in features of {target} h={horizon}"
    leaky_a = daily["speed"].rolling(7, center=True, min_periods=5).mean()
    leaky_b = bad["speed"].rolling(7, center=True, min_periods=5).mean()
    assert not leaky_a[leaky_a.index <= cut].equals(leaky_b[leaky_b.index <= cut]), "self-test is blind"
    d = a.index[len(a) // 2]
    assert a.loc[d, "target_date"] == d + pd.Timedelta(days=horizon)
    assert a.loc[d, "y"] == daily.loc[d + pd.Timedelta(days=horizon), ycol]
    w = daily[fb].loc[d - pd.Timedelta(days=6):d]
    assert abs(a.loc[d, "y_roll7"] - w.mean()) < 1e-9, "7-day window does not end on the origin day"


FEATURE_DOC = [
    ("<x>_lag0, <x>_lag1 for b_scalar, bz_gsm, density, speed, pressure, ey", "solar_wind",
     "Daily mean of the valid hourly values on the origin day (lag0) and the day before (lag1)", "nT, nT, cm^-3, km/s, nPa, mV/m",
     "Same delays as the paper's NARX (1:2)", "both"),
    ("temperature_log10_lag0/1", "solar_wind", "log10 of the daily mean plasma temperature", "log10(K)",
     "Temperature spans 1e4 to 8e5 K; the log makes it usable by linear and neural models", "both"),
    ("bz_south_lag0/1", "physics", "Daily mean of the hourly values min(Bz, 0); 0 when Bz is northward", "nT",
     "Only southward Bz feeds energy into the magnetosphere; the daily mean of Bz can hide a few strongly southward hours", "both"),
    ("ey_pos_lag0/1", "physics", "Daily mean of the hourly values max(Ey, 0)", "mV/m",
     "Positive Ey corresponds to southward Bz with fast wind (coupling strength)", "both"),
    ("f107_in_lag0/1", "solar_activity", "F10.7 (forward-filled input copy) on the origin day and the day before", "sfu",
     "Level of solar activity", "dst only"),
    ("y_lag0, y_lag1", "own_history", "The target's own value on the origin day and the day before (NARX feedback)", "nT or sfu",
     "Persistence is strong for both targets", "both"),
    ("speed/bz_south/ey_pos/pressure _roll3, _roll7", "solar_wind / physics", "Mean over the last 3 or 7 days ending on the origin day (needs at least 2 or 5 valid days)", "as the variable",
     "Storms follow sustained conditions and recurrent streams, not single days", "both"),
    ("y_roll3, y_roll7, y_roll27", "own_history", "Mean of the target's last 3, 7 or 27 days (needs at least 2, 5, 20 valid days)", "nT or sfu",
     "27 days is about one solar rotation [Verify]; strong signal for F10.7", "both"),
    ("f107_in_roll27", "solar_activity", "Mean F10.7 of the last 27 days", "sfu", "Smoothed solar activity level", "dst only"),
    ("doy_sin, doy_cos", "calendar", "sin and cos of 2*pi*day_of_year/365.25 of the TARGET day", "-",
     "Geomagnetic activity has a seasonal pattern with equinox peaks [Verify]; the calendar is known in advance", "dst only"),
]


def write_feature_doc(daily):
    tabs = {t: build_features(daily, t, 1) for t in TARGETS}
    lines = []
    for t, tab in tabs.items():
        cols = feature_columns(tab)
        grp = feature_groups(cols)
        lines.append(f"- **{t}**: {len(cols)} features; " + "; ".join(f"{k} {len(v)}" for k, v in grp.items() if v))
    doc = pd.DataFrame(FEATURE_DOC, columns=["Feature", "Group", "Formula", "Unit", "Why", "Target"])
    text = f"""# Feature list (generated by src/features.py)

Row = forecast origin d (last known day). Label y = target value on day d + H (H = 1, 2, 3 days).
Every feature uses days <= d only (checked by a leakage self-test). Columns `label_*`, `target_date` and `y` are never features.
Rows are dropped when the label is missing or any feature is missing (counts are printed by the script).

## Feature counts (horizon 1)
{chr(10).join(lines)}

## Features
{md_table(doc)}

## Groups for ablations
`feature_groups(columns)` in src/features.py returns own_history, solar_wind, physics, solar_activity and calendar.
Planned test: F10.7 with own-history features only vs with solar-wind features added.
"""
    (DOCS_DIR / "feature_list.md").write_text(text)


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    daily = prepare_daily(load_clean())
    print(f"{'target':<6} {'h':>2} {'rows':>6} {'features':>8}   dropped: tail/target/features")
    for target in TARGETS:
        for h in HORIZONS:
            tab, dr = build_features(daily, target, h, return_drops=True)
            leakage_selftest(daily, target, h)
            tab.to_csv(PROCESSED_DIR / f"feat_{target}_h{h}.csv", date_format="%Y-%m-%d")
            print(f"{target:<6} {h:>2} {len(tab):>6,} {len(feature_columns(tab)):>8}   "
                  f"{dr['target_beyond_data']}/{dr['target_missing']}/{dr['features_missing']}")
    write_feature_doc(daily)
    print("\nLeakage self-test passed for all 6 tables. Wrote docs/feature_list.md")


if __name__ == "__main__":
    main()
