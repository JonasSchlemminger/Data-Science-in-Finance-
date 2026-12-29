---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "V"
lecture: "05. Quantile Regression and Conditional Tails"
tags: [dsf/chapter]
size: 250
---

# V · Quantile Regression and Conditional Tails

> **Guiding question**: How bad could tomorrow be, and can we model that tail directly?

## Executive summary
The course has now modelled three features of the same conditional distribution of returns:

| Target | Models | Question |
|---|---|---|
| $E(r_t\mid\mathcal F_{t-1})$ | OLS, AR, ARMA (ch. 02–03) | What return do we expect? |
| $\mathrm{Var}(r_t\mid\mathcal F_{t-1})$ | ARCH, GARCH (ch. 04) | How large are the surprises? |
| $Q_\tau(r_t\mid\mathcal F_{t-1})$ | **quantile regression, Q-L-ARCH, CAViaR** | Where is the lower tail? |

1. **Quantiles go beyond the mean.** Same mean ≠ same downside. A conditional quantile is a threshold that shifts with information, e.g. lower in turbulent periods.
2. **Quantile regression models a chosen quantile directly.** $Q_\tau(Y\mid X) = X'\beta(\tau)$, with separate coefficients for each τ. It is estimated with the asymmetric **check loss** (at τ = 0.05, misses below the line cost 19× more). A predictor can move the tails while leaving the median flat.
3. **The lower conditional quantile is VaR**, and ES is the average beyond it. VaR can be reached **parametrically** (GARCH: $\mu_t - 1.645\sigma_t$), **nonparametrically** (historical simulation) or **semiparametrically** (model the quantile directly).
4. **Dynamic tail models use yesterday's information.** **Q-L-ARCH** regresses the quantile on lagged absolute returns; **CAViaR** also uses yesterday's VaR (persistence), and its asymmetric version treats gains and losses differently.
5. **An estimated quantile is not yet a validated forecast.** With correct timing, count **violations** out of sample: about 5 per 100 days at τ = 5%, and they should not cluster. This leads to backtesting in chapter 06.

> **Key message**: for tail-risk questions, model the tail itself, then prove it out of sample.

## Building blocks
1. [[5.1 From Means to Quantiles|From Means to Quantiles]]: Why tail-risk questions need a different modelling target.
2. [[5.2 Quantile Regression|Quantile Regression]]: Regressing a chosen quantile, not the mean, on predictors.
3. [[5.3 Quantiles as Value at Risk|Quantiles as Value at Risk]]: In finance, the lower conditional quantile is VaR.
4. [[5.4 Dynamic Tail Models and Forecasting|Dynamic Tail Models and Forecasting]]: Letting the VaR threshold react to recent shocks, and testing it out of sample.
