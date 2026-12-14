"""SALP risk models: one-day-ahead VaR / ES / variance forecasts and their backtests.

The functions follow the course workbooks (Block 04, 05, 06) as closely as possible:

* HS250            rolling 250-day empirical quantile, ``shift(1)`` (Block 05)
* GARCH-N / -t     GARCH(1,1), zero mean, estimated with ``arch_model`` (Block 05),
                   variance path by the explicit recursion of Block 06
* GJR-GARCH-t      asymmetric extension (Block 04, concept slide)
* Q-L-ARCH(1)      ``quantreg('r ~ abs_lag1')`` (Block 05)
* CAViaR-SAV       own check-loss minimisation with ``minimize`` (Block 05)
* Backtests        Kupiec / Christoffersen LR tests, check loss (Block 06)
* Volatility       QLIKE and MSE against squared returns (Block 06)

Real-time rule
--------------
A forecast stored at date t uses returns up to and including t-1 only.
Parameters are re-estimated on refit dates only (see ``walk_forward``):

* ``refit_every=None``  estimate once on the training sample (up to the split date)
                        and keep the parameters fixed; the states (variance,
                        quantile, lagged |r|) are still updated every day.
* ``refit_every=k``     re-estimate every k trading days on all data before the
                        refit date (``window=None``, expanding) or on the last
                        ``window`` days (rolling).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.optimize import minimize
from scipy.special import xlogy
from scipy.stats import chi2, norm, t as student_t

from config import ROOT

PROCESSED = ROOT / "data" / "processed"
SPLIT_DATE = "2026-06-30"        # last training day (13F report date)
HS_WINDOW = 250


# ----------------------------------------------------------------------------- data
def load_portfolio_returns() -> pd.Series:
    """Daily simple return of the fixed-weight long book (decimal, not %)."""
    r = pd.read_csv(PROCESSED / "salp_portfolio_returns.csv", index_col=0, parse_dates=True)["portfolio"]
    return r.sort_index().rename("r")


# ----------------------------------------------------------------------------- distributions
def std_t_quantile(tau: float, nu: float) -> float:
    """Quantile of a Student-t scaled to unit variance (as used by arch's 't')."""
    return student_t.ppf(tau, nu) * np.sqrt((nu - 2) / nu)


def std_t_es(tau: float, nu: float) -> float:
    """Expected shortfall (mean below the tau-quantile) of the unit-variance Student-t."""
    q = student_t.ppf(tau, nu)
    es_standard_t = -(nu + q**2) / (nu - 1) * student_t.pdf(q, nu) / tau
    return es_standard_t * np.sqrt((nu - 2) / nu)


def normal_es(tau: float) -> float:
    return -norm.pdf(norm.ppf(tau)) / tau


# ----------------------------------------------------------------------------- GARCH family
GARCH_SPECS = {
    "GARCH-N": dict(o=0, dist="normal"),
    "GARCH-t": dict(o=0, dist="t"),
    "GJR-GARCH-t": dict(o=1, dist="t"),
}


def fit_garch(r_train: pd.Series, o: int = 0, dist: str = "normal") -> dict:
    """Zero-mean (GJR-)GARCH(1,1) by MLE with arch_model, returns in percent (Block 05)."""
    from arch import arch_model

    am = arch_model(100 * r_train, mean="Zero", vol="GARCH", p=1, o=o, q=1, dist=dist)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = am.fit(disp="off")
    p = res.params
    return {
        "omega": p["omega"], "alpha": p["alpha[1]"], "gamma": p.get("gamma[1]", 0.0),
        "beta": p["beta[1]"], "nu": p.get("nu", np.nan),
        "h0": float(np.var(100 * r_train.to_numpy())),   # initial variance from the fit sample only
        "loglik": res.loglikelihood, "converged": res.convergence_flag == 0,
    }


def garch_variance_path(params: dict, r: pd.Series) -> pd.Series:
    """One-step-ahead conditional variance h[t] (decimal^2), using r[t-1] and h[t-1] (Block 06 recursion)."""
    e = 100 * r.to_numpy()
    h = np.empty(len(e))
    h[0] = params["h0"]
    for i in range(1, len(e)):
        neg = 1.0 if e[i - 1] < 0 else 0.0
        h[i] = (params["omega"] + (params["alpha"] + params["gamma"] * neg) * e[i - 1] ** 2
                + params["beta"] * h[i - 1])
    return pd.Series(h / 1e4, index=r.index)


def garch_forecasts(params: dict, r: pd.Series, taus=(0.01, 0.05), dist: str = "normal") -> pd.DataFrame:
    """Variance, VaR and ES forecasts implied by a fitted GARCH model."""
    h = garch_variance_path(params, r)
    out = {"var": h}
    for tau in taus:
        if dist == "t":
            z, es = std_t_quantile(tau, params["nu"]), std_t_es(tau, params["nu"])
        else:
            z, es = norm.ppf(tau), normal_es(tau)
        out[f"VaR{tau}"] = z * np.sqrt(h)
        out[f"ES{tau}"] = es * np.sqrt(h)
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------- historical simulation
def hs_forecasts(r: pd.Series, taus=(0.01, 0.05), window: int = HS_WINDOW) -> pd.DataFrame:
    """HS250: quantile and ES of the previous `window` returns; shift(1) keeps it real-time."""
    lagged = r.shift(1)
    out = {"var": r.pow(2).shift(1).rolling(window).mean()}   # 250-day rolling variance benchmark (Block 06)
    for tau in taus:
        out[f"VaR{tau}"] = lagged.rolling(window).quantile(tau)
        out[f"ES{tau}"] = lagged.rolling(window).apply(
            lambda x, tau=tau: x[x <= np.quantile(x, tau)].mean(), raw=True)
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------- quantile models
def fit_qlarch(r_train: pd.Series, tau: float) -> pd.Series:
    """Q-L-ARCH(1): quantile regression of r[t] on |r[t-1]| (Block 05)."""
    d = pd.DataFrame({"r": r_train, "abs_lag1": r_train.shift(1).abs()}).dropna()
    return smf.quantreg("r ~ abs_lag1", d).fit(q=tau).params


def qlarch_path(params: pd.Series, r: pd.Series) -> pd.Series:
    return params["Intercept"] + params["abs_lag1"] * r.shift(1).abs()


def sav_path(params, returns: np.ndarray, q_start: float) -> np.ndarray:
    """CAViaR-SAV recursion q[t] = b0 + b1 q[t-1] + b2 |r[t-1]| (Block 05)."""
    b0, b1, b2 = params
    q = np.empty(len(returns))
    q[0] = q_start
    for i in range(1, len(q)):
        q[i] = b0 + b1 * q[i - 1] + b2 * abs(returns[i - 1])
    return q


def fit_caviar_sav(r_train: pd.Series, tau: float, burn: int = 100) -> dict:
    """Minimise the mean check loss after a burn-in, several starting values (Block 05)."""
    y = r_train.to_numpy()
    q_start = float(np.quantile(y[:burn], tau))   # training-only initialisation

    def objective(params):
        e = y[burn:] - sav_path(params, y, q_start)[burn:]
        return 1000 * np.mean(np.where(e < 0, (tau - 1) * e, tau * e))

    best = None
    for start in ([-.005, .75, -.2], [-.01, .5, -.4], [-.002, .9, -.1]):
        fit = minimize(objective, start, method="Nelder-Mead",
                       bounds=[(-.10, -1e-6), (.001, .995), (-3, 0)],
                       options={"maxiter": 3000, "xatol": 1e-8, "fatol": 1e-10})
        if best is None or fit.fun < best.fun:
            best = fit
    return {"params": best.x, "q_start": q_start, "loss": best.fun, "converged": bool(best.success)}


def caviar_forecast(fit: dict, r: pd.Series) -> pd.Series:
    return pd.Series(sav_path(fit["params"], r.to_numpy(), fit["q_start"]), index=r.index)


# ----------------------------------------------------------------------------- walk-forward engine
def _refit_dates(index: pd.DatetimeIndex, first: int, refit_every: int | None) -> list[int]:
    if refit_every is None:
        return [first]
    return list(range(first, len(index), refit_every))


def walk_forward(r: pd.Series, first_forecast: int, refit_every: int | None = None,
                 window: int | None = None, taus=(0.01, 0.05)) -> tuple[pd.DataFrame, pd.DataFrame]:
    """One-step-ahead forecasts for every day from position ``first_forecast`` on.

    On each refit date s, the models are estimated on r[s-window : s] (or r[:s] if
    window is None), i.e. strictly before the first day they forecast. Between refits the
    parameters stay fixed and the recursions are run over the whole sample up to the
    forecast day, so every forecast at t uses r[..t-1] only.

    Returns (forecasts, parameter log). ``forecasts`` has MultiIndex columns (model, quantity)
    with quantities var, VaR<tau>, ES<tau>.
    """
    idx = r.index
    refits = _refit_dates(idx, first_forecast, refit_every)
    blocks, log = [], []
    hs = hs_forecasts(r, taus)
    for k, s in enumerate(refits):
        e = refits[k + 1] if k + 1 < len(refits) else len(idx)
        lo = 0 if window is None else max(0, s - window)
        fit_sample = r.iloc[lo:s]
        path_sample = r.iloc[lo:e]          # recursion starts where the fit sample starts
        block = {("HS250", c): hs[c].iloc[s:e] for c in hs.columns}
        for name, spec in GARCH_SPECS.items():
            p = fit_garch(fit_sample, **spec)
            f = garch_forecasts(p, path_sample, taus, spec["dist"]).iloc[s - lo:]
            block.update({(name, c): f[c] for c in f.columns})
            log.append({"refit": idx[s], "model": name, "n_fit": len(fit_sample),
                        **{k2: p[k2] for k2 in ("omega", "alpha", "gamma", "beta", "nu", "converged")}})
        for tau in taus:
            qp = fit_qlarch(fit_sample, tau)
            block[("Q-L-ARCH(1)", f"VaR{tau}")] = qlarch_path(qp, path_sample).iloc[s - lo:]
            log.append({"refit": idx[s], "model": f"Q-L-ARCH(1) tau={tau}", "n_fit": len(fit_sample),
                        "b0": qp["Intercept"], "b1": qp["abs_lag1"]})
            cv = fit_caviar_sav(fit_sample, tau)
            block[("CAViaR-SAV", f"VaR{tau}")] = caviar_forecast(cv, path_sample).iloc[s - lo:]
            log.append({"refit": idx[s], "model": f"CAViaR-SAV tau={tau}", "n_fit": len(fit_sample),
                        "b0": cv["params"][0], "b1": cv["params"][1], "b2": cv["params"][2],
                        "converged": cv["converged"]})
        blocks.append(pd.DataFrame(block))
    out = pd.concat(blocks).sort_index(axis=1)
    out.columns = pd.MultiIndex.from_tuples(out.columns, names=["model", "quantity"])
    return out, pd.DataFrame(log)


# ----------------------------------------------------------------------------- backtests (Block 06)
def bernoulli_loglik(successes, trials, p):
    return xlogy(successes, p) + xlogy(trials - successes, 1 - p)


def var_backtests(indicators, level: float = 0.05) -> dict:
    """Kupiec (UC), Christoffersen independence (IND) and conditional coverage (CC)."""
    hit = np.asarray(indicators, dtype=int)
    n, n1 = len(hit), hit.sum()
    p_hat = n1 / n
    lr_uc = 2 * (bernoulli_loglik(n1, n, p_hat) - bernoulli_loglik(n1, n, level))

    prev, now = hit[:-1], hit[1:]
    n00 = np.sum((prev == 0) & (now == 0)); n01 = np.sum((prev == 0) & (now == 1))
    n10 = np.sum((prev == 1) & (now == 0)); n11 = np.sum((prev == 1) & (now == 1))
    p01 = n01 / (n00 + n01) if n00 + n01 else np.nan
    p11 = n11 / (n10 + n11) if n10 + n11 else np.nan
    p_pool = (n01 + n11) / (n - 1)
    ll_independent = bernoulli_loglik(n01 + n11, n - 1, p_pool)
    ll_markov = (bernoulli_loglik(n01, n00 + n01, p01) + bernoulli_loglik(n11, n10 + n11, p11))
    lr_ind = max(0.0, 2 * (ll_markov - ll_independent)) if n10 + n11 else 0.0
    lr_cc = lr_uc + lr_ind
    return {"days": n, "violations": int(n1), "expected": n * level, "hit rate": p_hat,
            "LR_uc": lr_uc, "UC p-value": chi2.sf(lr_uc, 1),
            "LR_ind": lr_ind, "IND p-value": chi2.sf(lr_ind, 1),
            "LR_cc": lr_cc, "CC p-value": chi2.sf(lr_cc, 2),
            "P(hit | prior hit)": p11}


def check_loss(actual, forecast, level: float = 0.05):
    u = np.asarray(actual) - np.asarray(forecast)
    return np.where(u < 0, (level - 1) * u, level * u)


def var_scorecard(r: pd.Series, fc: pd.DataFrame, tau: float, start=None, end=None) -> pd.DataFrame:
    """Backtests + mean check loss (pp) + ES ratio for every model that has VaR<tau>."""
    rows = {}
    for model in fc.columns.get_level_values(0).unique():
        col = (model, f"VaR{tau}")
        if col not in fc.columns:
            continue
        d = pd.DataFrame({"r": r, "q": fc[col]}).loc[start:end].dropna()
        hit = d["r"] < d["q"]
        row = var_backtests(hit, tau)
        row["mean check loss (pp)"] = 100 * check_loss(d["r"], d["q"], tau).mean()
        row["mean VaR (%)"] = 100 * d["q"].mean()
        es_col = (model, f"ES{tau}")
        if es_col in fc.columns and hit.any():
            es = fc[es_col].reindex(d.index)
            # ratio of realised loss to predicted ES on violation days; about 1 if ES is right
            row["ES ratio on hits"] = (d["r"][hit] / es[hit]).mean()
        rows[model] = row
    return pd.DataFrame(rows).T


def vol_scorecard(r: pd.Series, fc: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """QLIKE and MSE of variance forecasts against the squared return proxy (Block 06)."""
    rows = {}
    for model in fc.columns.get_level_values(0).unique():
        if (model, "var") not in fc.columns:
            continue
        d = pd.DataFrame({"r2": r**2, "h": fc[(model, "var")]}).loc[start:end].dropna()
        rows[model] = {"days": len(d),
                       "MSE (pp^4)": 1e8 * np.mean((d["r2"] - d["h"]) ** 2),
                       "QLIKE": np.mean(np.log(d["h"]) + d["r2"] / d["h"]),
                       "mean forecast vol (% p.a.)": 100 * np.sqrt(252 * d["h"].mean()),
                       "realised vol (% p.a.)": 100 * np.sqrt(252 * d["r2"].mean())}
    return pd.DataFrame(rows).T.sort_values("QLIKE")
