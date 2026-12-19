# Geomagnetic storm forecasting (Dst first) - graduation project

Phase 1 edition. See docs/ for the Project Proposal and Master Document.

## Rebuild the Day 2 dataset
    pip install -r requirements.txt
    python setup_project.py --source path/to/24.txt
    python -m src.parse_omni

Raw data in data/raw is read-only and never edited. All cleaning is done by scripts.
