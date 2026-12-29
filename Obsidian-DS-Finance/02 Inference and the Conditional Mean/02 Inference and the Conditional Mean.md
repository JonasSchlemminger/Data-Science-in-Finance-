---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "II"
lecture: "02. Inference & the Conditional Mean"
tags: [dsf/chapter]
size: 250
---

# II · Inference and the Conditional Mean

> **Guiding question**: How sure can we be about an estimate, and what does a regression legitimately tell us?
=> regressing percentage change of asset in terms of the percentage change of another asset
## Executive summary
Chapter 01 described one sample. This chapter asks **what that sample tells us about the unknown process behind it**, and how to model the average return given information.

1. **Statistics are uncertain.** Another sample would give another mean. The **standard error** ($s/\sqrt n$) measures this, and the **CLT** makes the sample mean approximately normal even when returns are not. Heavy tails and dependence weaken this.
2. **Quantify, then decide.** A **confidence interval** (estimate ± 1.96 SE) shows precision; its 95% is a property of the procedure. A **t-test** measures distance from $H_0$ in standard errors, and the **p-value** says how surprising the result would be under $H_0$. Statistical significance ≠ economic importance.
3. **Regression models a conditional mean.** $E(Y\mid X)=\beta_0+\beta_1X$, fitted by **OLS**. In finance the slope on the market is **beta**: Microsoft's beta is 1.15 (95% CI 0.96–1.33, $R^2$ = 0.36).
4. **Check before you trust.** Inspect residuals, use **robust (HC3 / HAC) standard errors** when needed, and check **stability** with rolling estimates.
5. **Be precise about the claim.** A contemporaneous association is not a forecast (it needs information available beforehand) and not a causal effect (it needs identification).

> **Key message**: an estimate is only meaningful together with its uncertainty and the assumptions behind it.

## Building blocks
1. [[2.1 Sampling Uncertainty|Sampling Uncertainty]]: Why a sample statistic is itself uncertain.
2. [[2.2 Confidence Intervals and Tests|Confidence Intervals and Tests]]: Turning an estimate and its standard error into statements.
3. [[2.3 Regression as a Conditional Mean|Regression as a Conditional Mean]]: Modelling the average outcome given information.
4. [[2.4 Checking the Regression|Checking the Regression]]: Diagnostics, robustness and the limits of what a regression shows.
