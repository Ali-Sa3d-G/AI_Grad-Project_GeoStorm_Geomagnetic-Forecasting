"""Rebuild every output from data/raw/24.txt:  python -m src.run_all"""
from src import parse_omni, build_daily, clean_daily, dataset, data_dictionary, quality_report, storms

if __name__ == "__main__":
    for step in (parse_omni, build_daily, clean_daily, dataset, data_dictionary, quality_report, storms):
        print(f"\n=== {step.__name__} ===")
        step.main()
