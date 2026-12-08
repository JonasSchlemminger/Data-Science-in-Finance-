"""Shared settings: tickers, sample periods and paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_PRICES = ROOT / "data" / "raw" / "prices.csv"
FIGURES = ROOT / "results" / "figures"
TABLES = ROOT / "results" / "tables"

# Dot-com era: big tech names that survived (note survivorship bias in the paper)
DOTCOM_TICKERS = ["CSCO", "INTC", "ORCL", "MSFT", "QCOM"]
# AI era: the "AI trade" leaders plus the semiconductor ETF
AI_TICKERS = ["NVDA", "AMD", "AVGO", "MSFT", "SMH"]
# Benchmarks used in both eras
BENCHMARKS = ["^NDX", "^GSPC"]  # Nasdaq-100, S&P 500

ALL_TICKERS = sorted(set(DOTCOM_TICKERS + AI_TICKERS + BENCHMARKS))

# Sample periods (inclusive). Boom start dates are used to align both eras in "event time".
PERIODS = {
    "dotcom": {
        "start": "1995-01-01",
        "end": "2002-12-31",
        "boom_start": "1995-08-09",  # Netscape IPO, conventional start of the mania
        "peak": "2000-03-10",        # Nasdaq Composite peak
        "tickers": DOTCOM_TICKERS,
    },
    "ai": {
        "start": "2020-01-01",
        "end": None,                 # None = up to today
        "boom_start": "2022-11-30",  # ChatGPT release
        "peak": None,                # unknown, which is the whole point
        "tickers": AI_TICKERS,
    },
}
