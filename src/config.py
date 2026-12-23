"""Shared constants for the project: paths, scope and the OMNI variable table.

The VARIABLES table is the single source of truth for column names, units and
fill codes. The data dictionary is generated from it.
Units marked [Verify] are not stated in the file header; check them against
the OMNIWeb documentation before publishing.

SCOPE (decided 2026-12-20, see docs/scope_change_2026-12-20.md):
  * Targets: Dst (main) and F10.7 (second target). Kp and Ap are not used.
  * Daily data is the main resolution; the hourly file stays as an optional extension.
  * Data: Solar Cycle 24 only (2008-2019). A paper-length window is used for replication.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
INTERIM_DIR = ROOT / "data" / "interim"
PROCESSED_DIR = ROOT / "data" / "processed"
DOCS_DIR = ROOT / "docs"

RAW_FILE = RAW_DIR / "24.txt"                       # original OMNIWeb listing, never edited
PARSED_CSV = INTERIM_DIR / "omni_hourly_v0.csv"     # hourly: parsed + fill codes -> NaN
PARSED_PARQUET = INTERIM_DIR / "omni_hourly_v0.parquet"
PARSE_LOG = INTERIM_DIR / "omni_hourly_v0_parse_log.json"
DAILY_CSV = INTERIM_DIR / "omni_daily_v0.csv"       # daily: built from the hourly table
DAILY_LOG = INTERIM_DIR / "omni_daily_v0_build_log.json"
CLEAN_CSV = PROCESSED_DIR / "daily_clean_v1.csv"        # Phase 2, step 1: cleaned daily table
CLEAN_LOG = PROCESSED_DIR / "daily_clean_v1_log.json"

SEED = 42  # used by every stochastic step in later phases

# --- scope settings ---------------------------------------------------------
MAIN_TARGET = "dst"
SECOND_TARGET = "f107"
TARGETS = [MAIN_TARGET, SECOND_TARGET]

# A day's mean is only computed if at least this many of its 24 hours are valid. [Decide] D10
MIN_VALID_HOURS_PER_DAY = 18

# Cleaning (Phase 2). Gaps in INPUT columns are filled with the last known value (causal: never uses
# the future), for at most this many consecutive days. Targets (Dst, F10.7) are NEVER filled. [Decide] D16
MAX_FILL_DAYS = 1

# Generous physical plausibility limits for DAILY means (used only to flag, never to delete). [Added]
PLAUSIBLE_RANGES = {
    "b_scalar": (0.0, 100.0), "bz_gsm": (-60.0, 60.0), "temperature": (1e3, 1e7),
    "density": (0.0, 200.0), "speed": (200.0, 1500.0), "pressure": (0.0, 100.0),
    "ey": (-30.0, 30.0), "dst": (-500.0, 100.0), "f107": (50.0, 400.0),
}

# Paper-length window for the replication (the paper: 2020-01-01 to 2025-08-21, about 2,060 days,
# the rising phase of Cycle 25). Our analogue: the rising phase of Cycle 24, same length. [Decide] D9
REPLICATION_WINDOW = ("2009-01-01", "2014-08-21")


@dataclass(frozen=True)
class Variable:
    name: str                 # column name in our tables
    file_col: str             # column label in the OMNI listing
    description: str
    unit: str
    fill: Optional[float]     # fill code meaning "missing"; None = no fill code
    role: str                 # see below


# Order = column order in 24.txt after YEAR, DOY, HR
VARIABLES = [
    Variable("b_scalar",    "1", "Scalar B, magnitude of the IMF",                "nT",    999.9,     "input"),
    Variable("bz_gsm",      "2", "Bz, north-south IMF component (GSM)",           "nT",    999.9,     "input (key driver)"),
    Variable("temperature", "3", "Solar wind plasma temperature",                 "K",     9999999.0, "input"),
    Variable("density",     "4", "Solar wind proton density",                     "cm^-3", 999.9,     "input"),
    Variable("speed",       "5", "Solar wind plasma speed",                       "km/s",  9999.0,    "input"),
    Variable("pressure",    "6", "Flow (dynamic) pressure",                       "nPa",   99.99,     "input"),   # [Verify] unit
    Variable("ey",          "7", "Electric field Ey (header says 'E electric field')", "mV/m", 999.99, "input (key driver)"),  # [Verify] unit
    Variable("dst",         "8", "Dst index",                                     "nT",    None,      "TARGET 1 (main)"),
    Variable("f107",        "9", "F10.7 solar radio flux",                        "sfu",   999.9,     "TARGET 2 (second)"),
]

VAR_NAMES = [v.name for v in VARIABLES]
FILL_CODES = {v.name: v.fill for v in VARIABLES if v.fill is not None}
# The seven solar-wind drivers (predictors for both targets)
SOLAR_WIND_NAMES = [v.name for v in VARIABLES if v.name not in TARGETS]
# All candidate predictors for Dst models (solar wind + F10.7). For the F10.7 model, F10.7 may only
# enter as its own past values (NARX feedback), never as a same-day input.
INPUT_NAMES = [v.name for v in VARIABLES if v.name != MAIN_TARGET]
