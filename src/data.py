"""Download daily adjusted close prices from Yahoo Finance and cache them as CSV.

Usage:
    python src/data.py            # download (or refresh) data/raw/prices.csv
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from config import ALL_TICKERS, RAW_PRICES


def download_prices(tickers=ALL_TICKERS, start="1995-01-01", end=None) -> pd.DataFrame:
    import yfinance as yf

    px = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)["Close"]
    px = px.dropna(how="all")
    if px.empty:
        raise RuntimeError("Download returned no data. Check your internet connection / yfinance version.")
    return px


def load_prices(refresh: bool = False) -> pd.DataFrame:
    """Return cached prices, downloading them first if needed."""
    if refresh or not RAW_PRICES.exists():
        RAW_PRICES.parent.mkdir(parents=True, exist_ok=True)
        download_prices().to_csv(RAW_PRICES)
    return pd.read_csv(RAW_PRICES, index_col=0, parse_dates=True)


def log_returns(prices: pd.Series) -> pd.Series:
    """Daily log returns in percent (GARCH optimisers behave better on % scale)."""
    return (100 * np.log(prices).diff()).dropna()


if __name__ == "__main__":
    px = load_prices(refresh=True)
    print(f"Saved {px.shape[1]} series, {px.index.min().date()} to {px.index.max().date()} -> {RAW_PRICES}")
    print(px.notna().sum().to_string())
