"""SALP risk models: one-day-ahead VaR / ES / variance forecasts and their backtests.

The functions follow the course workbooks (Block 04, 05, 06) as closely as possible:

* HS250            rolling 250-day empirical quantile, ``shift(1)`` (Block 05)
* GARCH-N / -t     GARCH(1,1), zero mean, estimated with ``arch_model`` (Block 05),
                   variance path by the explicit recursion of Block 06
* GJR-GARCH-t      asymmetric extension (Block 04, concept slide)
* Q-L-ARCH(1)      ``quantreg('r ~ abs_lag1')`` (Block 05)
* CAViaR           SAV (Block 05) plus asymmetric slope (AS) and indirect GARCH (IG) of
                   Engle and Manganelli (2004); random starting values as in their paper
* DQ test          dynamic quantile test, Engle and Manganelli (2004)
* ES               McNeil-Frey (2000) exceedance-residual test, FZ0 joint VaR-ES loss
                   (Fissler and Ziegel 2016; Patton, Ziegel and Chen 2019)
* Comparison       Diebold-Mariano test (HLN small-sample correction), model confidence set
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
from salp_config import TEST_END, TEST_START

PROCESSED = ROOT / "data" / "processed"
SPLIT_DATE = "2026-06-30"        # last training day (13F report date)
# TEST_START, TEST_END (Q3 2026) come from salp_config: test and simulation period
HS_WINDOW = 250


# ----------------------------------------------------------------------------- data
def load_portfolio_returns() -> pd.Series:
    """Daily simple return of the fixed-weight long book (decimal, not %), up to TEST_END."""
    r = pd.read_csv(PROCESSED / "salp_portfolio_returns.csv", index_col=0, parse_dates=True)["portfolio"]
    return r.sort_index().loc[:TEST_END].rename("r")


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


CAVIAR_SPECS = ("SAV", "AS", "IG")   # Engle and Manganelli (2004), Section 3


def caviar_path(params, returns: np.ndarray, q_start: float, spec: str = "SAV") -> np.ndarray:
    """CAViaR recursions of Engle and Manganelli (2004) for a lower-tail quantile q[t] < 0.

    SAV  q[t] = b0 + b1 q[t-1] + b2 |r[t-1]|                      (b2 <= 0)
    AS   q[t] = b0 + b1 q[t-1] + b2 r+[t-1] + b3 r-[t-1]          (r+ = max(r,0), r- = max(-r,0))
    IG   q[t] = -sqrt(b0 + b1 q[t-1]^2 + b2 r[t-1]^2)              (indirect GARCH(1,1))
    """
    q = np.empty(len(returns))
    q[0] = q_start
    if spec == "SAV":
        b0, b1, b2 = params
        for i in range(1, len(q)):
            q[i] = b0 + b1 * q[i - 1] + b2 * abs(returns[i - 1])
    elif spec == "AS":
        b0, b1, b2, b3 = params
        for i in range(1, len(q)):
            x = returns[i - 1]
            q[i] = b0 + b1 * q[i - 1] + (b2 * x if x > 0 else -b3 * x)
    elif spec == "IG":
        b0, b1, b2 = params
        for i in range(1, len(q)):
            q[i] = -np.sqrt(b0 + b1 * q[i - 1] ** 2 + b2 * returns[i - 1] ** 2)
    else:
        raise ValueError(spec)
    return q


def sav_path(params, returns: np.ndarray, q_start: float) -> np.ndarray:
    """CAViaR-SAV recursion q[t] = b0 + b1 q[t-1] + b2 |r[t-1]| (Block 05)."""
    return caviar_path(params, returns, q_start, "SAV")


_CAVIAR_BOUNDS = {
    "SAV": [(-.10, -1e-6), (.001, .999), (-3, 0)],
    "AS": [(-.10, -1e-6), (.001, .999), (-3, 3), (-3, 0)],
    "IG": [(1e-8, .01), (.001, .999), (0, 3)],
}


def fit_caviar(r_train: pd.Series, tau: float, spec: str = "SAV", burn: int = 100,
               n_random: int = 300, n_best: int = 3, seed: int = 2026) -> dict:
    """Minimise the mean check loss after a burn-in (Block 05).

    Starting values follow Engle and Manganelli (2004): draw many random parameter
    vectors inside the bounds, keep the n_best with the lowest loss, run Nelder-Mead
    from each of them and keep the best end point. ``at_bound`` flags a persistence
    parameter b1 at its upper bound (weak identification).
    """
    y = r_train.to_numpy()
    q_start = float(np.quantile(y[:burn], tau))   # training-only initialisation
    bounds = _CAVIAR_BOUNDS[spec]

    def objective(params):
        q = caviar_path(params, y, q_start, spec)
        if not np.all(np.isfinite(q)):
            return 1e9
        e = y[burn:] - q[burn:]
        return 1000 * np.mean(np.where(e < 0, (tau - 1) * e, tau * e))

    rng = np.random.default_rng(seed)
    lo, hi = np.array(bounds).T
    draws = lo + (hi - lo) * rng.uniform(size=(n_random, len(bounds)))
    losses = np.array([objective(p) for p in draws])
    # the course workbook's start values and a high-persistence start are always tried as well
    fixed = {"SAV": [[-.005, .75, -.2], [-1e-4, .98, -.02]],
             "AS": [[-.005, .75, .1, -.3], [-1e-4, .98, .01, -.03]],
             "IG": [[1e-4, .8, .3], [1e-6, .98, .02]]}[spec]
    starts = list(draws[np.argsort(losses)[:n_best]]) + [np.array(p) for p in fixed]
    opts = {"maxiter": 4000, "xatol": 1e-9, "fatol": 1e-10}
    best = None
    for start in starts:
        fit = minimize(objective, start, method="Nelder-Mead", bounds=bounds, options=opts)
        for _ in range(2):                          # Nelder-Mead restarts from its own end point
            fit = minimize(objective, fit.x, method="Nelder-Mead", bounds=bounds, options=opts)
        if best is None or fit.fun < best.fun:
            best = fit
    return {"spec": spec, "params": best.x, "q_start": q_start, "loss": best.fun,
            "converged": bool(best.success), "at_bound": bool(best.x[1] > bounds[1][1] - 1e-3)}


def fit_caviar_sav(r_train: pd.Series, tau: float, burn: int = 100) -> dict:
    return fit_caviar(r_train, tau, "SAV", burn)


def caviar_forecast(fit: dict, r: pd.Series) -> pd.Series:
    return pd.Series(caviar_path(fit["params"], r.to_numpy(), fit["q_start"], fit.get("spec", "SAV")),
                     index=r.index)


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
            for spec in CAVIAR_SPECS:
                cv = fit_caviar(fit_sample, tau, spec)
                block[(f"CAViaR-{spec}", f"VaR{tau}")] = caviar_forecast(cv, path_sample).iloc[s - lo:]
                log.append({"refit": idx[s], "model": f"CAViaR-{spec} tau={tau}", "n_fit": len(fit_sample),
                            **{f"b{j}": v for j, v in enumerate(cv["params"])},
                            "converged": cv["converged"], "at_bound": cv["at_bound"]})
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
        row.update(dq_test(d["r"], d["q"], tau))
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


# ----------------------------------------------------------------------------- tests from the literature
def dq_test(r, q, tau: float, lags: int = 4) -> dict:
    """Dynamic quantile test of Engle and Manganelli (2004).

    Hit[t] = 1{r[t] < q[t]} - tau is regressed on a constant, ``lags`` lagged hits and the
    VaR forecast itself. Under a correct model all coefficients are zero:
    DQ = Hit' X (X'X)^-1 X' Hit / (tau (1 - tau)) ~ chi2(k).
    """
    r, q = np.asarray(r), np.asarray(q)
    hit = (r < q).astype(float) - tau
    X = np.column_stack([np.ones(len(hit) - lags)] +
                        [hit[lags - j:len(hit) - j] for j in range(1, lags + 1)] + [q[lags:]])
    h = hit[lags:]
    beta, *_ = np.linalg.lstsq(X, h, rcond=None)
    dq = float(h @ X @ beta) / (tau * (1 - tau))
    return {"DQ": dq, "DQ p-value": chi2.sf(dq, X.shape[1])}


def fz0_loss(r, var, es, tau: float):
    """FZ0 joint loss for (VaR, ES), Patton, Ziegel and Chen (2019); needs ES < VaR < 0. Lower is better."""
    r, var, es = map(np.asarray, (r, var, es))
    hit = (r <= var).astype(float)
    return -hit * (var - r) / (tau * es) + var / es + np.log(-es) - 1


def mcneil_frey_test(r, es, sigma, hit, n_boot: int = 5000, seed: int = 2026) -> dict:
    """McNeil and Frey (2000): on violation days, standardised exceedance residuals
    (r - ES) / sigma should have mean zero. One-sided bootstrap: H1 mean < 0, i.e. the
    realised losses beyond VaR are larger than the ES forecast says.
    """
    hit = np.asarray(hit, dtype=bool)
    e = ((np.asarray(r) - np.asarray(es)) / np.asarray(sigma))[hit]
    if len(e) < 2:
        return {"n exceedances": int(len(e)), "mean residual": np.nan, "MF p-value": np.nan}
    t_obs = e.mean() / (e.std(ddof=1) / np.sqrt(len(e)))
    rng = np.random.default_rng(seed)
    centred = e - e.mean()
    boot = rng.choice(centred, size=(n_boot, len(e)), replace=True)
    t_boot = boot.mean(1) / (boot.std(1, ddof=1) / np.sqrt(len(e)) + 1e-12)
    return {"n exceedances": int(len(e)), "mean residual": float(e.mean()),
            "MF p-value": float(np.mean(t_boot <= t_obs))}


def dm_test(loss_a, loss_b, h: int = 1) -> dict:
    """Diebold-Mariano test of equal expected loss with the Harvey, Leybourne and Newbold (1997)
    small-sample correction. d = loss_a - loss_b; a negative statistic means model a is better.
    Two-sided p-value from Student-t(n-1).
    """
    d = np.asarray(loss_a) - np.asarray(loss_b)
    n = len(d)
    dc = d - d.mean()
    lags = max(h - 1, int(np.floor(n ** (1 / 3))))        # Newey-West bandwidth
    gamma = [dc @ dc / n] + [dc[k:] @ dc[:-k] / n for k in range(1, lags + 1)]
    lrv = gamma[0] + 2 * sum((1 - k / (lags + 1)) * gamma[k] for k in range(1, lags + 1))
    stat = d.mean() / np.sqrt(max(lrv, 1e-300) / n)
    stat *= np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return {"mean loss diff": d.mean(), "DM stat": stat, "DM p-value": 2 * student_t.sf(abs(stat), n - 1)}


def model_confidence_set(losses: pd.DataFrame, size: float = 0.10, reps: int = 5000,
                         block_size: int = 5, seed: int = 2026) -> pd.DataFrame:
    """Hansen, Lunde and Nason (2011) model confidence set via arch.bootstrap.MCS."""
    from arch.bootstrap import MCS

    mcs = MCS(losses, size=size, reps=reps, block_size=block_size, method="R", seed=seed)
    mcs.compute()
    out = mcs.pvalues.rename(columns={"Pvalue": "MCS p-value"})
    out["in MCS"] = out.index.isin(mcs.included)
    return out
