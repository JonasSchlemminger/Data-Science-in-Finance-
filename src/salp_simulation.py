"""SALP step 4: simulate risk rules built on the one-day-ahead forecasts.

Rules (exposure L[t] is set before day t with information up to t-1):

* fixed        L[t] = L0
* vol target   L[t] = min(L_max, sigma_target / sigma_hat[t])
* VaR limit    L[t] = min(L_max, limit / |VaR_hat[t]|)   (the 5% VaR of the levered book <= limit)

Calibration uses the training sample only (up to 30 Jun 2026):
* sigma_target = L0 x daily SD of the unlevered book in the training sample, i.e. the target is
  the risk the fund ran on average before July at its normal leverage;
* limit = L0 x |empirical 5% quantile of the training returns|, i.e. the limit binds as soon as
  the forecast 5% loss exceeds what was normal before July.
With L_max = L0 the rules can only *cut* risk, never add leverage (the main design).

Daily strategy return (Block 01 simple returns, financing at the risk-free rate):
    r_s[t] = L[t] r[t] - (L[t] - 1) rf[t] - cost x |L[t] - L[t-1]|
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def calibrate(r_train: pd.Series, L0: float) -> dict:
    return {"sigma_target": L0 * r_train.std(), "var_limit": L0 * abs(r_train.quantile(0.05))}


def exposure_fixed(index, L0: float) -> pd.Series:
    return pd.Series(L0, index=index)


def exposure_vol_target(var_forecast: pd.Series, sigma_target: float, L_max: float) -> pd.Series:
    return np.minimum(L_max, sigma_target / np.sqrt(var_forecast))


def exposure_var_limit(var_quantile: pd.Series, limit: float, L_max: float) -> pd.Series:
    return np.minimum(L_max, limit / var_quantile.abs())


def run_strategy(r: pd.Series, L: pd.Series, rf_daily: float | pd.Series = 0.0,
                 cost: float = 0.0, L_start: float | None = None) -> pd.DataFrame:
    """Daily P&L of a levered book. ``L_start`` is the exposure held before the first day."""
    L = L.reindex(r.index)
    prev = L.shift(1)
    prev.iloc[0] = L.iloc[0] if L_start is None else L_start
    turnover = (L - prev).abs()
    rf = rf_daily if np.isscalar(rf_daily) else rf_daily.reindex(r.index)
    ret = L * r - (L - 1) * rf - cost * turnover
    return pd.DataFrame({"L": L, "ret": ret, "turnover": turnover, "nav": (1 + ret).cumprod()})


def max_drawdown(nav: pd.Series) -> float:
    path = pd.concat([pd.Series([1.0]), nav.reset_index(drop=True)])
    return float((path / path.cummax() - 1).min())


def summarize(sim: pd.DataFrame, rf_daily: float = 0.0) -> dict:
    ret = sim["ret"]
    jul = ret.loc["2026-07"]
    return {
        "total return (%)": 100 * (sim["nav"].iloc[-1] - 1),
        "July return (%)": 100 * ((1 + jul).prod() - 1) if len(jul) else np.nan,
        "vol (% p.a.)": 100 * np.sqrt(252) * ret.std(),
        "Sharpe": np.sqrt(252) * (ret.mean() - rf_daily) / ret.std(),
        "max drawdown (%)": 100 * max_drawdown(sim["nav"]),
        "worst day (%)": 100 * ret.min(),
        "mean exposure": sim["L"].mean(),
        "min exposure": sim["L"].min(),
        "exposure on 1 Jul": sim["L"].iloc[0],
        "turnover (sum |dL|)": sim["turnover"].sum(),
    }
