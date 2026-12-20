"""Day 4-5: storm catalogue v1 (Dst <= -50, <= -100, <= -200 nT) from HOURLY Dst.

Run:  python -m src.storms

Episode definition (Master Document, Section 3): an episode is a run of hours with
Dst <= threshold. Two runs belong to the SAME episode if the time from the last
below-threshold hour of one to the first below-threshold hour of the next is less than
`MIN_SEPARATION_H` (48 h). Otherwise they are separate episodes.
[Decide] The wording "at least 48 hours apart" can be read as that time difference, or as
48 full hours in between. The script reports how much the counts change (sensitivity).

Peak = most negative Dst in the episode (first hour if tied).
An episode belongs to a period if its PEAK time is inside the period.
The catalogue stays hourly even though the models are daily: it is the reference for labelling storm days.
"""
import numpy as np
import pandas as pd

from src.config import DOCS_DIR, PROCESSED_DIR, REPLICATION_WINDOW
from src.data_io import load_daily, load_parsed, md_table

THRESHOLDS = (-50, -100, -200)
MIN_SEPARATION_H = 48


def find_episodes(dst: pd.Series, threshold: int, min_sep_h: int = MIN_SEPARATION_H) -> pd.DataFrame:
    below = (dst <= threshold).to_numpy()
    idx = np.flatnonzero(below)
    cols = ["threshold_nT", "start", "end", "duration_h", "hours_below", "n_runs",
            "peak_dst_nT", "peak_time", "start_to_peak_h"]
    if idx.size == 0:
        return pd.DataFrame(columns=cols)
    breaks = np.flatnonzero(np.diff(idx) > 1)
    run_starts = np.r_[idx[0], idx[breaks + 1]]
    run_ends = np.r_[idx[breaks], idx[-1]]
    groups, cur = [], [run_starts[0], run_ends[0], 1]
    for s, e in zip(run_starts[1:], run_ends[1:]):
        if s - cur[1] < min_sep_h:
            cur[1], cur[2] = e, cur[2] + 1
        else:
            groups.append(cur)
            cur = [s, e, 1]
    groups.append(cur)

    vals, times, out = dst.to_numpy(), dst.index, []
    for s, e, n_runs in groups:
        seg = vals[s:e + 1]
        k = s + int(np.argmin(seg))
        out.append({"threshold_nT": threshold, "start": times[s], "end": times[e],
                    "duration_h": e - s + 1, "hours_below": int((seg <= threshold).sum()),
                    "n_runs": n_runs, "peak_dst_nT": int(vals[k]), "peak_time": times[k],
                    "start_to_peak_h": k - s})
    return pd.DataFrame(out, columns=cols)


def count_in(cat: pd.DataFrame, t0, t1) -> dict:
    """Episodes per threshold whose peak lies in [t0, t1)."""
    m = (cat["peak_time"] >= t0) & (cat["peak_time"] < t1)
    return {t: int(((cat["threshold_nT"] == t) & m).sum()) for t in THRESHOLDS}


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = load_parsed()
    dst = df["dst"]

    cat = pd.concat([find_episodes(dst, t) for t in THRESHOLDS], ignore_index=True)
    cat.insert(0, "episode_id", [f"T{abs(t)}_{i:03d}" for t, i in
                                 zip(cat["threshold_nT"], cat.groupby("threshold_nT").cumcount() + 1)])
    cat.to_csv(PROCESSED_DIR / "storm_catalogue_v1.csv", index=False, date_format="%Y-%m-%d %H:%M")

    cat["year"] = cat["peak_time"].dt.year
    per_year = (cat.pivot_table(index="year", columns="threshold_nT", values="episode_id",
                                aggfunc="count", fill_value=0)
                .reindex(range(dst.index.year.min(), dst.index.year.max() + 1), fill_value=0))
    per_year.columns = [f"<= {c} nT" for c in per_year.columns]
    per_year = per_year.reset_index().rename(columns={"year": "Year (peak)"})
    per_year["Hours in year"] = [int((dst.index.year == y).sum()) for y in per_year["Year (peak)"]]

    # ---- sensitivity to the 48 h wording ----------------------------------
    sens = pd.DataFrame([{"separation rule (h)": sep,
                          **{f"<= {t} nT": len(find_episodes(dst, t, sep)) for t in THRESHOLDS}}
                         for sep in (47, 48, 49)])
    totals = {t: int((cat["threshold_nT"] == t).sum()) for t in THRESHOLDS}

    # ---- Split A on DAILY data (last 15% of days), full period and replication window ----
    day = load_daily()
    end_all = day.index[-1] + pd.Timedelta(days=1)

    def split_a(days: pd.DataFrame):
        n = len(days)
        return {"Days": n, "Train days (70%)": int(n * 0.70), "Validation days (15%)": int(n * 0.85) - int(n * 0.70),
                "Test days (15%)": n - int(n * 0.85), "Test starts": days.index[int(n * 0.85)]}

    w0, w1 = REPLICATION_WINDOW
    wday = day.loc[w0:w1]
    rows = []
    for label, d, t_end in (("Full 2008-2019", day, end_all),
                            (f"Window {w0} to {w1}", wday, wday.index[-1] + pd.Timedelta(days=1))):
        s = split_a(d)
        c_all = count_in(cat, d.index[0], t_end)
        c_test = count_in(cat, s["Test starts"], t_end)
        rows.append({"Dataset": label, "Days": s["Days"], "Train days": s["Train days (70%)"],
                     "Val days": s["Validation days (15%)"], "Test days": s["Test days (15%)"],
                     "Test starts": f"{s['Test starts']:%Y-%m-%d}",
                     "Episodes <= -50 (all)": c_all[-50], "<= -100 (all)": c_all[-100],
                     "Episodes <= -50 (test)": c_test[-50], "<= -100 (test)": c_test[-100]})
    splits = pd.DataFrame(rows)

    top = (cat[cat["threshold_nT"] == -100].sort_values("peak_dst_nT").head(10)
           [["peak_time", "peak_dst_nT", "duration_h", "hours_below"]]
           .assign(peak_time=lambda d: d["peak_time"].dt.strftime("%Y-%m-%d %H:%M")))

    text = f"""# Storm catalogue v1 - summary (Dst, hourly source, 2008-2019)

Catalogue file: `data/processed/storm_catalogue_v1.csv` (one row per episode and threshold).
Sample: {len(dst):,} hourly Dst values, units nT. Dst has no missing values.
Episodes separated by at least {MIN_SEPARATION_H} h (time from last below-threshold hour to the next one is >= {MIN_SEPARATION_H} h).
The catalogue is built from HOURLY Dst because daily means hide storms. It is used to label storm days in the daily models.

## Episode counts (whole file)
| Threshold | Episodes |
|---|---|
| Dst <= -50 nT (moderate) | {totals[-50]} |
| Dst <= -100 nT (intense) | {totals[-100]} |
| Dst <= -200 nT (very intense) | {totals[-200]} |

## Sensitivity to the wording of the 48 h rule [Decide]
{md_table(sens)}

## Episodes per year (by peak time)
{md_table(per_year)}

## Split A (chronological 70/15/15 on DAILY rows): full period and replication window
Episodes are counted by peak time. "all" = whole dataset, "test" = from the test start date to the end.
{md_table(splits)}

Reading: the test part of a plain 70/15/15 split holds very few storms in both datasets (see the "test" columns).
Results must always report these counts. The main evaluation (Split B, yearly expanding window) is built in Phase 5.

## Ten strongest episodes (<= -100 nT list)
{md_table(top)}
"""
    (DOCS_DIR / "storm_catalogue_summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
