"""Day 4: data-quality report -> docs/quality_report.md and results/quality_*.csv

Run:  python -m src.quality_report

Contents: completeness, gap lengths (to justify the interpolation rule), ranges,
duplicates, internal unit checks, and persistence baselines (reference scores).
"""
import numpy as np
import pandas as pd

from src.config import DOCS_DIR, INPUT_NAMES, VAR_NAMES, VARIABLES, ROOT
from src.data_io import load_parsed, md_table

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


def persistence(y_true, y_pred):
    ok = ~(np.isnan(y_true) | np.isnan(y_pred))
    a, b = y_true[ok], y_pred[ok]
    return {"N": int(ok.sum()), "R": float(np.corrcoef(a, b)[0, 1]),
            "RMSE (nT)": float(np.sqrt(np.mean((a - b) ** 2))),
            "MAE (nT)": float(np.mean(np.abs(a - b)))}


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    DOCS_DIR.mkdir(exist_ok=True)
    df = load_parsed()
    n = len(df)

    # 1. structure
    steps = df.index.to_series().diff().dropna().unique()
    structure = pd.DataFrame([
        {"Check": "Rows", "Result": f"{n:,}"},
        {"Check": "Span (UTC)", "Result": f"{df.index[0]:%Y-%m-%d %H:%M} to {df.index[-1]:%Y-%m-%d %H:%M}"},
        {"Check": "Duplicate timestamps", "Result": int(df.index.duplicated().sum())},
        {"Check": "Distinct time steps", "Result": ", ".join(f"{s / pd.Timedelta(hours=1):g} h" for s in steps)},
        {"Check": "Dst missing values", "Result": int(df["dst"].isna().sum())},
        {"Check": "Dst is integer-valued", "Result": bool((df["dst"] % 1 == 0).all())},
    ])

    # 2. gaps
    gaps = gap_table(df)
    gaps.to_csv(RESULTS_DIR / "quality_gaps.csv", index=False)
    by_year = (df[INPUT_NAMES].isna().any(axis=1).groupby(df.index.year).agg(["sum", "size"])
               .rename(columns={"sum": "Hours missing >=1 input", "size": "Hours"}).reset_index()
               .rename(columns={"time_utc": "Year"}))
    by_year["% "] = 100 * by_year["Hours missing >=1 input"] / by_year["Hours"]

    # 3. ranges
    rng = pd.DataFrame([{"Variable": v.name, "Unit": v.unit, "Min": df[v.name].min(),
                         "Median": df[v.name].median(), "Max": df[v.name].max()} for v in VARIABLES])
    rng.to_csv(RESULTS_DIR / "quality_ranges.csv", index=False)

    # 4. F10.7 is a daily value repeated hourly?
    f107_per_day = df["f107"].groupby(df.index.date).nunique(dropna=True)
    f107_const = float((f107_per_day <= 1).mean())

    # 5. internal unit checks (evidence only; still [Verify] against OMNI documentation)
    ok = df[["bz_gsm", "speed", "ey", "density", "pressure"]].dropna()
    ey_calc = -ok["speed"] * ok["bz_gsm"] * 1e-3            # mV/m if V in km/s, Bz in nT
    ey_r = float(np.corrcoef(ey_calc, ok["ey"])[0, 1])
    ey_slope = float(np.polyfit(ey_calc, ok["ey"], 1)[0])
    p_calc = ok["density"] * ok["speed"] ** 2 * 1.6726e-6    # nPa from proton mass, N in cm^-3, V in km/s
    p_ratio = float((ok["pressure"] / p_calc).median())
    p_r = float(np.corrcoef(p_calc, ok["pressure"])[0, 1])

    # 6. persistence baselines (reference scores, whole file, NOT the test period only)
    dst = df["dst"].astype(float)
    h1 = persistence(dst.to_numpy()[1:], dst.to_numpy()[:-1])
    daily = dst.groupby(dst.index.date).agg(["mean", "size"])
    assert (daily["size"] == 24).all(), "incomplete days"
    dm = daily["mean"].to_numpy()
    d1 = persistence(dm[1:], dm[:-1])
    base = pd.DataFrame([
        {"Baseline": "Hourly Dst, repeat last hour (1 h ahead)", **h1},
        {"Baseline": "Daily-mean Dst, repeat today (1 day ahead)", **d1},
    ])
    base.to_csv(RESULTS_DIR / "baseline_persistence_whole_file.csv", index=False)

    ntot = int((dst <= -50).sum())
    text = f"""# Data-quality report - OMNI hourly, Solar Cycle 24 (parsed v0)

Input: `data/interim/omni_hourly_v0.csv` (fill codes already converted to NaN; nothing interpolated).

## 1. Structure
{md_table(structure)}

## 2. Completeness and gaps (hours)
{md_table(gaps)}

Reading: almost all gaps are short. The rule "interpolate gaps up to about {INTERP_LIMIT_H} h, mark longer ones"
can be judged from the two right-hand columns. Longer gaps stay NaN and those hours are excluded from training/testing windows that need them. [Decide] final interpolation limit.

### Hours with at least one missing input, by year
{md_table(by_year, floatfmt="{:.2f}")}

## 3. Ranges (units as in the data dictionary)
{md_table(rng)}

F10.7 is a daily value: {100 * f107_const:.1f}% of days have a single F10.7 value repeated over the day.

## 4. Internal unit checks (evidence only) [Verify]
- Ey vs -V x Bz x 1e-3 (V in km/s, Bz in nT gives mV/m): correlation {ey_r:.4f}, slope {ey_slope:.3f} (N = {len(ok):,}).
- Flow pressure vs 1.6726e-6 x N x V^2 (proton mass; N in cm^-3, V in km/s gives nPa): correlation {p_r:.4f}, median ratio {p_ratio:.3f}.
  A ratio slightly above 1 is expected if the listed pressure also includes a helium (alpha-particle) contribution [Verify].
Correlations near 1 and ratios near 1 mean nT, km/s, cm^-3, mV/m and nPa are consistent with each other.
This does not replace reading the OMNIWeb documentation.

## 5. Persistence baselines (reference scores; whole 2008-2019 file)
{md_table(base)}

Storm context for these numbers: {ntot:,} hours at Dst <= -50 nT in the file; 161 episodes <= -50 nT, 26 <= -100 nT, 1 <= -200 nT (see storm catalogue summary).
These are not test-set scores. Test-set persistence for each split is computed in Phase 3.
Compare with the paper: it reports R about 0.99 for next-day Dst; our daily persistence R is {d1['R']:.2f}.
"""
    (DOCS_DIR / "quality_report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
