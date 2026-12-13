# Alternative topic: "What if Situational Awareness had a risk department?"

Status: idea / data preparation. The main project (dot-com vs AI boom) is unaffected.

## Question

Situational Awareness LP (Leopold Aschenbrenner's AI-focused hedge fund) lost about 67% (net) in July 2026 and sold most of its listed book to Citadel. Its Q3 investor letter calls July a failure in how the fund was built and announces a Chief Risk Officer. We ask: **what would the course's risk models (HS, GARCH, CAViaR) have shown on 1 July 2026, and would simple risk rules built on them (VaR limit, volatility targeting) have limited the July loss?**

## Data

| What | Source | File |
|---|---|---|
| Holdings on 30 Jun 2026 | SEC Form 13F-HR, CIK 0002045724 | `data/raw/salp_13f_2026q2_original.xlsx` (export), `data/raw/salp_13f_2026q2_holdings.csv` (cleaned, committed) |
| Daily prices | Yahoo Finance (`yfinance`) | `data/raw/salp_prices.csv` (not committed, `python src/salp_prices.py`) |

The Q2 filing totals USD 20.24bn, 99.6% in shares (23 positions, 3 small option rows). Sandisk (28%) and Micron (28%) are 56% of the share book.

**Data checks (first run):** SNDK's Yahoo price is the 13F price divided by exactly 8, consistent with a stock split after 30 Jun 2026 (adjusted prices, returns unaffected; to verify). APLD deviates by +22% from the 13F implied price (check manually; weight 2.3%). CBRS (listed May 2026, 0.01%) and WYFI (listed Aug 2025, 0.3%) are excluded from the long book so that the estimation sample starts in late March 2025 (set by CRWV) instead of May 2026.

**Not in the 13F:** short positions, non-US listings (SK Hynix, Kioxia named in the letter), private stakes (Anthropic), swaps, leverage. Shorts are proxied with `IGV`; leverage is a scenario (1.6x long / 1.0x short per the letter).

## Plan

1. ~~Holdings from 13F~~ (done)
2. ~~Tickers~~ (in the 13F export)
3. Prices and checks: `python src/salp_prices.py`, plots: `python src/salp_plot_prices.py` (writes `results/figures/salp_prices_*.png`)
4. Portfolio returns with 30 Jun weights on past prices; estimate HS250, GARCH-N/t, CAViaR (training data up to 30 Jun 2026)
5. Simulate 1 Jul to 30 Sep 2026 day by day: fixed leverage vs VaR limit / volatility targeting (rules calibrated on training data only)
6. Validate against the reported -67% (July), backtest (Kupiec, Christoffersen, quantile loss)
