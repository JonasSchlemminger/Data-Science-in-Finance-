"""Plot the price series of the SALP 13F book (run src/salp_prices.py first).

Usage:
    python src/salp_plot_prices.py          # save figures to results/figures/
    python src/salp_plot_prices.py --show   # also open them in a window
    python src/salp_plot_prices.py --raw    # line chart with actual prices instead of index

Writes
    results/figures/salp_prices_lines.png     one line per long-book stock, indexed to 100 (--raw: _raw.png)
    results/figures/salp_prices_all.png       one small panel per ticker (adjusted close)
    results/figures/salp_prices_indexed.png   top 5 positions vs SMH and IGV in 2026, 30 Jun 2026 = 100
"""
from __future__ import annotations

import argparse
import sys

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

import salp_config as cfg
from config import FIGURES

# Categorical palette in fixed order (validated for colour-vision deficiency)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
REPORT = pd.Timestamp(cfg.REPORT_DATE)
JULY = (pd.Timestamp("2026-07-01"), pd.Timestamp("2026-07-31"))
INDEXED_START = "2026-01-01"   # zoom on the run-up and the collapse


def load():
    if not cfg.PRICES_FILE.exists():
        sys.exit("No price file found. Run `python src/salp_prices.py` first.")
    px = pd.read_csv(cfg.PRICES_FILE, index_col=0, parse_dates=True)
    h = pd.read_csv(cfg.HOLDINGS_FILE)
    weights = h[h["option_type"] == "shares"].set_index("ticker")["weight_long_shares"]
    return px, weights


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7)
    ax.grid(axis="y", color=GRID, lw=0.6)


def mark_events(ax):
    """Shade July 2026 (the collapse) and mark the 13F report date."""
    ax.axvspan(*JULY, color="#ec4647", alpha=0.10, lw=0)
    ax.axvline(REPORT, color=MUTED, lw=0.8, ls="--")


def plot_all(px, weights):
    """Small multiples: one panel per ticker, ordered by portfolio weight, own y-axis."""
    long_book = [t for t in weights.sort_values(ascending=False).index if t in px.columns]
    extras = [t for t in cfg.EXTRA_TICKERS if t in px.columns]
    tickers = long_book + extras
    ncols = 5
    nrows = int(np.ceil(len(tickers) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(15, 2.3 * nrows), sharex=True)
    for ax, t in zip(axes.flat, tickers):
        s = px[t].dropna()
        if t in weights.index:
            label = f"{t}  ({100 * weights[t]:.1f}%)"
            if t in cfg.EXCLUDE_FROM_LONG_BOOK:
                label += "  excluded"
        else:
            label = f"{t}  ({cfg.EXTRA_TICKERS[t].split(':')[0]})"
        if s.empty:
            ax.text(0.5, 0.5, "no data", transform=ax.transAxes, ha="center", color=MUTED)
        else:
            ax.plot(s.index, s, color=SERIES[0], lw=1.2)
            mark_events(ax)
        ax.set_title(label, loc="left", fontsize=9, color=INK)
        style(ax)
    for ax in list(axes.flat)[len(tickers):]:
        ax.set_visible(False)
    for ax in axes[-1]:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.tick_params(axis="x", rotation=30)
    fig.suptitle("Adjusted daily close per ticker (USD, local currency for .KS/.T). "
                 "Weights = share of the 13F share book on 30 Jun 2026. "
                 "Dashed line: 13F report date; shaded: July 2026",
                 x=0.01, ha="left", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


def plot_indexed(px, weights):
    """Top 5 positions vs semiconductor ETF and short proxy, indexed to 100 on the report date."""
    top5 = [t for t in weights.sort_values(ascending=False).index if t in px.columns][:5]
    tickers = top5 + [t for t in ["SMH", "IGV"] if t in px.columns]
    sub = px[tickers].loc[INDEXED_START:].loc[:, lambda d: d.notna().any()]
    base = sub.loc[:REPORT].ffill().iloc[-1]
    idx = 100 * sub / base

    fig, ax = plt.subplots(figsize=(11, 5.5))
    mark_events(ax)
    ax.axhline(100, color=MUTED, lw=0.6)
    for i, t in enumerate(idx.columns):
        s = idx[t].dropna()
        lw = 2.0 if t in top5 else 1.6
        ls = "-" if t in top5 else "--"
        name = f"{t} ({100 * weights[t]:.0f}%)" if t in weights.index else \
            {"SMH": "SMH (semis ETF)", "IGV": "IGV (short proxy)"}[t]
        ax.plot(s.index, s, color=SERIES[i], lw=lw, ls=ls, label=name)
    ax.set_yscale("log")
    ticks = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 200, 300, 400, 500, 700, 1000]
    lo, hi = np.nanmin(idx.to_numpy()), np.nanmax(idx.to_numpy())
    ax.yaxis.set_major_locator(mticker.FixedLocator([v for v in ticks if lo <= v <= hi] + [100]))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_locator(mticker.NullLocator())
    # Direct labels at line ends, nudged apart so they do not overlap (log space)
    ends = idx.ffill().iloc[-1].dropna().sort_values()
    pos, min_gap = [], 0.035
    for v in np.log10(ends.to_numpy()):
        pos.append(max(v, pos[-1] + min_gap) if pos else v)
    for t, y in zip(ends.index, pos):
        ax.annotate(t, (idx.index[-1], 10 ** y), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=INK, annotation_clip=False)
    ax.set_ylabel("Index, 30 Jun 2026 = 100 (log scale)", color=INK)
    ax.set_title("Largest 13F positions vs semiconductor ETF and short proxy, 2026",
                 loc="left", fontsize=12, color=INK)
    ax.text(REPORT, ax.get_ylim()[1], " 13F report date", color=MUTED, fontsize=8, va="top")
    ax.text(JULY[0], ax.get_ylim()[0], " July 2026", color=MUTED, fontsize=8, va="bottom")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    style(ax)
    ax.tick_params(labelsize=9)
    fig.tight_layout()
    return fig


def plot_lines(px, weights, raw: bool = False, n_highlight: int = 7):
    """One line per long-book stock in a single chart.

    Default: indexed to 100 on the common start date (all lines comparable).
    raw=True: adjusted prices in USD on a log axis.
    The n_highlight largest positions get a colour and a label; the rest are thin grey lines.
    """
    book = weights.drop([t for t in cfg.EXCLUDE_FROM_LONG_BOOK if t in weights.index])
    book = book[[t for t in book.index if t in px.columns]].sort_values(ascending=False)
    sub = px[book.index].dropna()                       # common sample: all stocks have prices
    data = sub if raw else 100 * sub / sub.iloc[0]
    highlight = list(book.index[:n_highlight])

    fig, ax = plt.subplots(figsize=(12, 6.5))
    mark_events(ax)
    for t in book.index[::-1]:                           # grey first, coloured lines on top
        if t in highlight:
            continue
        ax.plot(data.index, data[t], color="#b3b3b3", lw=0.8)
    for i, t in enumerate(highlight):
        ax.plot(data.index, data[t], color=SERIES[i], lw=1.8,
                label=f"{t} ({100 * book[t] / book.sum():.0f}%)")
    # labels at line ends for the coloured series, nudged apart (log space)
    ends = data[highlight].iloc[-1].sort_values()
    pos, min_gap = [], 0.03
    for v in np.log10(ends.to_numpy()):
        pos.append(max(v, pos[-1] + min_gap) if pos else v)
    for t, y in zip(ends.index, pos):
        ax.annotate(t, (data.index[-1], 10 ** y), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=INK, annotation_clip=False)

    ax.set_yscale("log")
    if not raw:
        ticks = [20, 30, 40, 50, 60, 70, 80, 100, 125, 150, 200, 300, 400, 500, 700, 1000]
        lo, hi = np.nanmin(data.to_numpy()), np.nanmax(data.to_numpy())
        ax.yaxis.set_major_locator(mticker.FixedLocator([v for v in ticks if lo <= v <= hi] + [100]))
        ax.yaxis.set_minor_locator(mticker.NullLocator())
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
    if raw:
        ax.set_ylabel("Adjusted close (USD, log scale)", color=INK)
        title = "Price per stock in the 13F long book"
    else:
        ax.axhline(100, color=MUTED, lw=0.6)
        ax.set_ylabel(f"Index, {data.index[0]:%d %b %Y} = 100 (log scale)", color=INK)
        title = "Price development per stock in the 13F long book"
    ax.set_title(f"{title} ({len(book)} positions; coloured = {n_highlight} largest, grey = rest)",
                 loc="left", fontsize=11, color=INK)
    ax.text(REPORT, 1.0, " 13F report date", color=MUTED, fontsize=8, va="top",
            transform=ax.get_xaxis_transform())
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=7)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    style(ax)
    ax.tick_params(labelsize=9)
    fig.tight_layout()
    return fig


def main(show: bool = False, raw: bool = False):
    px, weights = load()
    FIGURES.mkdir(parents=True, exist_ok=True)
    lines_name = "salp_prices_lines_raw.png" if raw else "salp_prices_lines.png"
    for name, fig in [("salp_prices_all.png", plot_all(px, weights)),
                      ("salp_prices_indexed.png", plot_indexed(px, weights)),
                      (lines_name, plot_lines(px, weights, raw))]:
        out = FIGURES / name
        fig.savefig(out, dpi=150)
        print(f"saved {out.relative_to(cfg.ROOT)}")
    if show:
        plt.show()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true", help="open the figures in a window")
    ap.add_argument("--raw", action="store_true",
                    help="line chart with actual prices (log axis) instead of indexed to 100")
    main(**vars(ap.parse_args()))
