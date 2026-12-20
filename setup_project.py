"""Day 1-2: create the folder structure and store the raw file safely.

Usage (from the repository root):
    python setup_project.py --source /path/to/24.txt

What it does
  1. Creates the agreed folders (README, Section 10 of the Master Document).
  2. Copies 24.txt to data/raw/ and makes it read-only (never edited).
  3. Writes data/raw/manifest.json with the SHA-256 hash, so anyone can check
     the raw file is the original.
  4. Creates docs/decisions_log.md (only if it does not exist yet).
Safe to re-run: it refuses to overwrite a raw file that differs.
"""
import argparse
import hashlib
import json
import shutil
import stat
from pathlib import Path

from src.config import ROOT, RAW_FILE, RAW_DIR

FOLDERS = ["data/raw", "data/interim", "data/processed", "notebooks",
           "src", "results", "docs", "app"]

DECISIONS_LOG = """# Decisions log

Update this file the moment a decision is settled. Status: Open / Decided.

| # | Decision | Recommended default | Status | Decided on | Notes |
|---|----------|---------------------|--------|------------|-------|
| D1 | Download extended OMNIWeb data (Kp, Ap, 2020-2025) | Yes | Open | | |
| D2 | Replication tool | Python (MATLAB only if needed) | Open | | |
| D3 | Resolution | Both: daily (paper comparison), hourly (main study) | Open | | |
| D4 | Core targets | Dst core; Kp and Ap as extensions | Open | | |
| D5 | Real deadline | Needed to scale the plan | Open | | |
| D6 | Dashboard stack | Streamlit | Open | | |
| D7 | Team roles | See Master Document, Section 13 | Open | | |
| D8 | Deep-learning framework (PyTorch or TensorFlow/Keras) | One, agreed by the team | Open | | |
"""

README = """# Geomagnetic storm forecasting (Dst first) - graduation project

Phase 1 edition. See docs/ for the Project Proposal and Master Document.

## Rebuild the Day 2 dataset
    pip install -r requirements.txt
    python setup_project.py --source path/to/24.txt
    python -m src.parse_omni

Raw data in data/raw is read-only and never edited. All cleaning is done by scripts.
"""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, type=Path, help="path to the original 24.txt")
    args = ap.parse_args()

    for folder in FOLDERS:
        (ROOT / folder).mkdir(parents=True, exist_ok=True)

    src_hash = sha256(args.source)
    if RAW_FILE.exists():
        if sha256(RAW_FILE) != src_hash:
            raise SystemExit(f"{RAW_FILE} already exists and is DIFFERENT from the source. "
                             "Raw files are never overwritten; investigate before continuing.")
        print("Raw file already stored and identical - nothing to copy.")
    else:
        shutil.copyfile(args.source, RAW_FILE)
        RAW_FILE.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)  # read-only
        print(f"Copied to {RAW_FILE} (read-only).")

    manifest = {
        "file": RAW_FILE.name,
        "bytes": RAW_FILE.stat().st_size,
        "sha256": src_hash,
        "source": "NASA OMNIWeb Plus, omni2 hourly listing, 2008-01-04 to 2019-12-31",
        "form_url": "https://omniweb.gsfc.nasa.gov/form/dx1.html",
        "download_date": "FILL IN [Verify]",
        "form_settings": "FILL IN [Verify]: resolution, variables selected, date range",
    }
    manifest_path = RAW_DIR / "manifest.json"
    if not manifest_path.exists():  # never overwrite: you fill in the download date by hand
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    for rel, text in (("docs/decisions_log.md", DECISIONS_LOG), ("README.md", README)):
        p = ROOT / rel
        if not p.exists():
            p.write_text(text)
    print("Folders, manifest, decisions log and README are in place.")


if __name__ == "__main__":
    main()
