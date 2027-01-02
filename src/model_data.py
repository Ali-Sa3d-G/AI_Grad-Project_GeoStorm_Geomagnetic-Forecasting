"""Same rows for every model. One place that loads the tables and aligns them.

The rich feature table (feat_*.csv) has the strictest row rules (27-day windows), so it decides which rows exist.
The NARX table (sup_*_l2.csv: the paper's inputs, delays 1:2) is then cut to exactly the same rows, so
persistence, ridge, NARX, XGBoost and GRU are all scored on identical train/validation/test rows.
"""
import pandas as pd

from src.config import PROCESSED_DIR
from src.splits import Fold, split_a, split_b

UNITS = {"dst": "nT", "f107": "sfu"}


def load_feat(target: str, h: int) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / f"feat_{target}_h{h}.csv", index_col="origin_date",
                       parse_dates=["origin_date", "target_date"])


def load_l2(target: str, h: int) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / f"sup_{target}_h{h}_l2.csv", index_col="origin_date",
                       parse_dates=["origin_date", "target_date"])


def _align(f: Fold, sup: pd.DataFrame) -> Fold:
    return Fold(f.name, sup.loc[f.train.index], sup.loc[f.val.index], sup.loc[f.test.index])


def aligned_split_a(target: str, h: int, window: bool):
    """Returns (fold with rich features, fold with the NARX inputs) over identical rows."""
    feat, sup = load_feat(target, h), load_l2(target, h)
    assert feat.index.isin(sup.index).all(), "feature rows must be a subset of the NARX-table rows"
    f = split_a(feat, window=window)
    fl2 = _align(f, sup)
    for part in ("train", "val", "test"):
        a, b = getattr(f, part), getattr(fl2, part)
        assert (a.index == b.index).all() and (a["y"].to_numpy() == b["y"].to_numpy()).all()
    return f, fl2


def aligned_split_b(target: str, h: int):
    feat, sup = load_feat(target, h), load_l2(target, h)
    return [(f, _align(f, sup)) for f in split_b(feat)]
