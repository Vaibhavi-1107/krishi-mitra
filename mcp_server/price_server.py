"""
price_server.py
MCP server for Krishi Mitra. Exposes commodity price trend tools
backed by the processed Gujarat Cotton/Groundnut dataset (sourced
from a public Kaggle dataset of Indian mandi prices, 2019-2021).

This is intentionally HISTORICAL TREND data, not live pricing -
the tool descriptions and responses are explicit about this so
the agent never claims false real-time accuracy to a farmer.

Run standalone for testing:
    python mcp_server/price_server.py
"""

from pathlib import Path
import pandas as pd
from mcp.server.fastmcp import FastMCP

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "gujarat_cotton_groundnut.csv"

mcp = FastMCP("krishi-mitra-price-server")

_df_cache: pd.DataFrame | None = None


def _load_data() -> pd.DataFrame:
    """Lazy-load and cache the processed price dataset."""
    global _df_cache
    if _df_cache is None:
        _df_cache = pd.read_csv(DATA_PATH, parse_dates=["date"])
    return _df_cache


@mcp.tool()
def get_price_trend(commodity: str, district: str = "") -> dict:
    """
    Returns historical price trend statistics for Cotton or Groundnut
    in Gujarat, optionally filtered to a specific district.

    IMPORTANT: This data is historical (2019-2021), sourced from a
    public Kaggle dataset of Indian mandi prices. It should be
    presented to the farmer as a seasonal/historical trend reference
    (e.g. "prices have historically peaked around X month"), NOT as
    a live current price.

    Args:
        commodity: "Cotton" or "Groundnut" (case-insensitive)
        district: Optional Gujarat district name (e.g. "Rajkot").
                  If omitted, aggregates across all Gujarat districts.

    Returns:
        dict with overall stats, monthly average modal price breakdown,
        and the best/worst historical months by average price.
    """
    df = _load_data()
    commodity_clean = commodity.strip().lower()

    subset = df[df["commodity_name"].str.lower() == commodity_clean]
    if subset.empty:
        return {
            "error": f"No data found for commodity '{commodity}'. "
                     f"Supported commodities: Cotton, Groundnut."
        }

    if district:
        district_subset = subset[subset["district"].str.lower() == district.strip().lower()]
        if district_subset.empty:
            available = sorted(subset["district"].unique().tolist())
            return {
                "error": f"No data found for district '{district}'.",
                "available_districts": available,
            }
        subset = district_subset

    monthly = (
        subset.groupby("month_name")["modal_price"]
        .mean()
        .round(2)
        .sort_values(ascending=False)
    )

    return {
        "commodity": commodity_clean.capitalize(),
        "district": district if district else "All Gujarat districts",
        "data_period": "2019-05-22 to 2021-10-01",
        "data_note": "Historical mandi price data (not live). Use for seasonal trend guidance only.",
        "overall_avg_modal_price": round(subset["modal_price"].mean(), 2),
        "overall_min_price": round(subset["min_price"].min(), 2),
        "overall_max_price": round(subset["max_price"].max(), 2),
        "best_month_to_sell": monthly.index[0],
        "best_month_avg_price": float(monthly.iloc[0]),
        "worst_month_to_sell": monthly.index[-1],
        "worst_month_avg_price": float(monthly.iloc[-1]),
        "monthly_avg_prices": monthly.to_dict(),
        "record_count": len(subset),
    }


@mcp.tool()
def list_available_districts(commodity: str = "") -> dict:
    """
    Lists Gujarat districts that have price data available,
    optionally filtered by commodity.

    Args:
        commodity: Optional "Cotton" or "Groundnut" filter.
    """
    df = _load_data()
    if commodity:
        df = df[df["commodity_name"].str.lower() == commodity.strip().lower()]

    counts = df["district"].value_counts().to_dict()
    return {
        "districts": sorted(counts.keys()),
        "record_counts_by_district": counts,
    }


if __name__ == "__main__":
    mcp.run()
