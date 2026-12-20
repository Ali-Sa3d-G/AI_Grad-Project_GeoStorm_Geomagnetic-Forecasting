# Forecasting Dst and F10.7 (Solar Cycle 24) with NARX and modern neural networks - graduation project

Phase 1 edition, scope updated 2026-12-20. See docs/ (scope_change_2026-12-20.md first).

## Rebuild everything from the raw file
    pip install -r requirements.txt
    python setup_project.py --source path/to/24.txt
    python -m src.run_all

Raw data in data/raw is read-only and never edited. All cleaning is done by scripts.
Main dataset: daily (data/interim/omni_daily_v0.csv). Hourly table: optional extension and source of the storm catalogue.
