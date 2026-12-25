"""Rebuild every output from data/raw/24.txt:  python -m src.run_all"""
from src import (parse_omni, build_daily, clean_daily, dataset, features, storms, splits,
                 data_dictionary, quality_report, eda)

if __name__ == "__main__":
    for step in (parse_omni, build_daily, clean_daily, dataset, features, storms, splits,
                 data_dictionary, quality_report, eda):
        print(f"\n=== {step.__name__} ===")
        step.main()
