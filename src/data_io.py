"""Loading helpers shared by all later scripts."""
import pandas as pd
from src.config import CLEAN_CSV, DAILY_CSV, PARSED_CSV, REPLICATION_WINDOW


def load_parsed() -> pd.DataFrame:
    """Hourly OMNI table (UTC index) produced by src.parse_omni. Fill codes are NaN."""
    if not PARSED_CSV.exists():
        raise SystemExit(f"{PARSED_CSV} not found. Run: python -m src.parse_omni")
    return pd.read_csv(PARSED_CSV, index_col="time_utc", parse_dates=True)


def load_daily(window: bool = False) -> pd.DataFrame:
    """Daily table (UTC days) produced by src.build_daily.
    window=True returns only the paper-length replication window (config.REPLICATION_WINDOW)."""
    if not DAILY_CSV.exists():
        raise SystemExit(f"{DAILY_CSV} not found. Run: python -m src.build_daily")
    d = pd.read_csv(DAILY_CSV, index_col="date_utc", parse_dates=True)
    return d.loc[REPLICATION_WINDOW[0]:REPLICATION_WINDOW[1]] if window else d


def load_clean(window: bool = False) -> pd.DataFrame:
    """Cleaned daily table (Phase 2, step 1) produced by src.clean_daily."""
    if not CLEAN_CSV.exists():
        raise SystemExit(f"{CLEAN_CSV} not found. Run: python -m src.clean_daily")
    d = pd.read_csv(CLEAN_CSV, index_col="date_utc", parse_dates=True)
    return d.loc[REPLICATION_WINDOW[0]:REPLICATION_WINDOW[1]] if window else d


def md_table(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    """Tiny markdown-table writer (no extra dependency)."""
    def fmt(x):
        if isinstance(x, float):
            return "" if pd.isna(x) else floatfmt.format(x)
        return str(x)
    head = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "|".join("---" for _ in df.columns) + "|"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, sep] + body)
