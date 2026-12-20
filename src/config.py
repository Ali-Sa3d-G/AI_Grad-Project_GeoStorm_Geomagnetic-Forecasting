"""Shared constants for the project: paths and the OMNI variable table.

The VARIABLES table is the single source of truth for column names, units and
fill codes. The data dictionary (Day 3) will be generated from it.
Units marked [Verify] are not stated in the file header; check them against
the OMNIWeb documentation (omniweb.gsfc.nasa.gov) before publishing.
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
PARSED_CSV = INTERIM_DIR / "omni_hourly_v0.csv"     # parsed + fill codes -> NaN
PARSED_PARQUET = INTERIM_DIR / "omni_hourly_v0.parquet"
PARSE_LOG = INTERIM_DIR / "omni_hourly_v0_parse_log.json"

SEED = 42  # used by every stochastic step in later phases


@dataclass(frozen=True)
class Variable:
    name: str                 # column name in our tables
    file_col: str             # column label in the OMNI listing
    description: str
    unit: str
    fill: Optional[float]     # fill code meaning "missing"; None = no fill code
    role: str                 # input / target


# Order = column order in 24.txt after YEAR, DOY, HR
VARIABLES = [
    Variable("b_scalar",    "1", "Scalar B, magnitude of the IMF",                "nT",    999.9,     "input"),
    Variable("bz_gsm",      "2", "Bz, north-south IMF component (GSM)",           "nT",    999.9,     "input (key driver)"),
    Variable("temperature", "3", "Solar wind plasma temperature",                 "K",     9999999.0, "input"),
    Variable("density",     "4", "Solar wind proton density",                     "cm^-3", 999.9,     "input"),
    Variable("speed",       "5", "Solar wind plasma speed",                       "km/s",  9999.0,    "input"),
    Variable("pressure",    "6", "Flow (dynamic) pressure",                       "nPa",   99.99,     "input"),   # [Verify] unit
    Variable("ey",          "7", "Electric field Ey (header says 'E electric field')", "mV/m", 999.99, "input (key driver)"),  # [Verify] unit
    Variable("dst",         "8", "Dst index",                                     "nT",    None,      "target"),
    Variable("f107",        "9", "F10.7 solar radio flux",                        "sfu",   999.9,     "input (solar activity)"),
]

VAR_NAMES = [v.name for v in VARIABLES]
INPUT_NAMES = [v.name for v in VARIABLES if v.role != "target"]
FILL_CODES = {v.name: v.fill for v in VARIABLES if v.fill is not None}
