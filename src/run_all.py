"""Rebuild every output from data/raw/24.txt:  python -m src.run_all
(The NARX files src/narx.py and src/narx_check.py need PyTorch and are run separately.)"""
from src import (parse_omni, build_daily, clean_daily, dataset, features, storms, splits,
                 baselines, data_dictionary, quality_report, eda)

if __name__ == "__main__":
    for step in (parse_omni, build_daily, clean_daily, dataset, features, storms, splits,
                 baselines, data_dictionary, quality_report, eda):
        print(f"\n=== {step.__name__} ===")
        step.main()
