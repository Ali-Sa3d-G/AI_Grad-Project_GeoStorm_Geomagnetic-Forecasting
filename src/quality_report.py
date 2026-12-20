"""Day 4: data-quality report -> docs/quality_report.md and results/quality_*.csv

Run:  python -m src.quality_report

Contents: completeness, gap lengths, ranges, internal unit checks (hourly), the DAILY dataset,
and persistence baselines for both targets (Dst, F10.7), whole file and replication window.
"""
import numpy as np
import pandas as pd

from src.config import (DOCS_DIR, INPUT_NAMES, MIN_VALID_HOURS_PER_DAY, REPLICATION_WINDOW,
                        ROOT, SOLAR_WIND_NAMES, VARIABLES)
from src.data_io import load_daily, load_parsed, md_table

RESULTS_DIR = ROOT / "results"
INTERP_LIMIT_H = 3  # Master Document: interpolate gaps of up to about 3 hours


def nan_run_lengths(mask: pd.Series) -> np.ndarray:
    m = mask.to_numpy().astype(int)
    d = np.diff(np.r_[0, m, 0])
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def gap_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    series = {c: df[c].isna() for c in INPUT_NAMES}
    series["ANY input"] = df[INPUT_NAMES].isna().any(axis=1)
    for name, mask in series.items():
        L = nan_run_lengths(mask)
        rows.append({"Variable": name, "Missing hours": int(mask.sum()),
                     "Missing %": 100 * mask.mean(), "Gaps": len(L),
                     "Longest gap (h)": int(L.max()) if len(L) else 0,
                     f"Gaps <= {INTERP_LIMIT_H} h": int((L <= INTERP_LIMIT_H).sum()),
                     f"Gaps > {INTERP_LIMIT_H} h": int((L > INTERP_LIMIT_H).sum()),
                     f"Hours in gaps > {INTERP_LIMIT_H} h": int(L[L > INTERP_LIMIT_H].sum())})
    return pd.DataFrame(rows)


def persistence(y: np.ndarray, lag: int = 1) -> dict:
    """Forecast y[t] with y[t-lag]. Pairs with a missing value are skipped."""
    a, b = y[lag:], y[:-lag]
    ok = ~(np.isnan(a) | np.isnan(b))
    a, b = a[ok], b[ok]
    return {"N": int(ok.sum()), "R": float(np.corrcoef(a, b)[0, 1]),
            "RMSE": float(np.sqrt(np.mean((a - b) ** 2))), "MAE": float(np.mean(np.abs(a - b))),
            "Target std": float(np.std(a, ddof=1))}


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    DOCS_DIR.mkdir(exist_ok=True)
    df = load_parsed()
    n = len(df)

    # ===== HOURLY TABLE ======================================================
    steps = df.index.to_series().diff().dropna().unique()
    structure = pd.DataFrame([
        {"Check": "Rows", "Result": f"{n:,}"},
        {"Check": "Span (UTC)", "Result": f"{df.index[0]:%Y-%m-%d %H:%M} to {df.index[-1]:%Y-%m-%d %H:%M}"},
        {"Check": "Duplicate timestamps", "Result": int(df.index.duplicated().sum())},
        {"Check": "Distinct time steps", "Result": ", ".join(f"{s / pd.Timedelta(hours=1):g} h" for s in steps)},
        {"Check": "Dst missing values", "Result": int(df["dst"].isna().sum())},
        {"Check": "Dst is integer-valued", "Result": bool((df["dst"] % 1 == 0).all())},
    ])
    gaps = gap_table(df)
    gaps.to_csv(RESULTS_DIR / "quality_gaps.csv", index=False)
    by_year = (df[INPUT_NAMES].isna().any(axis=1).groupby(df.index.year).agg(["sum", "size"])
               .rename(columns={"sum": "Hours missing >=1 input", "size": "Hours"}).reset_index()
               .rename(columns={"time_utc": "Year"}))
    by_year["% "] = 100 * by_year["Hours missing >=1 input"] / by_year["Hours"]
    rng = pd.DataFrame([{"Variable": v.name, "Unit": v.unit, "Min": df[v.name].min(),
                         "Median": df[v.name].median(), "Max": df[v.name].max()} for v in VARIABLES])
    rng.to_csv(RESULTS_DIR / "quality_ranges.csv", index=False)
    f107_per_day = df["f107"].groupby(df.index.date).nunique(dropna=True)
    f107_const = float((f107_per_day <= 1).mean())

    ok = df[["bz_gsm", "speed", "ey", "density", "pressure"]].dropna()
    ey_calc = -ok["speed"] * ok["bz_gsm"] * 1e-3
    ey_r = float(np.corrcoef(ey_calc, ok["ey"])[0, 1])
    ey_slope = float(np.polyfit(ey_calc, ok["ey"], 1)[0])
    p_calc = ok["density"] * ok["speed"] ** 2 * 1.6726e-6
    p_ratio = float((ok["pressure"] / p_calc).median())
    p_r = float(np.corrcoef(p_calc, ok["pressure"])[0, 1])

    # ===== DAILY TABLE =======================================================
    day = load_daily()
    w0, w1 = REPLICATION_WINDOW
    dsteps = day.index.to_series().diff().dropna().unique()
    hourly_days = df.index.normalize()
    cnt = df[SOLAR_WIND_NAMES].groupby(hourly_days).count()
    daily_struct = pd.DataFrame([
        {"Check": "Rows (days)", "Result": f"{len(day):,}"},
        {"Check": "Span (UTC days)", "Result": f"{day.index[0]:%Y-%m-%d} to {day.index[-1]:%Y-%m-%d}"},
        {"Check": "Distinct time steps", "Result": ", ".join(f"{s / pd.Timedelta(days=1):g} day" for s in dsteps)},
        {"Check": "Replication window", "Result": f"{w0} to {w1}: {len(day.loc[w0:w1]):,} days"},
        {"Check": "Dst (daily mean) missing days", "Result": int(day['dst'].isna().sum())},
        {"Check": "F10.7 missing days", "Result": int(day['f107'].isna().sum())},
    ])
    drows = []
    for c in SOLAR_WIND_NAMES + ["f107"]:
        miss_rule = int(day[c].isna().sum())
        if c == "f107":
            drows.append({"Variable": c, "Missing days": miss_rule, "Missing %": 100 * miss_rule / len(day),
                          f"Days lost only to the {MIN_VALID_HOURS_PER_DAY} h rule": 0})
        else:
            only_rule = int(((cnt[c] > 0) & (cnt[c] < MIN_VALID_HOURS_PER_DAY)).sum())
            drows.append({"Variable": c, "Missing days": miss_rule, "Missing %": 100 * miss_rule / len(day),
                          f"Days lost only to the {MIN_VALID_HOURS_PER_DAY} h rule": only_rule})
    daily_missing = pd.DataFrame(drows)
    daily_missing.to_csv(RESULTS_DIR / "quality_daily_missing.csv", index=False)

    f_nan = day["f107"].isna()
    runs, start = [], None
    for t, m in f_nan.items():
        if m and start is None:
            start = t
        if (not m) and start is not None:
            runs.append((start, t - pd.Timedelta(days=1))); start = None
    if start is not None:
        runs.append((start, day.index[-1]))
    f_runs = pd.DataFrame([{"From": a.date(), "To": b.date(), "Days": (b - a).days + 1} for a, b in runs]) \
        if runs else pd.DataFrame([{"From": "-", "To": "-", "Days": 0}])

    # ===== PERSISTENCE (reference scores) ====================================
    dst_h = df["dst"].astype(float).to_numpy()
    rows = [{"Target": "Dst hourly", "Period": "2008-2019", "Horizon": "1 h", "Unit": "nT", **persistence(dst_h)}]
    for label, d in (("2008-2019", day), (f"{w0} to {w1}", day.loc[w0:w1])):
        rows.append({"Target": "Dst daily mean", "Period": label, "Horizon": "1 day", "Unit": "nT",
                     **persistence(d["dst"].to_numpy(float))})
        rows.append({"Target": "F10.7 daily", "Period": label, "Horizon": "1 day", "Unit": "sfu",
                     **persistence(d["f107"].to_numpy(float))})
    base = pd.DataFrame(rows)[["Target", "Period", "Horizon", "Unit", "N", "R", "RMSE", "MAE", "Target std"]]
    base.to_csv(RESULTS_DIR / "baseline_persistence.csv", index=False)

    d_full = base[(base.Target == "Dst daily mean") & (base.Period == "2008-2019")].iloc[0]
    f_full = base[(base.Target == "F10.7 daily") & (base.Period == "2008-2019")].iloc[0]

    storm_days = pd.DataFrame([
        {"Period": "2008-2019", "Days": len(day), "Days with any hour <= -50 nT": int(day.storm_hour_le_m50.sum()),
         "Days with any hour <= -100 nT": int(day.storm_hour_le_m100.sum()),
         "Days with daily mean <= -50 nT": int((day.dst <= -50).sum()),
         "Days with daily mean <= -100 nT": int((day.dst <= -100).sum()),
         "Lowest daily mean (nT)": float(day.dst.min())},
        {"Period": f"{w0} to {w1}", "Days": len(day.loc[w0:w1]),
         "Days with any hour <= -50 nT": int(day.loc[w0:w1].storm_hour_le_m50.sum()),
         "Days with any hour <= -100 nT": int(day.loc[w0:w1].storm_hour_le_m100.sum()),
         "Days with daily mean <= -50 nT": int((day.loc[w0:w1].dst <= -50).sum()),
         "Days with daily mean <= -100 nT": int((day.loc[w0:w1].dst <= -100).sum()),
         "Lowest daily mean (nT)": float(day.loc[w0:w1].dst.min())},
    ])

    text = f"""# Data-quality report - OMNI, Solar Cycle 24 (parsed v0)

Inputs: `data/interim/omni_hourly_v0.csv` and `omni_daily_v0.csv` (fill codes already NaN; nothing interpolated).
Scope: targets Dst (main) and F10.7 (second); daily is the main resolution; hourly is kept as an extension.

# PART A - DAILY dataset (main)

## A1. Structure
{md_table(daily_struct)}

## A2. Missing days per variable
{md_table(daily_missing, floatfmt="{:.2f}")}

The last column counts days that have some valid hours but fewer than {MIN_VALID_HOURS_PER_DAY}, so the validity rule set them to NaN [Decide] D10.

### F10.7 missing runs (days)
{md_table(f_runs)}

## A3. Storm days (counts come from the hourly Dst)
{md_table(storm_days, floatfmt="{:.1f}")}

Daily averaging hides storms: compare "any hour" counts with "daily mean" counts.

## A4. Persistence baselines (reference scores; "repeat the previous value")
{md_table(base)}

These are whole-period reference scores, NOT test-set scores. Skill score of persistence is 0 by definition; every model is judged against these rows (skill = 1 - model MSE / persistence MSE).
- Dst, daily: R = {d_full['R']:.3f}, RMSE = {d_full['RMSE']:.2f} nT (N = {int(d_full['N']):,}). Target std = {d_full['Target std']:.1f} nT.
- F10.7, daily: R = {f_full['R']:.3f}, RMSE = {f_full['RMSE']:.2f} sfu (N = {int(f_full['N']):,}). Target std = {f_full['Target std']:.1f} sfu.
  Because F10.7 changes slowly, a high R (such as the paper's 0.99 for other indices) is almost automatic. Judge F10.7 by skill score and RMSE vs persistence, never by R alone.

# PART B - HOURLY table (extension, and source of the storm catalogue)

## B1. Structure
{md_table(structure)}

## B2. Completeness and gaps (hours)
{md_table(gaps)}

Almost all gaps are short. The rule "interpolate gaps up to about {INTERP_LIMIT_H} h, mark longer ones" can be judged from the right-hand columns.
Longer gaps stay NaN. [Decide] final interpolation limit.

### Hours with at least one missing input, by year
{md_table(by_year, floatfmt="{:.2f}")}

## B3. Ranges (units as in the data dictionary)
{md_table(rng)}

F10.7 is a daily value: {100 * f107_const:.1f}% of days have a single F10.7 value repeated over the day.

## B4. Internal unit checks (evidence only) [Verify]
- Ey vs -V x Bz x 1e-3 (V in km/s, Bz in nT gives mV/m): correlation {ey_r:.4f}, slope {ey_slope:.3f} (N = {len(ok):,}).
- Flow pressure vs 1.6726e-6 x N x V^2 (proton mass; N in cm^-3, V in km/s gives nPa): correlation {p_r:.4f}, median ratio {p_ratio:.3f}.
  A ratio slightly above 1 is expected if the listed pressure also includes a helium (alpha-particle) contribution [Verify].
Correlations near 1 and ratios near 1 mean nT, km/s, cm^-3, mV/m and nPa are consistent with each other.
This does not replace reading the OMNIWeb documentation.
"""
    (DOCS_DIR / "quality_report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
