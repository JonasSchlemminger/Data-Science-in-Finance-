---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "IV"
lecture: "04. Modeling Conditional Volatility"
tags: [dsf/chapter]
size: 250
---

# IV · Volatility and Tail Risk

*Lecture 04: Modeling Conditional Volatility*

> **Guiding question**: If the direction of returns is hard to predict, can we predict how large they will be?
=> Model is fitted by Maximum Liklihood
## Executive summary
Chapter 03 showed that the **direction** of returns is hard to forecast. This chapter shows that their **size** is not: volatility changes over time and can be modelled and forecast.

1. **Volatility clusters.** Returns are barely autocorrelated, but squared and absolute returns are (lag-1 ACF ≈ 0.34). Returns therefore need a **conditional variance** $\sigma_t^2=\mathrm{Var}(r_t\mid\mathcal F_{t-1})$ next to the conditional mean: $r_t=\mu_t+\sigma_t z_t$.
2. **ARCH and GARCH model changing uncertainty.** ARCH: variance reacts to the last squared surprise. GARCH(1,1): $\sigma_t^2=\omega+\alpha a_{t-1}^2+\beta\sigma_{t-1}^2$ adds memory. $\alpha+\beta$ near 1 means persistent risk, and the long-run variance is $\omega/(1-\alpha-\beta)$.
3. **Sign and shape matter.** GJR-GARCH lets negative shocks raise volatility more ($\gamma>0$). The innovation distribution (normal vs. Student-t) sets the tail risk for a given volatility.
4. **Diagnose and evaluate.** Squared standardised innovations should show no autocorrelation after GARCH. Forecasts must be built only with information available at the time, and compared out of sample against a rolling SD using noisy volatility proxies.
5. **Volatility is not yet tail risk.** It measures the *scale* of uncertainty, not specifically the worst outcomes, which is the topic of chapter 05.

> **Key message**: the magnitude of returns is more predictable than their sign, but a volatility model only earns trust through diagnostics and out-of-sample evaluation.

## Building blocks
1. [[4.1 Why Model Volatility|Why Model Volatility]]: The size of returns is predictable even when their direction is not.
2. [[4.2 ARCH and GARCH|ARCH and GARCH]]: Models in which today's uncertainty depends on yesterday.
3. [[4.3 Asymmetry and Fat Tails|Asymmetry and Fat Tails]]: Two refinements: the sign of a shock, and the shape of shocks.
4. [[4.4 Diagnosing and Forecasting Volatility|Diagnosing and Forecasting Volatility]]: Checking the model and testing it out of sample.
