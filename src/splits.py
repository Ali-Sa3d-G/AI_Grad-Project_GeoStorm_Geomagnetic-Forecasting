"""Phase 2, Step 4: chronological splits and a train-only scaler, with self-tests.

Run:  python -m src.splits        (prints and checks the splits, writes docs/splits_summary.md)

Rules (project rules, Master Document Section 6)
  * Never a random split. Rows are ordered by time and cut by time.
  * Tune on validation data only; the test part is touched once.
  * Scaling is fitted on the TRAINING part only (TrainOnlyScaler).

Split A (replication, as in the paper): chronological 70 / 15 / 15 of the rows.
    split_a(tab)               -> the whole 2008-2019 period
    split_a(tab, window=True)  -> only the paper-length window (config.REPLICATION_WINDOW)
Split B (main study): expanding window by year. For test year Y:
    train = target dates before year Y-1, validation = year Y-1, test = year Y.
    Test years 2012-2019 (8 folds). Every storm-rich year is tested once.
The label of every row is the value on its target_date, so splits are cut on target_date:
the label dates of train, validation and test never overlap. (Inputs of a test row may include days that
are labels of training rows; that is normal, those days are already known when the forecast is made.)
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.config import DOCS_DIR, PROCESSED_DIR, REPLICATION_WINDOW, ROOT
from src.data_io import md_table
from src.features import feature_columns

RESULTS_DIR = ROOT / "results"
TEST_YEARS = tuple(range(2012, 2020))


@dataclass
class Fold:
    name: str
    train: pd.DataFrame
    val: pd.DataFrame
    test: pd.DataFrame


def split_a(tab: pd.DataFrame, window: bool = False, frac=(0.70, 0.15)) -> Fold:
    t = tab.sort_values("target_date")
    if window:
        w0, w1 = REPLICATION_WINDOW
        t = t[(t["target_date"] >= w0) & (t["target_date"] <= w1)]
    n = len(t)
    i1, i2 = int(n * frac[0]), int(n * (frac[0] + frac[1]))
    return Fold("A-window" if window else "A-full", t.iloc[:i1], t.iloc[i1:i2], t.iloc[i2:])


def split_b(tab: pd.DataFrame, test_years=TEST_YEARS):
    yr = tab["target_date"].dt.year
    folds = []
    for Y in test_years:
        folds.append(Fold(f"B-{Y}", tab[yr < Y - 1], tab[yr == Y - 1], tab[yr == Y]))
    return folds


class TrainOnlyScaler:
    """Standardisation (mean 0, std 1) whose statistics come from the TRAINING part only."""

    def fit(self, train: pd.DataFrame):
        self.cols_ = list(train.columns)
        self.mean_ = train.mean()
        self.std_ = train.std(ddof=0).replace(0.0, 1.0)      # constant column: avoid division by zero
        self.fit_rows_ = len(train)
        self.fit_last_index_ = train.index.max()
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if not hasattr(self, "mean_"):
            raise RuntimeError("fit the scaler on the training part first")
        return (df[self.cols_] - self.mean_) / self.std_

    def inverse(self, values) -> np.ndarray:
        return np.asarray(values) * self.std_.to_numpy() + self.mean_.to_numpy()


def make_xy(fold: Fold, scale: bool = True) -> dict:
    """Ready-to-use arrays. Scalers are fitted on fold.train only and then applied to val and test."""
    cols = feature_columns(fold.train)
    out = {"features": cols}
    if scale:
        xs = TrainOnlyScaler().fit(fold.train[cols])
        ys = TrainOnlyScaler().fit(fold.train[["y"]])
        out["x_scaler"], out["y_scaler"] = xs, ys
        for part in ("train", "val", "test"):
            d = getattr(fold, part)
            out[f"X_{part}"] = xs.transform(d[cols]).to_numpy(dtype=np.float32)
            out[f"y_{part}"] = ys.transform(d[["y"]]).to_numpy(dtype=np.float32)
    else:
        for part in ("train", "val", "test"):
            d = getattr(fold, part)
            out[f"X_{part}"], out[f"y_{part}"] = d[cols].to_numpy(), d[["y"]].to_numpy()
    return out


# ----------------------------------------------------------------------------- checks
def check_fold(f: Fold) -> None:
    for part in (f.train, f.val, f.test):
        assert len(part) > 0, f"{f.name}: empty part"
        assert part["target_date"].is_monotonic_increasing, f"{f.name}: rows not in time order"
    assert f.train["target_date"].max() < f.val["target_date"].min() < f.test["target_date"].min() or \
        f.train["target_date"].max() < f.val["target_date"].min(), f"{f.name}: label dates overlap"
    assert f.val["target_date"].max() < f.test["target_date"].min(), f"{f.name}: validation after test start"
    assert not (set(f.train.index) & set(f.test.index)) and not (set(f.val.index) & set(f.test.index)) \
        and not (set(f.train.index) & set(f.val.index)), f"{f.name}: parts share rows"


def selftest(tab: pd.DataFrame) -> None:
    for window in (False, True):
        check_fold(split_a(tab, window=window))
    w0, w1 = REPLICATION_WINDOW
    fw = split_a(tab, window=True)
    for part in (fw.train, fw.val, fw.test):
        assert part["target_date"].min() >= pd.Timestamp(w0) and part["target_date"].max() <= pd.Timestamp(w1)
    folds = split_b(tab)
    seen = set()
    for f, Y in zip(folds, TEST_YEARS):
        check_fold(f)
        assert (f.test["target_date"].dt.year == Y).all() and (f.val["target_date"].dt.year == Y - 1).all()
        assert f.train["target_date"].dt.year.max() < Y - 1
        assert not (seen & set(f.test.index)), "a test row appears in two folds"
        seen |= set(f.test.index)
    # scaler: statistics come from the training part only
    f = split_a(tab)
    cols = feature_columns(f.train)
    sc = TrainOnlyScaler().fit(f.train[cols])
    assert np.allclose(sc.mean_.to_numpy(), f.train[cols].mean().to_numpy())
    full_mean = tab[cols].mean().to_numpy()
    assert not np.allclose(sc.mean_.to_numpy(), full_mean), "scaler statistics equal the full-data statistics"
    assert sc.fit_last_index_ < f.test.index.min(), "scaler saw test rows"
    z = sc.transform(f.train[cols])
    assert np.allclose(z.mean().to_numpy(), 0, atol=1e-6) and np.allclose(z.std(ddof=0).to_numpy(), 1, atol=1e-6)
    try:
        TrainOnlyScaler().transform(f.test[cols])
        raise AssertionError("an unfitted scaler must refuse to transform")
    except RuntimeError:
        pass


def _episodes(cat, t0, t1) -> dict:
    if cat is None:
        return {-50: None, -100: None}
    m = (cat["peak_time"] >= t0) & (cat["peak_time"] < t1 + pd.Timedelta(days=1))
    return {t: int(((cat["threshold_nT"] == t) & m).sum()) for t in (-50, -100)}


def describe(f: Fold, cat, target: str, unit: str) -> dict:
    ep = _episodes(cat, f.test["target_date"].min(), f.test["target_date"].max())
    return {"target": target, "split": f.name, "train N": len(f.train), "val N": len(f.val), "test N": len(f.test),
            "train from": f"{f.train['target_date'].min():%Y-%m-%d}", "test from": f"{f.test['target_date'].min():%Y-%m-%d}",
            "test to": f"{f.test['target_date'].max():%Y-%m-%d}",
            "test storm days <=-50": int(f.test["label_storm50"].sum()), "test storm days <=-100": int(f.test["label_storm100"].sum()),
            "test episodes <=-50": ep[-50], "test episodes <=-100": ep[-100]}


def main():
    cat_path = PROCESSED_DIR / "storm_catalogue_v1.csv"
    cat = pd.read_csv(cat_path, parse_dates=["peak_time"]) if cat_path.exists() else None
    RESULTS_DIR.mkdir(exist_ok=True)
    rows = []
    for target, unit in (("dst", "nT"), ("f107", "sfu")):
        for h in (1, 2, 3):
            tab = pd.read_csv(PROCESSED_DIR / f"feat_{target}_h{h}.csv", index_col="origin_date",
                              parse_dates=["origin_date", "target_date"])
            selftest(tab)
            folds = [split_a(tab), split_a(tab, window=True)] + split_b(tab)
            for f in folds:
                d = describe(f, cat, target, unit)
                d["horizon"] = h
                rows.append(d)
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "splits_summary.csv", index=False)
    show = df[(df["horizon"] == 1)].drop(columns=["horizon"])
    text = f"""# Splits summary (generated by src/splits.py)

N = number of forecast rows (one per target day). Storm days: any hourly Dst <= threshold on the target day (D12).
Episodes: storm episodes from the hourly catalogue whose peak is inside the test period.
Horizon 1 day shown; other horizons differ by a few rows (full table in results/splits_summary.csv).

Split A = chronological 70/15/15 (full period, and paper-length window). Split B = expanding window by year (test years 2012-2019).

## Dst
{md_table(show[show.target == 'dst'].drop(columns=['target']))}

## F10.7
{md_table(show[show.target == 'f107'].drop(columns=['target']))}

Reading: a fold with few storm days or episodes gives a weak storm test; always report these counts next to every score.
"""
    (DOCS_DIR / "splits_summary.md").write_text(text)
    print(text)
    print("All split and scaler self-tests passed (3 horizons x 2 targets).")


if __name__ == "__main__":
    main()
