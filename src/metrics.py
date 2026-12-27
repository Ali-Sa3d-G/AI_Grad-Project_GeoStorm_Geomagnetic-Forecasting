"""Scores used everywhere (Master Document Section 6). All functions take plain arrays.

Units: RMSE and MAE are in the unit of the target (nT for Dst, sfu for F10.7). R has no unit.
Skill score against persistence:  1 - MSE(model) / MSE(persistence).
    0 = no better than repeating the last value, 1 = perfect, negative = worse than persistence.
"""
import numpy as np


def _a(x):
    return np.asarray(x, dtype=float).ravel()


def rmse(y, p) -> float:
    y, p = _a(y), _a(p)
    return float(np.sqrt(np.mean((y - p) ** 2)))


def mae(y, p) -> float:
    y, p = _a(y), _a(p)
    return float(np.mean(np.abs(y - p)))


def corr(y, p) -> float:
    y, p = _a(y), _a(p)
    if np.std(y) == 0 or np.std(p) == 0:
        return float("nan")
    return float(np.corrcoef(y, p)[0, 1])


def skill(y, p, p_ref) -> float:
    y, p, p_ref = _a(y), _a(p), _a(p_ref)
    return float(1.0 - np.mean((y - p) ** 2) / np.mean((y - p_ref) ** 2))


def evaluate(y, p, p_ref, storm_mask=None) -> dict:
    """RMSE, MAE, R, skill vs persistence (p_ref), and RMSE on the storm rows given by storm_mask."""
    y, p, p_ref = _a(y), _a(p), _a(p_ref)
    out = {"N": int(len(y)), "RMSE": rmse(y, p), "MAE": mae(y, p), "R": corr(y, p), "skill": skill(y, p, p_ref)}
    if storm_mask is not None and np.asarray(storm_mask).sum() > 0:
        m = np.asarray(storm_mask).astype(bool)
        out["RMSE_storm_days"] = rmse(y[m], p[m])
        out["N_storm_days"] = int(m.sum())
    else:
        out["RMSE_storm_days"] = float("nan")
        out["N_storm_days"] = 0
    return out
