"""
verify_datasets.py
Downloads the two candidate Kaggle price datasets and checks whether
Cotton / Groundnut appear as commodities, before we commit to using them.

SETUP (run once):
    pip install kaggle
    # Place your kaggle.json (from kaggle.com/settings -> API -> Create New Token)
    # at ~/.kaggle/kaggle.json  (Linux/Mac) or C:\\Users\\<you>\\.kaggle\\kaggle.json (Windows)

RUN:
    python verify_datasets.py
"""

import os
import zipfile
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATASETS = [
    "syedjaferk/agriculture-commodity-data-2019",
    "ishankat/daily-wholesale-commodity-prices-india-mandis",
]

CROPS_TO_CHECK = ["cotton", "groundnut"]


def download_dataset(slug: str) -> Path:
    """Downloads a Kaggle dataset by slug into data/raw/<slug-name>/"""
    import kaggle  # imported here so script gives a clean error if kaggle.json missing

    target = DATA_DIR / slug.split("/")[-1]
    target.mkdir(exist_ok=True)
    print(f"Downloading {slug} ...")
    kaggle.api.dataset_download_files(slug, path=str(target), unzip=True)
    return target


def find_commodity_column(df: pd.DataFrame) -> str | None:
    """Heuristic: find the column most likely to hold commodity names."""
    candidates = [c for c in df.columns if "commodity" in c.lower()]
    return candidates[0] if candidates else None


def check_crops_present(csv_path: Path):
    print(f"\nChecking: {csv_path.name}")
    try:
        df = pd.read_csv(csv_path, low_memory=False)
    except Exception as e:
        print(f"  Could not read {csv_path}: {e}")
        return

    col = find_commodity_column(df)
    if not col:
        print(f"  No obvious commodity column found. Columns: {list(df.columns)}")
        return

    values = df[col].astype(str).str.lower()
    for crop in CROPS_TO_CHECK:
        matches = values.str.contains(crop, na=False).sum()
        status = "FOUND" if matches > 0 else "NOT FOUND"
        print(f"  {crop.capitalize()}: {status} ({matches} rows)")


def main():
    for slug in DATASETS:
        folder = download_dataset(slug)
        csv_files = list(folder.glob("*.csv"))
        if not csv_files:
            print(f"No CSV files found in {folder}")
            continue
        for csv_file in csv_files:
            check_crops_present(csv_file)


if __name__ == "__main__":
    main()
