"""Settings for the Situational Awareness LP (SALP) project.

Research question: "What if Situational Awareness had a risk department?"
Shared paths (ROOT, FIGURES, TABLES) live in config.py.
"""
from config import ROOT, TABLES

RAW = ROOT / "data" / "raw"

# 13F holdings (SEC Form 13F-HR, CIK 0002045724, period of report 30 Jun 2026)
HOLDINGS_FILE = RAW / "salp_13f_2026q2_holdings.csv"   # cleaned: value in USD, weights
REPORT_DATE = "2026-06-30"

# Test / simulation period: Q3 2026. Prices after TEST_END are not used anywhere.
TEST_START = "2026-07-01"
TEST_END = "2026-09-30"

# Price download (prices are not committed; recreate with `python src/salp_prices.py`)
PRICES_FILE = RAW / "salp_prices.csv"
PRICE_START = "2024-01-01"   # history before REPORT_DATE is needed to estimate the risk models
PRICE_END = None             # None = up to today

# Tickers outside the 13F long book
EXTRA_TICKERS = {
    # "IGV": "short proxy: iShares Expanded Tech-Software ETF (shorts are not reported in 13F)",
    # "SMH": "benchmark: VanEck Semiconductor ETF",
    # "QQQ": "benchmark: Invesco QQQ (Nasdaq-100)",
    # "000660.KS": "scenario long: SK Hynix, Korea-listed, not in 13F (named in the Q3 investor letter)",
    # "285A.T": "scenario long: Kioxia, Japan-listed, not in 13F (check ticker)",
}

# Positions dropped from the long book because their price history is too short.
# Their weights are tiny; the remaining weights are rescaled to sum to one.
EXCLUDE_FROM_LONG_BOOK = {
    "CBRS": "Cerebras, listed May 2026, weight 0.01%",
    "WYFI": "WhiteFiber, listed Aug 2025, weight 0.3%",
    "SHAZ": "SharonAI, prices from Feb 2026 only, weight 2.3%",
}

# Outputs (small tables, committed like the other results)
HISTORY_TABLE = TABLES / "salp_price_history.csv"
PRICE_CHECK_TABLE = TABLES / "salp_price_check_2026-06-30.csv"

# yfinance close on REPORT_DATE vs 13F implied price: flag deviations above this
PRICE_CHECK_TOLERANCE_PCT = 5.0
