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
import time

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

    # Retry tickers that failed (e.g. yfinance cache error 'database is locked'), one at a time
    failed = [t for t in tickers if t not in px.columns or px[t].isna().all()]
    for t in failed:
        for attempt in range(3):
            time.sleep(1 + attempt)
            one = yf.download(t, start=cfg.PRICE_START, end=cfg.PRICE_END,
                              auto_adjust=True, progress=False, threads=False)
            if not one.empty:
                s = one["Close"]
                s = s.iloc[:, 0] if isinstance(s, pd.DataFrame) else s
                s.index = pd.to_datetime(s.index).tz_localize(None)
                px[t] = s
                print(f"Retry OK: {t}")
                break
        else:
            print(f"Retry failed: {t} (check the ticker on finance.yahoo.com)")
    return px.sort_index()[sorted(px.columns)]


def load_prices(tickers: list[str], refresh: bool = False) -> pd.DataFrame:
    """Return cached prices; download if missing, incomplete or refresh=True."""
    if cfg.PRICES_FILE.exists() and not refresh:
        px = pd.read_csv(cfg.PRICES_FILE, index_col=0, parse_dates=True)
        complete = [t for t in px.columns if px[t].notna().any()]
        if set(tickers) <= set(complete):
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

    # Adjusted prices are rescaled after later stock splits. A ratio close to a whole number
    # (e.g. exactly 8.00) points to a split, which does not affect returns.
    ratio = check["price_13f"] / check["price_yfinance"]
    inv = 1 / ratio
    split = ((ratio.round() >= 2) & ((ratio / ratio.round() - 1).abs() < 0.01)) | \
            ((inv.round() >= 2) & ((inv / inv.round() - 1).abs() < 0.01))
    check["split_factor"] = ratio.where(split).round(2)

    big_gap = check["deviation_pct"].abs() > cfg.PRICE_CHECK_TOLERANCE_PCT
    check["status"] = "ok"
    check.loc[big_gap & split, "status"] = "split (returns ok)"
    check.loc[big_gap & ~split, "status"] = "CHECK MANUALLY"
    check.loc[check["price_yfinance"].isna(), "status"] = "NO DATA"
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
    for status in ["split (returns ok)", "CHECK MANUALLY", "NO DATA"]:
        tickers_with = check.index[check["status"] == status].tolist()
        if tickers_with:
            print(f"{status}: {tickers_with}")

    # Long book used for the analysis: drop excluded and empty tickers, rescale weights
    excluded = [t for t in cfg.EXCLUDE_FROM_LONG_BOOK if t in holdings["ticker"].values]
    long_book = holdings[~holdings["ticker"].isin(excluded + empty)]
    dropped_weight = 1 - long_book["weight_long_shares"].sum()
    print(f"\nExcluded from long book: {excluded + empty} "
          f"({100 * dropped_weight:.2f}% of the share book; remaining weights rescaled)")

    tickers_lb = long_book["ticker"].tolist()
    common_start = px[tickers_lb].dropna().index.min()
    latest_starter = overview.loc[tickers_lb, "first_date"].idxmax()
    n_train = len(px.loc[common_start:cfg.REPORT_DATE, tickers_lb].dropna())
    print(f"All {len(tickers_lb)} remaining long-book tickers have prices from "
          f"{common_start:%Y-%m-%d} (set by {latest_starter})")
    print(f"-> {n_train} trading days up to {cfg.REPORT_DATE} for estimation "
          f"({'enough' if n_train >= 250 else 'NOT enough'} for HS250)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="force a fresh download")
    main(**vars(ap.parse_args()))
