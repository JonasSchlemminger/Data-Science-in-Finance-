"""SALP step 3: download daily prices for the 13F long book and run data checks.

Usage:
    python src/salp_prices.py             # use data/raw/salp_prices.csv if it exists
    python src/salp_prices.py --refresh   # force a fresh download from Yahoo Finance

Writes
    data/raw/salp_prices.csv                          adjusted daily closes (not committed)
    results/tables/salp_price_history.csv             first/last date and #obs per ticker
    results/tables/salp_price_check_2026-06-30.csv    yfinance close vs 13F implied price
"""
from __future__ import annotations

import argparse
import sys

import pandas as pd

import salp_config as cfg


def load_holdings() -> pd.DataFrame:
    """13F share positions (options rows dropped)."""
    h = pd.read_csv(cfg.HOLDINGS_FILE, dtype={"cusip": str})
    shares = h[h["option_type"] == "shares"].copy()
    print(f"13F holdings: {len(h)} rows, {len(shares)} share positions, "
          f"{shares['value_usd'].sum() / 1e9:.2f} bn USD")
    return shares


def download_prices(tickers: list[str]) -> pd.DataFrame:
    """Adjusted daily closes, one column per ticker."""
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance is missing. Run: pip install -r requirements.txt")

    print(f"Downloading {len(tickers)} tickers from {cfg.PRICE_START} ...")
    raw = yf.download(tickers, start=cfg.PRICE_START, end=cfg.PRICE_END,
                      auto_adjust=True, progress=False)
    if raw.empty:
        sys.exit("Download returned no data. Check the internet connection or retry later "
                 "(Yahoo sometimes rate-limits requests).")
    px = raw["Close"]
    if isinstance(px, pd.Series):  # single-ticker edge case
        px = px.to_frame(tickers[0])
    px.index = pd.to_datetime(px.index).tz_localize(None)
    return px.sort_index()[sorted(px.columns)]


def load_prices(tickers: list[str], refresh: bool = False) -> pd.DataFrame:
    """Return cached prices; download if missing, incomplete or refresh=True."""
    if cfg.PRICES_FILE.exists() and not refresh:
        px = pd.read_csv(cfg.PRICES_FILE, index_col=0, parse_dates=True)
        if set(tickers) <= set(px.columns):
            print(f"Using cached prices: {cfg.PRICES_FILE.relative_to(cfg.ROOT)} (--refresh to update)")
            return px
        print("Cached prices lack some tickers; downloading again.")
    px = download_prices(tickers)
    cfg.PRICES_FILE.parent.mkdir(parents=True, exist_ok=True)
    px.to_csv(cfg.PRICES_FILE)
    return px


def history_overview(px: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "first_date": px.apply(lambda s: s.first_valid_index()),
        "last_date": px.apply(lambda s: s.last_valid_index()),
        "n_obs": px.notna().sum(),
    }).sort_values("first_date")


def report_date_check(px: pd.DataFrame, holdings: pd.DataFrame) -> pd.DataFrame:
    """yfinance close on (or just before) the report date vs the 13F implied price."""
    report = pd.Timestamp(cfg.REPORT_DATE)
    before = px.loc[:report]
    close = before.ffill().iloc[-1] if len(before) else pd.Series(dtype=float)
    check = holdings.set_index("ticker")[["implied_price_usd", "weight_long_shares"]]
    check = check.rename(columns={"implied_price_usd": "price_13f", "weight_long_shares": "weight"})
    check["price_yfinance"] = close.reindex(check.index)
    check["deviation_pct"] = 100 * (check["price_yfinance"] / check["price_13f"] - 1)
    check["flag"] = (check["deviation_pct"].abs() > cfg.PRICE_CHECK_TOLERANCE_PCT) | check["price_yfinance"].isna()
    return check.sort_values("weight", ascending=False)


def main(refresh: bool = False):
    holdings = load_holdings()
    tickers = sorted(set(holdings["ticker"]) | set(cfg.EXTRA_TICKERS))
    px = load_prices(tickers, refresh)
    cfg.TABLES.mkdir(parents=True, exist_ok=True)

    # a) + b) history per ticker, tickers without data
    overview = history_overview(px)
    overview.to_csv(cfg.HISTORY_TABLE)
    empty = overview.index[overview["n_obs"] == 0].tolist()
    print(f"\nPrices: {px.shape[0]} days x {px.shape[1]} tickers, "
          f"{px.index.min():%Y-%m-%d} to {px.index.max():%Y-%m-%d}")
    print("\nShortest price histories:")
    print(overview.tail(8).to_string())
    print("\nTickers without data:", empty or "none")

    # c) price check on the report date
    check = report_date_check(px, holdings)
    check.to_csv(cfg.PRICE_CHECK_TABLE)
    print(f"\nPrice check on {cfg.REPORT_DATE} (yfinance vs 13F implied price):")
    print(check.round(2).to_string())
    flagged = check.index[check["flag"]].tolist()
    print(f"\nFlagged (> {cfg.PRICE_CHECK_TOLERANCE_PCT}% deviation or missing): {flagged or 'none'}")

    # Common start of the long book = earliest date with prices for every share position
    long_book = [t for t in holdings["ticker"] if t in px.columns and t not in empty]
    common_start = px[long_book].dropna().index.min()
    n_train = len(px.loc[common_start:cfg.REPORT_DATE, long_book].dropna())
    print(f"\nAll {len(long_book)} long-book tickers have prices from {common_start:%Y-%m-%d} "
          f"-> {n_train} trading days up to {cfg.REPORT_DATE} for estimation")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="force a fresh download")
    main(**vars(ap.parse_args()))
