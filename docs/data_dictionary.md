# Data dictionary - OMNI hourly, Solar Cycle 24 (24.txt), parsed v0

Source: NASA OMNIWeb Plus, omni2 hourly listing, 2008-01-04 to 2019-12-31 (see data/raw/manifest.json).
Generated from `src/config.py` - edit the table there, not here.

## Time index
- Column `time_utc`: built from YEAR, DOY, HR; hourly, UTC, 105,120 rows, no gaps or duplicates.
- [Verify] Whether the OMNI hourly value is stamped at the start or the centre of the averaging hour (check OMNI documentation).

## Variables
| Variable | File column | Description | Unit | Fill code (= missing) | Role | Note |
|---|---|---|---|---|---|---|
| b_scalar | 1 | Scalar B, magnitude of the IMF | nT | 999.9 | input |  |
| bz_gsm | 2 | Bz, north-south IMF component (GSM) | nT | 999.9 | input (key driver) |  |
| temperature | 3 | Solar wind plasma temperature | K | 1e+07 | input |  |
| density | 4 | Solar wind proton density | cm^-3 | 999.9 | input |  |
| speed | 5 | Solar wind plasma speed | km/s | 9999 | input |  |
| pressure | 6 | Flow (dynamic) pressure | nPa | 99.99 | input | [Verify] unit not in file header; internal check in quality report |
| ey | 7 | Electric field Ey (header says 'E electric field') | mV/m | 999.99 | input (key driver) | [Verify] unit not in file header; internal check in quality report |
| dst | 8 | Dst index | nT | none | target |  |
| f107 | 9 | F10.7 solar radio flux | sfu | 999.9 | input (solar activity) |  |

## Fill codes
| Variable | Fill code in file | Our treatment |
|---|---|---|
| b_scalar | 999.9 | converted to NaN (no interpolation in v0) |
| bz_gsm | 999.9 | converted to NaN (no interpolation in v0) |
| temperature | 1e+07 | converted to NaN (no interpolation in v0) |
| density | 999.9 | converted to NaN (no interpolation in v0) |
| speed | 9999 | converted to NaN (no interpolation in v0) |
| pressure | 99.99 | converted to NaN (no interpolation in v0) |
| ey | 999.99 | converted to NaN (no interpolation in v0) |
| f107 | 999.9 | converted to NaN (no interpolation in v0) |

Dst has no fill code in this file and no missing values. Dst is never edited.

## Conventions
- Missing values are NaN in `data/interim/omni_hourly_v0.csv`.
- Dst is stored as integer nT; all other variables as floats.
- Kp and Ap are not in this file. They come with the extended download (see docs/extended_download_guide.md).
  [Verify] OMNI stores Kp multiplied by 10 (27 means 2.7).
