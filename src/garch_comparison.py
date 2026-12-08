"""First pass: compare GARCH dynamics of the dot-com and the AI boom.

For every series in each era we fit
    AR(1)-GARCH(1,1)     with Student-t innovations
    AR(1)-GJR-GARCH(1,1) with Student-t innovations (leverage effect, gamma)
on two windows:
    boom : boom start -> peak (dot-com) or boom start -> today (AI)
    full : the whole era sample (dot-com incl. the 2000-2002 crash)

Outputs
    results/tables/garch_params.csv        parameter table (one row per era/window/series/model)
    results/figures/conditional_vol.png    annualised conditional vol in "trading days since boom start"

Usage
    python src/data.py                 # once, downloads prices
    python src/garch_comparison.py
    python src/garch_comparison.py --synthetic   # pipeline test on simulated data, no internet needed
"""
from __future__ import annotations

import argparse
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from arch import arch_model

from config import FIGURES, PERIODS, TABLES, BENCHMARKS
from data import load_prices, log_returns

warnings.filterwarnings("ignore", category=RuntimeWarning)

# Plot colours: one fixed colour per era
ERA_COLOR = {"dotcom": "#257de0", "ai": "#f47230"}
ERA_LABEL = {"dotcom": "Dot-com (boom start: Netscape IPO, Aug 1995)",
             "ai": "AI (boom start: ChatGPT, Nov 2022)"}
# Flagship stock per era for the second panel
FLAGSHIP = {"dotcom": "CSCO", "ai": "NVDA"}


def fit(r: pd.Series, gjr: bool):
    model = arch_model(r, mean="AR", lags=1, vol="GARCH", p=1, o=1 if gjr else 0, q=1, dist="t")
    return model.fit(disp="off", options={"maxiter": 1000})


def summarise(res, era, window, ticker, model_name) -> dict:
    p = res.params
    alpha, beta = p.get("alpha[1]", np.nan), p.get("beta[1]", np.nan)
    gamma = p.get("gamma[1]", 0.0)
    persistence = alpha + beta + gamma / 2  # symmetric-t approximation
    half_life = np.log(0.5) / np.log(persistence) if 0 < persistence < 1 else np.inf
    uncond_var = p["omega"] / (1 - persistence) if persistence < 1 else np.nan
    return {
        "era": era, "window": window, "ticker": ticker, "model": model_name,
        "start": res.resid.index.min().date(), "end": res.resid.index.max().date(), "n_obs": res.nobs,
        "mu": p.get("Const"), "phi_ar1": p.iloc[1],  # AR(1) coefficient
        "omega": p["omega"], "alpha": alpha, "gamma": gamma if "gamma[1]" in p else np.nan, "beta": beta,
        "nu": p.get("nu"), "persistence": persistence, "half_life_days": half_life,
        "uncond_vol_ann_pct": np.sqrt(uncond_var * 252) if uncond_var == uncond_var else np.nan,
        "tstat_gamma": res.tvalues.get("gamma[1]", np.nan),
        "loglik": res.loglikelihood, "aic": res.aic, "bic": res.bic,
    }


def era_windows(era: str, idx: pd.DatetimeIndex) -> dict[str, tuple]:
    cfg = PERIODS[era]
    end = cfg["end"] or idx.max()
    boom_end = cfg["peak"] or end
    return {"boom": (cfg["boom_start"], boom_end), "full": (cfg["start"], end)}


def synthetic_prices(seed: int = 0) -> pd.DataFrame:
    """Simulated GJR-GARCH prices with the real tickers/dates, only to test the pipeline."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("1995-01-01", pd.Timestamp.today().normalize())
    out = {}
    tickers = sorted({t for c in PERIODS.values() for t in c["tickers"]} | set(BENCHMARKS))
    for t in tickers:
        sim = arch_model(None, mean="Zero", vol="GARCH", p=1, o=1, q=1, dist="t")
        params = [0.03, 0.05, 0.08, 0.9, 6.0]
        r = sim.simulate(params, len(idx), burn=500)["data"].to_numpy() + 0.05
        out[t] = 100 * np.exp(np.cumsum(r) / 100)
    return pd.DataFrame(out, index=idx)


def main(synthetic: bool = False):
    prices = synthetic_prices() if synthetic else load_prices()
    rows, cond_vol = [], {}

    for era, cfg in PERIODS.items():
        series = cfg["tickers"] + BENCHMARKS
        for window, (start, end) in era_windows(era, prices.index).items():
            for t in series:
                r = log_returns(prices[t].loc[start:end].dropna())
                if len(r) < 250:
                    print(f"skip {era}/{window}/{t}: only {len(r)} obs")
                    continue
                for name, gjr in [("GARCH", False), ("GJR-GARCH", True)]:
                    res = fit(r, gjr)
                    rows.append(summarise(res, era, window, t, name))
                    if window == "full" and gjr:
                        cond_vol[(era, t)] = res.conditional_volatility * np.sqrt(252)
                print(f"fitted {era:6s} {window:4s} {t}")

    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(rows)
    name = "garch_params_SIMULATED.csv" if synthetic else "garch_params.csv"
    table.to_csv(TABLES / name, index=False, float_format="%.5f")

    cols = ["era", "window", "ticker", "model", "alpha", "gamma", "beta", "persistence",
            "half_life_days", "uncond_vol_ann_pct", "nu", "bic"]
    with pd.option_context("display.width", 200, "display.max_rows", 200, "display.precision", 3):
        print(table.loc[table.model == "GJR-GARCH", cols].to_string(index=False))

    plot_conditional_vol(cond_vol, synthetic)


def plot_conditional_vol(cond_vol: dict, synthetic: bool):
    """Annualised GJR-GARCH conditional vol, aligned on trading days since boom start."""
    panels = [("^NDX", "^NDX", "Nasdaq-100"), (FLAGSHIP["dotcom"], FLAGSHIP["ai"], "Flagship stock (CSCO vs NVDA)")]
    fig, axes = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, sharey=True)
    for ax, (t_dot, t_ai, title) in zip(axes, panels):
        for era, t in [("dotcom", t_dot), ("ai", t_ai)]:
            vol = cond_vol.get((era, t))
            if vol is None:
                continue
            start = pd.Timestamp(PERIODS[era]["boom_start"])
            days = np.arange(len(vol)) - vol.index.searchsorted(start)
            ax.plot(days, vol.to_numpy(), color=ERA_COLOR[era], lw=1.2,
                    label=f"{ERA_LABEL[era]}: {t}")
        # Mark the dot-com peak in event time
        dot = cond_vol.get(("dotcom", t_dot))
        if dot is not None:
            peak = dot.index.searchsorted(pd.Timestamp(PERIODS["dotcom"]["peak"])) - \
                dot.index.searchsorted(pd.Timestamp(PERIODS["dotcom"]["boom_start"]))
            ax.axvline(peak, color="#666666", lw=1, ls="--")
            ax.text(peak, ax.get_ylim()[1] * 0.95, " Nasdaq peak, Mar 2000", color="#666666",
                    va="top", fontsize=9)
        ax.axvline(0, color="#191919", lw=0.8)
        ax.set_title(title, loc="left", fontsize=11, color="#191919")
        ax.set_ylabel("Conditional vol, % p.a.")
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=9, loc="upper left")
    axes[-1].set_xlabel("Trading days since boom start")
    suptitle = "AR(1)-GJR-GARCH(1,1)-t conditional volatility: dot-com vs AI boom"
    if synthetic:
        suptitle = "SIMULATED DATA (pipeline test): " + suptitle
    fig.suptitle(suptitle, x=0.01, ha="left", fontsize=12, color="#191919")
    fig.tight_layout()
    out = FIGURES / ("conditional_vol_SIMULATED.png" if synthetic else "conditional_vol.png")
    fig.savefig(out, dpi=150)
    print(f"saved {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true", help="run on simulated data (no download)")
    main(**vars(ap.parse_args()))
