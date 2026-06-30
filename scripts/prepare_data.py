"""
prepare_data.py
Filters the raw Kaggle commodity price dataset down to Gujarat
Cotton + Groundnut records, and saves a clean processed CSV that
the MCP server reads at runtime (fast, no need to scan the full
348-commodity file every query).

Run once:
    python scripts/prepare_data.py
"""

import pandas as pd
from pathlib import Path

RAW_PATH = Path("data/raw/commodity_prices.csv")
OUT_PATH = Path("data/processed/gujarat_cotton_groundnut.csv")


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RAW_PATH, low_memory=False)

    mask = (
        df["commodity_name"].str.lower().isin(["cotton", "groundnut"])
        & (df["state"] == "Gujarat")
    )
    clean = df.loc[mask].copy()

    # Drop rows with clearly invalid/zero prices (data entry errors in the
    # source dataset) so they don't distort averages or look broken in the demo.
    clean = clean[
        (clean["min_price"] > 0) & (clean["max_price"] > 0) & (clean["modal_price"] > 0)
    ]

    clean["date"] = pd.to_datetime(clean["date"], errors="coerce")
    clean = clean.dropna(subset=["date"])
    clean["month"] = clean["date"].dt.month
    clean["month_name"] = clean["date"].dt.strftime("%B")
    clean["year"] = clean["date"].dt.year

    # Keep only the columns we actually need downstream
    clean = clean[
        [
            "commodity_name",
            "district",
            "market",
            "min_price",
            "max_price",
            "modal_price",
            "date",
            "month",
            "month_name",
            "year",
        ]
    ]

    clean.to_csv(OUT_PATH, index=False)
    print(f"Saved {len(clean)} rows to {OUT_PATH}")
    print(clean["commodity_name"].value_counts())
    print(f"Districts covered: {clean['district'].nunique()}")
    print(f"Date range: {clean['date'].min()} to {clean['date'].max()}")


if __name__ == "__main__":
    main()
