# Literature notes for the SALP risk paper

The ten course papers (project files "(1)" to "(4)" for conditional mean, variance and tails), checked against our implementation in `src/salp_risk.py`, `src/salp_ml.py` and notebooks 01 to 04. "Adopted" means the method is now in the code.

## Conditional tails (VaR, CAViaR, ES)

| Paper | What it does | What we take from it |
|---|---|---|
| Merlo, Petrella and Raponi (2021, *J. Banking & Finance* 133) | joint VaR/ES quantile regression with CAViaR dynamics, SAV / AS / IG specifications, DM test on joint losses | **Adopted:** CAViaR-AS and CAViaR-IG next to SAV, Diebold-Mariano test. They find AS best for indices; for our rally-dominated training sample AS fails (Notebook 02), so we can contrast our result with theirs. |
| James, Leung, Leung and Prokhorov (2023, *J. Empirical Finance* 71) | GARCH-EVT with covariates; benchmarks GJR-GARCH, CAViaR, CARE; full backtest battery | **Adopted:** dynamic quantile (DQ) test, McNeil-Frey exceedance-residual test for ES, UC/IND/CC as in Block 06. Their point that risk models matter most "during periods of financial distress" is our framing. GARCH-EVT is an optional extension. |
| Chen, Koike and Shau (2024, *J. Forecasting* 43) | ES-CAViaR with realised and overnight information, Bayesian estimation | **Adopted:** UC + CC + DQ as the standard VaR set, FZ0 joint VaR/ES scoring. Overnight returns and realised measures need intraday/open prices, which we exclude (state this as a limitation). |
| Vidal-Llana and Guillén (2022, *N. Am. J. Econ. Finance* 63) | cross-sectional quantile regression vs CAViaR in turmoil | **Cite** for "CAViaR needs a long time window before it can estimate the tails", which is exactly our weak-identification finding (b1 at the bound in 78% to 89% of refits). Their Fissler-Ziegel scoring backs our FZ0 loss. |

## Conditional variance (GARCH, ML)

| Paper | What it does | What we take from it |
|---|---|---|
| Branco, Rubesam and Zevallos (2024, *J. Empirical Finance* 78) | linear vs nonlinear ML for realised volatility, HAR benchmark, MCS, VaR, volatility-timing utility | **Core reference for Notebook 03/04.** **Adopted:** HAR as benchmark, extra predictor groups, MCS, VaR from volatility forecasts, economic value via volatility timing. Their results (ML does not beat linear models; ML VaR too optimistic in high-volatility periods) are what we find too. |
| Sahiner (2022, *SN Bus. Econ.* 2:157) | GARCH family, recursive vs rolling window, QLIKE/MSE, DM test | **Adopted:** explicit recursive (scheme B) vs rolling (scheme C) re-estimation, QLIKE preferred over MSE (Patton 2011), DM test. Their point that loss functions can rank models differently supports reporting both QLIKE and MSE. |
| Fałdziński, Fiszeder and Molnár (2024, *N. Am. J. Econ. Finance* 69) | range-based Range-GARCH and CARR vs GARCH/GJR/EGARCH, SPA and MCS | **Optional extension:** Range-GARCH replaces r² by the Parkinson estimator ln(H/L)²/(4 ln 2). It needs daily high/low of the *portfolio*, which a 20-stock book does not have directly, so we leave it out and mention it. Supports using GJR as the asymmetric benchmark. |

## Conditional mean

| Paper | What it does | What we take from it |
|---|---|---|
| Yu and Chen (2024, *J. Empirical Finance* 77) | "pockets of predictability": return predictability is local in time | **Cite** for our zero-mean decision: the significant training mean (+0.99%/day) is a local pocket (spring 2026 rally) and does not carry into the test period. |
| Shehadeh and Zheng (2023, *Int. Rev. Econ. Finance* 88) | calendar anomalies estimated with GJR-GARCH(1,1) | Cite only as an example of GJR-GARCH in empirical work; calendar effects are not identifiable with 15 months of data. |
| Talha et al. (2025, *SAGE Open*) | ARIMA + GARCH forecasts during COVID and the Russia-Ukraine war | Cite for "returns are mostly unpredictable, volatility is persistent" in crisis periods; matches our Ljung-Box results. |

## Changes to the code after reading

1. CAViaR: AS and IG specifications; random starting values as in Engle and Manganelli (2004), because a single start stopped at a clearly worse optimum; flag for parameters at the bound.
2. VaR backtests: DQ test added to Kupiec and Christoffersen.
3. ES: McNeil-Frey test and FZ0 loss.
4. Model comparison: Diebold-Mariano with the Harvey-Leybourne-Newbold correction, model confidence set (Hansen, Lunde and Nason 2011, via `arch.bootstrap.MCS`).
5. ML: HAR benchmark, LightGBM panel, VaR from ML variance forecasts, volatility timing as economic value (Notebooks 03, 04).

## Not adopted (state as limitations)

* Realised volatility and overnight returns (need intraday or open prices).
* Range-based models (need portfolio high/low).
* GARCH-EVT and Bayesian estimation (beyond the seminar's scope, and fragile with about 300 observations).
* SPA test (the MCS covers the same question).
