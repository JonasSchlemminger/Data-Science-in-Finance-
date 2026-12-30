"""SALP step 5: machine-learning volatility forecasts (HAR benchmark, LightGBM).

Design, following Branco, Rubesam and Zevallos (2024, J. Empirical Finance):
* HAR (Corsi 2009) is the benchmark. With daily data only, the squared daily return
  replaces realised variance: r2[t] on the averages of r2 over the last 1, 5 and 22 days.
* LightGBM (gradient boosting) gets the same HAR features plus more predictors (lagged
  returns, downside variance, cross-sectional market features, VIX/VXN if available).
* Panel trick: the boosting model is trained on all 20 stocks at once (about 20x more
  observations). Stock-level variance forecasts are aggregated to the portfolio with a
  real-time rolling correlation matrix: h_p = sum_ij w_i w_j s_i s_j rho_ij.
* LightGBM with objective="quantile" estimates the 5% / 1% portfolio quantile directly
  (the ML counterpart of Q-L-ARCH).

Real-time rule as in salp_risk: every feature at date t uses returns up to t-1 only.
Hyperparameters are fixed in advance (small trees, strong regularisation) and early
stopping uses the last 20% of the training dates, never the test period.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from salp_risk import PROCESSED, ROOT, TEST_END

LGB_VAR_PARAMS = dict(objective="l2", learning_rate=0.03, num_leaves=7, max_depth=3,
                      min_child_samples=100, subsample=0.8, subsample_freq=1,
                      colsample_bytree=0.8, reg_lambda=5.0, n_estimators=600, random_state=2026, verbose=-1)
LGB_Q_PARAMS = dict(learning_rate=0.03, num_leaves=4, max_depth=2, min_child_samples=30,
                    subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=5.0,
                    n_estimators=400, random_state=2026, verbose=-1)
SCALE = 1e4          # variances in (percent)^2 inside the models, for numerical stability


# ----------------------------------------------------------------------------- data
def load_stock_returns() -> tuple[pd.DataFrame, pd.Series]:
    R = pd.read_csv(PROCESSED / "salp_long_book_returns.csv", index_col=0, parse_dates=True).sort_index().loc[:TEST_END]
    w = pd.read_csv(PROCESSED / "salp_long_book_weights.csv", index_col=0)["weight"]
    return R[w.index], w


def load_benchmarks() -> pd.DataFrame | None:
    f = PROCESSED / "salp_benchmark_prices.csv"
    return pd.read_csv(f, index_col=0, parse_dates=True) if f.exists() else None


# ----------------------------------------------------------------------------- features
def har_features(r: pd.Series) -> pd.DataFrame:
    """HAR regressors known at the start of day t: mean r2 over t-1, t-5..t-1, t-22..t-1."""
    r2 = r.pow(2)
    return pd.DataFrame({"har_d": r2.shift(1),
                         "har_w": r2.shift(1).rolling(5).mean(),
                         "har_m": r2.shift(1).rolling(22).mean()})


def series_features(r: pd.Series) -> pd.DataFrame:
    """HAR terms plus extra predictors for one return series (all lagged)."""
    f = har_features(r)
    lag = r.shift(1)
    f["ret_lag1"] = lag
    f["abs_lag1"] = lag.abs()
    f["ret_5d"] = lag.rolling(5).sum()
    f["ret_22d"] = lag.rolling(22).sum()
    f["down_var_22"] = lag.clip(upper=0).pow(2).rolling(22).mean()
    f["vol_66"] = lag.rolling(66).std() ** 2
    f["max_abs_22"] = lag.abs().rolling(22).max()
    return f


def market_features(R: pd.DataFrame, bench: pd.DataFrame | None) -> pd.DataFrame:
    """Cross-sectional features shared by all stocks on a day (lagged)."""
    ew = R.mean(axis=1).shift(1)
    m = pd.DataFrame({"mkt_ret_lag1": ew, "mkt_abs_lag1": ew.abs(),
                      "mkt_var_22": ew.pow(2).rolling(22).mean(),
                      "xs_disp_lag1": R.std(axis=1).shift(1)})
    if bench is not None:
        for col in ["^VIX", "^VXN"]:
            if col in bench:
                m[col.strip("^").lower() + "_lag1"] = bench[col].reindex(R.index).ffill().shift(1)
        if "QQQ" in bench:
            q = bench["QQQ"].pct_change().reindex(R.index)
            m["qqq_ret_lag1"] = q.shift(1)
            m["qqq_var_22"] = q.pow(2).shift(1).rolling(22).mean()
    return m


def panel(R: pd.DataFrame, bench: pd.DataFrame | None = None) -> pd.DataFrame:
    """Long table (date, ticker) with features and target r2[t]."""
    mkt = market_features(R, bench)
    parts = []
    for i, t in enumerate(R.columns):
        f = series_features(R[t]).join(mkt)
        f["stock_id"] = i
        f["target"] = R[t].pow(2)
        f["ticker"] = t
        parts.append(f)
    return pd.concat(parts).dropna(subset=["har_m", "vol_66"]).rename_axis("Date").reset_index()


# ----------------------------------------------------------------------------- models
def fit_har(r_train: pd.Series):
    """OLS of r2[t] on the HAR regressors (Corsi 2009)."""
    import statsmodels.api as sm
    d = har_features(r_train).assign(y=r_train.pow(2)).dropna()
    return sm.OLS(SCALE * d["y"], sm.add_constant(SCALE * d[["har_d", "har_w", "har_m"]])).fit()


def har_forecast(fit, r: pd.Series, floor: float) -> pd.Series:
    import statsmodels.api as sm
    X = sm.add_constant(SCALE * har_features(r), has_constant="add")
    h = fit.predict(X) / SCALE
    return h.clip(lower=floor)          # an OLS forecast can be negative; floor at a small variance


def _early_stopping_split(dates: pd.Series, share: float = 0.2):
    cut = np.sort(dates.unique())[int(len(dates.unique()) * (1 - share))]
    return dates < cut, dates >= cut


def fit_lgb_variance(P_train: pd.DataFrame, features: list[str]):
    import lightgbm as lgb
    tr, va = _early_stopping_split(P_train["Date"])
    model = lgb.LGBMRegressor(**LGB_VAR_PARAMS)
    model.fit(SCALE * P_train.loc[tr, features], SCALE * P_train.loc[tr, "target"],
              eval_set=[(SCALE * P_train.loc[va, features], SCALE * P_train.loc[va, "target"])],
              callbacks=[lgb.early_stopping(50, verbose=False)])
    return model


def predict_lgb_variance(model, P: pd.DataFrame, features: list[str], floor: float) -> pd.Series:
    return pd.Series(np.maximum(model.predict(SCALE * P[features]) / SCALE, floor), index=P.index)


def portfolio_variance(stock_var: pd.DataFrame, R: pd.DataFrame, w: pd.Series,
                       corr_window: int = 250) -> pd.Series:
    """h_p[t] = s[t]' C[t] s[t] with s = w * stock vol forecast and C the correlation of the
    previous ``corr_window`` days (real time: returns up to t-1)."""
    out = {}
    for t in stock_var.index:
        past = R.loc[:t].iloc[:-1].tail(corr_window)
        C = past.corr().to_numpy()
        s = w.to_numpy() * np.sqrt(stock_var.loc[t, w.index].to_numpy())
        out[t] = float(s @ C @ s)
    return pd.Series(out)


def fit_lgb_quantile(X: pd.DataFrame, y: pd.Series, tau: float):
    import lightgbm as lgb
    model = lgb.LGBMRegressor(objective="quantile", alpha=tau, **LGB_Q_PARAMS)
    model.fit(X, y)
    return model


# ----------------------------------------------------------------------------- walk-forward
def ml_walk_forward(r: pd.Series, R: pd.DataFrame, w: pd.Series, first_forecast: int,
                    refit_every: int | None = None, bench: pd.DataFrame | None = None,
                    taus=(0.01, 0.05)) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """One-step-ahead forecasts of HAR, LightGBM (panel and portfolio-only) and LightGBM-quantile,
    with the same refit logic as salp_risk.walk_forward (expanding window).

    Variance forecasts are turned into VaR / ES with a unit-variance Student-t whose nu is
    taken from a GARCH-t fitted on the same estimation sample.
    Returns (forecasts with MultiIndex columns (model, quantity), fit log, last fitted models).
    """
    import warnings
    import salp_risk as sr

    idx = r.index
    refits = [first_forecast] if refit_every is None else list(range(first_forecast, len(idx), refit_every))
    P = panel(R, bench)
    stock_feats = [c for c in P.columns if c not in ("Date", "target", "ticker")]
    F = series_features(r).join(market_features(R, bench))
    port_feats = list(F.columns)
    F = F.assign(target=r.pow(2), ret=r).dropna(subset=["har_m", "vol_66"])
    floor = 1e-6
    blocks, log, last = [], [], {}
    for k, s in enumerate(refits):
        e = refits[k + 1] if k + 1 < len(refits) else len(idx)
        fit_end, days = idx[s - 1], idx[s:e]
        r_fit = r.loc[:fit_end]
        nu = sr.fit_garch(r_fit, dist="t")["nu"]
        out = {}

        har = fit_har(r_fit)
        out["HAR"] = har_forecast(har, r, floor).reindex(days)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m_panel = fit_lgb_variance(P[P["Date"] <= fit_end], stock_feats)
            m_port = fit_lgb_variance(F.loc[:fit_end].reset_index(), port_feats)
        Pt = P[P["Date"].isin(days)]
        sv = (pd.DataFrame({"Date": Pt["Date"], "ticker": Pt["ticker"],
                            "h": predict_lgb_variance(m_panel, Pt, stock_feats, floor)})
              .pivot(index="Date", columns="ticker", values="h"))
        out["LGB-panel"] = portfolio_variance(sv, R, w).reindex(days)
        out["LGB-portfolio"] = pd.Series(np.maximum(m_port.predict(SCALE * F.loc[days, port_feats]) / SCALE, floor),
                                         index=days)
        block = {}
        for name, h in out.items():
            block[(name, "var")] = h
            for tau in taus:
                block[(name, f"VaR{tau}")] = sr.std_t_quantile(tau, nu) * np.sqrt(h)
                block[(name, f"ES{tau}")] = sr.std_t_es(tau, nu) * np.sqrt(h)
        Ftr = F.loc[:fit_end]
        for tau in taus:
            mq = fit_lgb_quantile(Ftr[port_feats], Ftr["ret"], tau)
            block[("LGB-quantile", f"VaR{tau}")] = pd.Series(mq.predict(F.loc[days, port_feats]), index=days)
            last[f"LGB-quantile {tau}"] = mq
        blocks.append(pd.DataFrame(block))
        log.append({"refit": idx[s], "n_fit_days": len(r_fit), "panel rows": int((P["Date"] <= fit_end).sum()),
                    "nu (GARCH-t)": nu, "HAR const": har.params["const"], "HAR d": har.params["har_d"],
                    "HAR w": har.params["har_w"], "HAR m": har.params["har_m"], "HAR R2": har.rsquared,
                    "LGB-panel trees": m_panel.best_iteration_, "LGB-portfolio trees": m_port.best_iteration_})
        last.update({"HAR": har, "LGB-panel": m_panel, "LGB-portfolio": m_port,
                     "stock_feats": stock_feats, "port_feats": port_feats})
    out = pd.concat(blocks).sort_index(axis=1)
    out.columns = pd.MultiIndex.from_tuples(out.columns, names=["model", "quantity"])
    return out, pd.DataFrame(log), last
