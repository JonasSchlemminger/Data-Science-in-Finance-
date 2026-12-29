---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "III"
lecture: "03. Time Series & Forecasting"
tags: [dsf/chapter]
size: 250
---

# III · Time Series and Forecasting

> **Guiding question**: Does the past of a series help predict its future, and how do we check that honestly?
=> regression of future return based on past return
## Executive summary
Chapter 02 explained returns with information from the same month. This chapter asks whether the **past** of a series helps predict its **future**, and how to test that honestly.

1. **Time order is information.** Shuffling the months keeps the histogram but destroys the dependence. Learning from the past requires a **stable** process (weak stationarity); **white noise** is the benchmark with no linear dependence.
2. **Measure dependence first.** The **ACF** shows correlation with past lags (direct + indirect); the **PACF** shows what each lag adds beyond the shorter ones. S&P 500 monthly returns show almost no autocorrelation.
3. **AR, MA and ARMA model the conditional mean.** AR uses past outcomes ($\phi$ sets persistence and mean reversion), MA uses past shocks (estimated by maximum likelihood), ARMA both. ACF/PACF *suggest* orders; AIC/BIC, residual checks and forecasts decide.
4. **Forecasting is an out-of-sample test.** Train on 2000–2015, forecast 2016–2021 one month at a time (expanding window), score with MAE/RMSE against the historical mean. Result: **AR(1) does not beat the benchmark.**
5. **But magnitudes persist.** Absolute returns are autocorrelated, so the *size* of moves is predictable even when their direction is not. This motivates volatility modelling.

> **Key message**: dependence in historical data is only useful if it survives a properly timed out-of-sample test against a simple benchmark.

## Building blocks
1. [[3.1 Time Order and Stationarity|Time Order and Stationarity]]: Why the order of observations matters, and when the past can guide the future.
2. [[3.2 Measuring Dependence|Measuring Dependence]]: How strongly is today linked to the past, and through which lags?
3. [[3.3 AR, MA and ARMA Models|AR, MA and ARMA Models]]: Turning serial dependence into a conditional-mean prediction.
4. [[3.4 Out-of-Sample Forecasting|Out-of-Sample Forecasting]]: The honest test: predict what you have not yet seen.
