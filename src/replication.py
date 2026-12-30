"""Phase 3: NARX replication on the TEST part, plus the leakage and split checks (replication checklist B3, B5, B6, C6).

Run:  python -m src.replication        (needs PyTorch; about 1-2 minutes)
Output: results/replication_split_a.csv (one row per experiment, target, split, seed)
        docs/replication_report.md      (summary tables, mean and spread over seeds)

PROTOCOL (fixed BEFORE looking at test scores; do not change it after seeing the results)
  * Model: the paper's NARX: 15 tanh neurons, inputs = delays 1:2 (sup_<target>_h1_l2 tables), open loop.
  * Training: Adam lr 0.01, weight decay 1e-4, early stopping on VALIDATION only (src/narx.py). Seeds 0-9.
  * Scaling fitted on the training part only (except experiment E4, which does it wrong on purpose).
  * The test part is scored once per seed and never used to choose anything.
Experiments
  E1  honest: chronological Split A, same rows as the baselines.                       (the real result)
  E2  LEAK: the target day's own solar-wind inputs are added to the inputs (checklist B3).
  E3  LEAK: the rows are split at random instead of in time order (checklist B5).
  E4  LEAK: scaling statistics computed from ALL rows, including the test part (checklist B6).
E2-E4 are diagnostics that show how much each mistake would inflate the scores; they are not candidate models.
"""
import numpy as np
import pandas as pd

from src.config import DOCS_DIR, ROOT
from src.data_io import load_clean, md_table
from src.dataset import build_supervised
from src.features import feature_columns
from src.metrics import corr, evaluate, rmse
from src.model_data import UNITS, aligned_split_a
from src.narx import fit_narx, predict
from src.baselines import fit_ridge
from src.splits import Fold, TrainOnlyScaler, describe, make_xy

RESULTS_DIR = ROOT / "results"
SEEDS = range(10)


def _narx_scores(fold: Fold, seed: int, d: dict, storm_col: str = "label_storm50") -> dict:
    ys = d["y_scaler"]
    model, h = fit_narx(d["X_train"], d["y_train"], d["X_val"], d["y_val"], seed=seed)
    out = {"seed": seed, "best_epoch": h["best_epoch"]}
    preds = {}
    for part in ("train", "val", "test"):
        preds[part] = ys.inverse(predict(model, d[f"X_{part}"]).reshape(-1, 1)).ravel()
        out[f"R_{part}"] = corr(getattr(fold, part)["y"], preds[part])
        out[f"RMSE_{part}"] = rmse(getattr(fold, part)["y"], preds[part])
    t = fold.test
    storm = (t[storm_col] == 1).to_numpy() if storm_col in t else None
    e = evaluate(t["y"], preds["test"], t["y_lag0"], storm)
    out.update({"MAE_test": e["MAE"], "skill_test": e["skill"], "RMSE_storm_days": e["RMSE_storm_days"]})
    return out


def _with_all_data_scaler(fold: Fold) -> dict:
    """E4: scaling statistics come from train + val + test together (the mistake)."""
    cols = feature_columns(fold.train)
    allrows = pd.concat([fold.train, fold.val, fold.test])
    xs = TrainOnlyScaler().fit(allrows[cols])
    ys = TrainOnlyScaler().fit(allrows[["y"]])
    d = {"features": cols, "x_scaler": xs, "y_scaler": ys}
    for part in ("train", "val", "test"):
        p = getattr(fold, part)
        d[f"X_{part}"] = xs.transform(p[cols]).to_numpy(dtype=np.float32)
        d[f"y_{part}"] = ys.transform(p[["y"]]).to_numpy(dtype=np.float32)
    return d


def _random_fold(fl2: Fold, rng_seed: int = 123) -> Fold:
    allrows = pd.concat([fl2.train, fl2.val, fl2.test])
    idx = np.random.default_rng(rng_seed).permutation(len(allrows))
    n_tr, n_va = len(fl2.train), len(fl2.val)
    shuffled = allrows.iloc[idx]
    return Fold("random-split", shuffled.iloc[:n_tr], shuffled.iloc[n_tr:n_tr + n_va], shuffled.iloc[n_tr + n_va:])


def _sameday_fold(target: str, h: int, ff: Fold, clean: pd.DataFrame) -> Fold:
    tab = build_supervised(clean, target, h, n_lags=2, same_day_inputs=True)
    # a few rows drop out because the target day itself has incomplete inputs; keep the common rows only
    cut = lambda part: tab.loc[part.index.intersection(tab.index)]
    return Fold("A-window+sameday", cut(ff.train), cut(ff.val), cut(ff.test))


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    cat = pd.read_csv(ROOT / "data" / "processed" / "storm_catalogue_v1.csv", parse_dates=["peak_time"])
    clean = load_clean()
    rows, refs = [], []
    for target in ("dst", "f107"):
        unit = UNITS[target]
        for window in (True, False):
            ff, fl2 = aligned_split_a(target, 1, window)
            desc = describe(ff, cat, target, unit)
            sizes = {"N_train": len(ff.train), "N_val": len(ff.val), "N_test": len(ff.test)}
            storm = (fl2.test["label_storm50"] == 1).to_numpy() if target == "dst" else None
            pers = evaluate(fl2.test["y"], fl2.test["y_lag0"], fl2.test["y_lag0"], storm)
            pred_r, alpha, _ = fit_ridge(fl2, feature_columns(fl2.train))
            rid = evaluate(fl2.test["y"], pred_r(fl2.test), fl2.test["y_lag0"], storm)
            ymin, ymax = pd.concat([ff.train, ff.val, ff.test])["y"].agg(["min", "max"])
            refs.append({"target": target, "split": ff.name, "unit": unit, **sizes,
                         "test_storm_days_le_-50": desc["test storm days <=-50"], "test_episodes_le_-50": desc["test episodes <=-50"],
                         "test_episodes_le_-100": desc["test episodes <=-100"],
                         "persistence_R": pers["R"], "persistence_RMSE": pers["RMSE"], "persistence_RMSE_storm": pers["RMSE_storm_days"],
                         "ridge_l2_R": rid["R"], "ridge_l2_RMSE": rid["RMSE"], "ridge_l2_skill": rid["skill"], "y_min": ymin, "y_max": ymax})
            # E1 honest
            d = make_xy(fl2, scale=True)
            for s in SEEDS:
                rows.append({"experiment": "E1 honest", "target": target, "split": ff.name, **_narx_scores(fl2, s, d)})
            if not window:
                continue
            # E2 same-day input
            fs = _sameday_fold(target, 1, ff, clean)
            d2 = make_xy(fs, scale=True)
            pers2 = evaluate(fs.test["y"], fs.test["y_lag0"], fs.test["y_lag0"], None)
            refs.append({"target": target, "split": "A-window+sameday", "unit": unit, **sizes, "persistence_R": pers2["R"], "persistence_RMSE": pers2["RMSE"]})
            for s in SEEDS:
                rows.append({"experiment": "E2 LEAK same-day inputs", "target": target, "split": ff.name, **_narx_scores(fs, s, d2)})
            # E3 random split
            fr = _random_fold(fl2)
            d3 = make_xy(fr, scale=True)
            pers3 = evaluate(fr.test["y"], fr.test["y_lag0"], fr.test["y_lag0"], None)
            refs.append({"target": target, "split": "random-split", "unit": unit, **sizes, "persistence_R": pers3["R"], "persistence_RMSE": pers3["RMSE"]})
            for s in SEEDS:
                rows.append({"experiment": "E3 LEAK random split", "target": target, "split": ff.name, **_narx_scores(fr, s, d3)})
            # E4 scaler fitted on all rows
            d4 = _with_all_data_scaler(fl2)
            for s in SEEDS:
                rows.append({"experiment": "E4 LEAK scaler on all data", "target": target, "split": ff.name, **_narx_scores(fl2, s, d4)})
    res = pd.DataFrame(rows)
    ref = pd.DataFrame(refs)
    res.to_csv(RESULTS_DIR / "replication_split_a.csv", index=False)
    ref.to_csv(RESULTS_DIR / "replication_reference.csv", index=False)

    def summ(target, split, exps):
        out = []
        for e in exps:
            r = res[(res.target == target) & (res.split == split) & (res.experiment == e)]
            if r.empty:
                continue
            out.append({"experiment": e, **{f"{k} mean": r[k].mean() for k in ("R_train", "R_val", "R_test", "RMSE_test", "skill_test")},
                        "R_test std": r["R_test"].std(ddof=1), "RMSE_test std": r["RMSE_test"].std(ddof=1),
                        "RMSE storm days": r["RMSE_storm_days"].mean()})
        return pd.DataFrame(out)

    exps = ["E1 honest", "E2 LEAK same-day inputs", "E3 LEAK random split", "E4 LEAK scaler on all data"]
    parts = []
    for target in ("dst", "f107"):
        for split in ("A-window", "A-full"):
            r = ref[(ref.target == target) & (ref.split == split)].iloc[0]
            unit = r["unit"]
            s = summ(target, split, exps if split == "A-window" else exps[:1])
            extra = ""
            if split == "A-window":
                p2 = ref[(ref.target == target) & (ref.split == "A-window+sameday")].iloc[0]
                p3 = ref[(ref.target == target) & (ref.split == "random-split")].iloc[0]
                extra = (f"Persistence on the same rows: E1 R = {r['persistence_R']:.3f}, RMSE = {r['persistence_RMSE']:.2f} {unit}; "
                         f"E2 rows R = {p2['persistence_R']:.3f}; E3 random test rows R = {p3['persistence_R']:.3f}, RMSE = {p3['persistence_RMSE']:.2f} {unit}.\n")
            rng = r["y_max"] - r["y_min"]
            parts.append(f"""### {target.upper()} - {split}
N train / val / test = {int(r['N_train'])} / {int(r['N_val'])} / {int(r['N_test'])}; test storm days <= -50 nT: {r.get('test_storm_days_le_-50', '')}; \
test episodes <= -50 / <= -100 nT: {r.get('test_episodes_le_-50', '')} / {r.get('test_episodes_le_-100', '')}. Units: {unit}.
Reference on the test rows: persistence R = {r['persistence_R']:.3f}, RMSE = {r['persistence_RMSE']:.2f} {unit}; ridge_l2 R = {r['ridge_l2_R']:.3f}, RMSE = {r['ridge_l2_RMSE']:.2f} {unit}, skill {r['ridge_l2_skill']:.3f}.
{extra}Range of y in this split: {r['y_min']:.1f} to {r['y_max']:.1f} {unit}; one unit of a [-1, 1] min-max scale = {rng / 2:.1f} {unit}.
{md_table(s, floatfmt="{:.3f}")}
""")
    text = f"""# NARX replication report (generated by src/replication.py)

Protocol fixed in advance (see the header of src/replication.py): paper architecture (15 tanh neurons, delays 1:2), 10 seeds, early stopping on validation only,
scaling fitted on training only, the test part scored once per seed. Numbers are mean over 10 seeds (spread = standard deviation across seeds).
Skill = 1 - MSE(NARX)/MSE(persistence) on the same test rows. Horizon = 1 day.

The paper reports R about 0.99 in train, validation AND test for next-day Dst, Kp and Ap. Our reference: persistence R and RMSE below.

{chr(10).join(parts)}
## How to read this
- E1 is the honest replication. Compare R_train, R_val, R_test with the paper's 0.99 and with persistence.
- E2, E3, E4 show how much each possible mistake would inflate the scores. If one of them reproduces R about 0.99, that is a candidate explanation
  for the paper's numbers [Verify with the authors]; it is not proof.
- A score is only meaningful next to persistence on the same rows. Always quote N, units and the storm counts above.
"""
    (DOCS_DIR / "replication_report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
