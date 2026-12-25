"""Phase 2, Step 5: exploratory data analysis (six figures + a numbers file).

Run:  python -m src.eda                 (saves PNGs in results/figures and docs/eda_numbers.md)
In the notebook: import src.eda as eda; eda.fig_overview(show=True)  etc.

Every figure states its units and sample size (N). All figures use the DAILY clean table except figure 6,
which uses the HOURLY table around storm onsets.
Figures 1-3 (Ali): overview, storms per year, autocorrelation.
Figures 4-6 (Mennatollah): lagged correlations, correlation with the persistence residual, storm composites.
"""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

from src.config import DOCS_DIR, PROCESSED_DIR, REPLICATION_WINDOW, ROOT
from src.data_io import load_clean, load_parsed, md_table
from src.features import prepare_daily

FIG_DIR = ROOT / "results" / "figures"
RESULTS_DIR = ROOT / "results"
INPUTS = ["speed", "bz_gsm", "bz_south", "ey", "ey_pos", "pressure", "density", "b_scalar", "f107_in"]
LABELS = {"speed": "speed (km/s)", "bz_gsm": "Bz (nT)", "bz_south": "southward Bz (nT)", "ey": "Ey (mV/m)",
          "ey_pos": "positive Ey (mV/m)", "pressure": "pressure (nPa)", "density": "density (cm^-3)",
          "b_scalar": "scalar B (nT)", "f107_in": "F10.7 (sfu)"}
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.25, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 9})


def _daily() -> pd.DataFrame:
    return prepare_daily(load_clean())


def _finish(fig, name: str, show: bool):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{name}.png", bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close(fig)


# ------------------------------------------------------------------ figure 1
def fig_overview(show=False):
    d = _daily()
    w0, w1 = map(pd.Timestamp, REPLICATION_WINDOW)
    fig, ax = plt.subplots(4, 1, figsize=(10, 8), sharex=True)
    ax[0].plot(d.index, d["dst_min"], color="#c9a0a0", lw=0.5, label="lowest hourly Dst of the day")
    ax[0].plot(d.index, d["dst"], color="#8b1a1a", lw=0.7, label="daily mean Dst")
    for y, ls in ((-50, ":"), (-100, "--")):
        ax[0].axhline(y, color="k", ls=ls, lw=0.8)
    ax[0].set_ylabel("Dst (nT)"); ax[0].legend(loc="lower left", fontsize=7)
    ax[1].plot(d.index, d["f107"], color="#1f4e79", lw=0.7); ax[1].set_ylabel("F10.7 (sfu)")
    ax[2].plot(d.index, d["speed"], color="#2e7d32", lw=0.6); ax[2].set_ylabel("speed (km/s)")
    ax[3].plot(d.index, d["bz_south"], color="#6a1b9a", lw=0.6); ax[3].set_ylabel("southward Bz (nT)")
    for a in ax:
        a.axvspan(w0, w1, color="gold", alpha=0.12)
    ax[0].set_title(f"Figure 1. Daily series 2008-2019 (N = {len(d):,} days). Yellow band = replication window")
    _finish(fig, "fig1_overview", show)
    return {"days": len(d), "dst_mean_min": float(d["dst"].min()), "dst_hourly_min": float(d["dst_min"].min()),
            "f107_min": float(d["f107"].min()), "f107_max": float(d["f107"].max())}


# ------------------------------------------------------------------ figure 2
def storms_per_year() -> pd.DataFrame:
    d = _daily()
    cat = pd.read_csv(PROCESSED_DIR / "storm_catalogue_v1.csv", parse_dates=["peak_time"])
    cat["year"] = cat["peak_time"].dt.year
    ep = cat.pivot_table(index="year", columns="threshold_nT", values="episode_id", aggfunc="count", fill_value=0)
    out = pd.DataFrame(index=range(2008, 2020))
    out["episodes <= -50"] = ep.get(-50, 0)
    out["episodes <= -100"] = ep.get(-100, 0)
    out = out.fillna(0).astype(int)
    out["storm days <= -50"] = d["storm_hour_le_m50"].groupby(d.index.year).sum().astype(int)
    out["mean F10.7 (sfu)"] = d["f107"].groupby(d.index.year).mean().round(1)
    out["days"] = d["dst"].groupby(d.index.year).size()
    out.index.name = "year"
    return out.reset_index()


def fig_storms_per_year(show=False):
    t = storms_per_year()
    fig, ax = plt.subplots(figsize=(9, 4))
    x = np.arange(len(t)); w = 0.4
    ax.bar(x - w / 2, t["episodes <= -50"], w, color="#c97b7b", label="episodes <= -50 nT")
    ax.bar(x + w / 2, t["episodes <= -100"], w, color="#7a1f1f", label="episodes <= -100 nT")
    ax.set_xticks(x); ax.set_xticklabels(t["year"]); ax.set_ylabel("storm episodes per year")
    ax2 = ax.twinx(); ax2.plot(x, t["mean F10.7 (sfu)"], color="#1f4e79", marker="o", label="mean F10.7 (right)")
    ax2.set_ylabel("annual mean F10.7 (sfu)"); ax2.grid(False)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7)
    ax.set_title(f"Figure 2. Storm episodes per year (peak year) vs solar activity; total {int(t['episodes <= -50'].sum())} and "
                 f"{int(t['episodes <= -100'].sum())} episodes")
    _finish(fig, "fig2_storms_per_year", show)
    return t


# ------------------------------------------------------------------ figure 3
def acf_table(max_lag=30) -> pd.DataFrame:
    d = _daily()
    rows = []
    for lag in range(0, max_lag + 1):
        rows.append({"lag (days)": lag, "Dst": d["dst"].autocorr(lag), "F10.7": d["f107"].autocorr(lag)})
    return pd.DataFrame(rows)


def fig_acf(show=False):
    t = acf_table()
    d = _daily()
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for a, col, color, n in ((ax[0], "Dst", "#8b1a1a", d["dst"].notna().sum()), (ax[1], "F10.7", "#1f4e79", d["f107"].notna().sum())):
        a.bar(t["lag (days)"], t[col], color=color, width=0.7)
        band = 1.96 / np.sqrt(n)
        a.axhspan(-band, band, color="grey", alpha=0.25)
        a.set_title(f"{col} daily value (N = {n:,} days)"); a.set_xlabel("lag (days)")
    ax[0].set_ylabel("autocorrelation (no unit, max 1)")
    fig.suptitle("Figure 3. Autocorrelation of the two targets (grey band = 95% range for pure noise)", y=1.02)
    _finish(fig, "fig3_acf", show)
    return t


# ------------------------------------------------------------------ figure 4
def lagged_corr_table() -> pd.DataFrame:
    """corr( input on origin day minus j , target on origin day + 1 ), j = 0..5  (separation j+1 days)."""
    d = _daily()
    rows = []
    for target, ycol in (("Dst", "dst"), ("F10.7", "f107")):
        y_next = d[ycol].shift(-1)
        for c in INPUTS:
            for j in range(6):
                rows.append({"target": target, "input": c, "input_lag_j": j, "corr": d[c].shift(j).corr(y_next)})
    return pd.DataFrame(rows)


def fig_lagged_corr(show=False):
    t = lagged_corr_table()
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for a, target in zip(ax, ("Dst", "F10.7")):
        m = t[t.target == target].pivot(index="input", columns="input_lag_j", values="corr").loc[INPUTS]
        im = a.imshow(m.to_numpy(), cmap="RdBu_r", vmin=-0.6, vmax=0.6, aspect="auto")
        a.set_xticks(range(6)); a.set_xticklabels([f"{j}" for j in range(6)])
        a.set_yticks(range(len(INPUTS))); a.set_yticklabels([LABELS[c] for c in INPUTS])
        a.set_xlabel("input is j days before the origin day (target = day after origin)")
        a.set_title(f"{target} (daily, N about 4,370)"); a.grid(False)
        for i in range(m.shape[0]):
            for k in range(m.shape[1]):
                a.text(k, i, f"{m.iat[i, k]:.2f}", ha="center", va="center", fontsize=7,
                       color="white" if abs(m.iat[i, k]) > 0.4 else "black")
    fig.subplots_adjust(wspace=0.85)
    fig.colorbar(im, ax=ax, shrink=0.8, label="correlation (no unit)")
    fig.suptitle("Figure 4. Correlation of each input with NEXT-day target, by input age", y=1.02)
    _finish(fig, "fig4_lagged_corr", show)
    return t


# ------------------------------------------------------------------ figure 5
def _partial(x: pd.Series, y: pd.Series, controls: pd.DataFrame) -> float:
    """Correlation of x and y after removing what the control columns (plus a constant) explain linearly."""
    df = pd.concat([x.rename("x"), y.rename("y"), controls], axis=1).dropna()
    Z = np.column_stack([np.ones(len(df))] + [df[c].to_numpy() for c in controls.columns])
    rx = df["x"].to_numpy() - Z @ np.linalg.lstsq(Z, df["x"].to_numpy(), rcond=None)[0]
    ry = df["y"].to_numpy() - Z @ np.linalg.lstsq(Z, df["y"].to_numpy(), rcond=None)[0]
    return float(np.corrcoef(rx, ry)[0, 1])


def residual_corr_table() -> pd.DataFrame:
    """For predictor x on the origin day d and residual r = y(d+1) - y(d) (what persistence misses):
    corr = plain correlation; partial = correlation after removing the effect of today's level y(d) and
    today's change y(d) - y(d-1). 'partial' answers: does this predictor add information beyond the target's own history?"""
    d = _daily()
    w0, w1 = REPLICATION_WINDOW
    rows = []
    for period, dd in (("2008-2019", d), ("window", d.loc[w0:w1])):
        for target, ycol, fb in (("Dst", "dst", "dst"), ("F10.7", "f107", "f107_in")):
            resid = dd[ycol].shift(-1) - dd[fb]
            ctrl = pd.DataFrame({"own_level": dd[fb], "own_change": dd[fb] - dd[fb].shift(1)})
            preds = {c: dd[c] for c in INPUTS if not (target == "F10.7" and c == "f107_in")}
            preds["own change y(d)-y(d-1)"] = ctrl["own_change"]
            preds["own level y(d)"] = ctrl["own_level"]
            for name, sr in preds.items():
                n = int(pd.concat([sr, resid], axis=1).dropna().shape[0])
                row = {"period": period, "target": target, "predictor": name, "corr": sr.corr(resid), "N": n}
                if name.startswith("own"):
                    row["partial"] = np.nan
                else:
                    row["partial"] = _partial(sr, resid, ctrl)
                rows.append(row)
    return pd.DataFrame(rows)


def fig_residual_corr(show=False):
    t = residual_corr_table()
    t = t[t.period == "2008-2019"]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
    for a, target in zip(ax, ("Dst", "F10.7")):
        m = t[t.target == target].copy()
        m = m.sort_values("corr").reset_index(drop=True)
        y = np.arange(len(m))
        a.barh(y - 0.2, m["corr"], height=0.4, color="#9fb8d1", label="plain correlation")
        a.barh(y + 0.2, m["partial"].fillna(0), height=0.4, color="#b5422b", label="partial (own level and change removed)")
        a.set_yticks(y); a.set_yticklabels([LABELS.get(p, p) for p in m["predictor"]])
        n = int(m["N"].min()); a.axvspan(-1.96 / np.sqrt(n), 1.96 / np.sqrt(n), color="grey", alpha=0.25)
        a.axvline(0, color="k", lw=0.6)
        a.set_title(f"{target}: next-day change (N about {n:,})"); a.set_xlabel("correlation with y(d+1) - y(d) (no unit)")
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=8, frameon=False)
    fig.subplots_adjust(wspace=0.75, bottom=0.2)
    fig.suptitle("Figure 5. What is left to predict after persistence? (grey band = 95% range for pure noise; bz_south is <= 0, so a positive value means more southward Bz goes with a falling target)", y=0.99, fontsize=9)
    _finish(fig, "fig5_residual_corr", show)
    return residual_corr_table()


# ------------------------------------------------------------------ figure 6
def composite_table(threshold=-50, before=48, after=72):
    h = load_parsed()
    cat = pd.read_csv(PROCESSED_DIR / "storm_catalogue_v1.csv", parse_dates=["start", "peak_time"])
    eps = cat[cat.threshold_nT == threshold]
    rel = np.arange(-before, after + 1)
    vars_ = ["dst", "bz_gsm", "speed", "ey", "pressure"]
    stacks = {v: [] for v in vars_}
    used = 0
    for s in eps["start"]:
        a, b = s - pd.Timedelta(hours=before), s + pd.Timedelta(hours=after)
        if a < h.index[0] or b > h.index[-1]:
            continue
        seg = h.loc[a:b, vars_]
        if len(seg) != len(rel):
            continue
        used += 1
        for v in vars_:
            stacks[v].append(seg[v].to_numpy(float))
    out = {"rel": rel, "n": used}
    for v in vars_:
        arr = np.vstack(stacks[v])
        out[v] = (np.nanmedian(arr, axis=0), np.nanpercentile(arr, 25, axis=0), np.nanpercentile(arr, 75, axis=0))
    return out


def fig_composites(show=False):
    c50, c100 = composite_table(-50), composite_table(-100)
    names = {"dst": "Dst (nT)", "bz_gsm": "Bz (nT)", "speed": "speed (km/s)", "ey": "Ey (mV/m)", "pressure": "pressure (nPa)"}
    fig, ax = plt.subplots(5, 1, figsize=(8, 10), sharex=True)
    for a, v in zip(ax, names):
        med, q1, q3 = c50[v]
        a.fill_between(c50["rel"], q1, q3, color="#c97b7b", alpha=0.3)
        a.plot(c50["rel"], med, color="#8b1a1a", label=f"<= -50 nT onsets (N = {c50['n']})")
        a.plot(c100["rel"], c100[v][0], color="#1f4e79", ls="--", label=f"<= -100 nT onsets (N = {c100['n']})")
        a.axvline(0, color="k", lw=0.8); a.set_ylabel(names[v])
    ax[0].legend(fontsize=7); ax[-1].set_xlabel("hours relative to storm onset (first hour at or below the threshold)")
    ax[0].set_title("Figure 6. Storm composites (HOURLY data): median and quartiles around storm onset")
    _finish(fig, "fig6_composites", show)
    return c50, c100


# ------------------------------------------------------------------ numbers file
def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    matplotlib.use("Agg")
    o = fig_overview(); st = fig_storms_per_year(); ac = fig_acf()
    lc = fig_lagged_corr(); rc = fig_residual_corr(); c50, c100 = fig_composites()
    st.to_csv(RESULTS_DIR / "eda_storms_per_year.csv", index=False)
    ac.to_csv(RESULTS_DIR / "eda_acf.csv", index=False)
    lc.to_csv(RESULTS_DIR / "eda_lagged_corr.csv", index=False)
    rc.to_csv(RESULTS_DIR / "eda_residual_corr.csv", index=False)

    acf_show = ac[ac["lag (days)"].isin([1, 2, 3, 7, 14, 27])].round(3)
    l1 = lc[lc.input_lag_j == 0].copy(); l1["abs"] = l1["corr"].abs()
    top = (l1.sort_values("abs", ascending=False).groupby("target").head(4)[["target", "input", "corr"]].round(3))
    r = rc[rc.period == "2008-2019"].copy(); r["abs"] = r["corr"].abs()
    r["abs_partial"] = r["partial"].abs()
    rtop = r.sort_values("abs", ascending=False).groupby("target").head(5)[["target", "predictor", "corr", "partial", "N"]].round(3)
    ptop = r.dropna(subset=["partial"]).sort_values("abs_partial", ascending=False).groupby("target").head(4)[["target", "predictor", "partial", "corr", "N"]].round(3)
    rwin = rc[rc.period == "window"].copy(); rwin["abs"] = rwin["corr"].abs()
    rwin["abs_partial"] = rwin["partial"].abs()
    rwtop = rwin.dropna(subset=["partial"]).sort_values("abs_partial", ascending=False).groupby("target").head(3)[["target", "predictor", "partial", "corr", "N"]].round(3)

    def at(c, v, hr):
        i = int(np.where(c["rel"] == hr)[0][0]); return float(c[v][0][i])
    dmin_i = int(np.nanargmin(c50["dst"][0])); bmin_i = int(np.nanargmin(c50["bz_gsm"][0]))
    comp = pd.DataFrame([
        {"fact": "episodes used (<= -50 nT / <= -100 nT)", "value": f"{c50['n']} / {c100['n']}"},
        {"fact": "median Dst 48 h before onset (nT)", "value": f"{at(c50, 'dst', -48):.1f}"},
        {"fact": "median Dst at onset (nT)", "value": f"{at(c50, 'dst', 0):.1f}"},
        {"fact": "lowest median Dst (nT) and hour after onset", "value": f"{c50['dst'][0][dmin_i]:.1f} at +{int(c50['rel'][dmin_i])} h"},
        {"fact": "lowest median Bz (nT) and hour relative to onset", "value": f"{c50['bz_gsm'][0][bmin_i]:.1f} at {int(c50['rel'][bmin_i]):+d} h"},
        {"fact": "median speed 48 h before / at onset (km/s)", "value": f"{at(c50, 'speed', -48):.0f} / {at(c50, 'speed', 0):.0f}"},
    ])
    text = f"""# EDA numbers (generated by src/eda.py; do not edit - write interpretations in docs/eda_findings.md)

Daily clean table, N = {o['days']:,} days, 2008-01-04 to 2019-12-31. Units: Dst nT, F10.7 sfu.

## Figure 1 facts
Lowest daily-mean Dst {o['dst_mean_min']:.1f} nT; lowest hourly Dst {o['dst_hourly_min']:.0f} nT; F10.7 range {o['f107_min']:.1f} to {o['f107_max']:.1f} sfu.

## Figure 2: storms per year (episodes by peak year, hourly catalogue)
{md_table(st, floatfmt="{:.1f}")}

## Figure 3: autocorrelation (selected lags)
{md_table(acf_show)}

## Figure 4: strongest correlations of an input with NEXT-day target (input age 0 days = origin day)
{md_table(top)}

## Figure 5: correlations with the persistence residual y(d+1)-y(d), 2008-2019
Plain correlation (strongest five per target):
{md_table(rtop)}

PARTIAL correlation = after removing today's level and today's change of the target (information beyond the target's own history):
{md_table(ptop)}

Same partial correlations, replication window only (N about 2,050):
{md_table(rwtop)}

Noise level: with N about 4,370 a correlation below about 0.03 in size is indistinguishable from zero (95% range 1.96/sqrt(N)).

## Figure 6: storm composite facts (hourly data around onset of <= -50 nT episodes)
{md_table(comp)}
"""
    (DOCS_DIR / "eda_numbers.md").write_text(text)
    print(text)
    print("Saved 6 figures in results/figures and docs/eda_numbers.md")


if __name__ == "__main__":
    main()
