"""SALP: download benchmark series for beta, Sharpe ratio and the later ML features.

Needs internet (Yahoo Finance); run it on your own machine, not in a sandbox.

Usage:
    python src/salp_benchmarks.py

Writes
    data/processed/salp_benchmark_prices.csv   adjusted daily closes / index levels (committed,
                                               small, so the notebooks run without internet)

Series
    QQQ    Invesco QQQ (Nasdaq-100), broad tech benchmark
    SMH    VanEck Semiconductor ETF, sector benchmark (SNDK, MU, TSM are semis)
    AIQ    Global X Artificial Intelligence & Technology ETF, broad AI benchmark portfolio
    IGV    iShares Expanded Tech-Software ETF, proxy for the fund's shorts
    ^VIX   CBOE volatility index (S&P 500)
    ^VXN   CBOE Nasdaq-100 volatility index
    ^IRX   13-week T-bill yield in percent (risk-free rate)
"""
from __future__ import annotations

import salp_config as cfg
from salp_prices import download_prices

BENCHMARKS = ["QQQ", "SMH", "AIQ", "IGV", "^VIX", "^VXN", "^IRX"]
OUT = cfg.ROOT / "data" / "processed" / "salp_benchmark_prices.csv"


def main() -> None:
    px = download_prices(BENCHMARKS)
    missing = [t for t in BENCHMARKS if t not in px.columns or px[t].isna().all()]
    if missing:
        print(f"WARNING: no data for {missing}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    px.to_csv(OUT)
    print(f"Wrote {OUT.relative_to(cfg.ROOT)}: {px.shape[0]} days x {px.shape[1]} series, "
          f"{px.index.min():%d %b %Y} to {px.index.max():%d %b %Y}")


if __name__ == "__main__":
    main()
