---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "VI"
lecture: "06. Forecast Evaluation and Backtesting"
tags: [dsf/chapter]
size: 250
---

# VI · Validation and Model Comparison

*Lecture 06: Forecast Evaluation and Backtesting*

> **Guiding question**: Does the model work on data it has not seen, and is it better than a simple benchmark?

## Executive summary
Chapters 03–05 built models for the mean, the variance and the tail of returns. This chapter asks the question that decides whether any of them is useful: **does it work on data it has not seen?**

1. **Evaluation must respect time.** Split chronologically, and train, select and transform using only the past. Leakage (shuffling, picking models on test results, full-sample standardisation) makes bad models look good.
2. **Walk-forward evaluation mimics real use.** Re-estimate at each origin on an **expanding** (stable, slow to adapt) or **rolling** (adaptive, noisier) window. Store each forecast before its outcome and align it with its target date. You compare the *whole procedure*, not just the equation.
3. **Match the metric to the target, and beat a benchmark.** Mean: MAE/RMSE vs. the historical mean (they can rank models differently). Volatility: a loss against a noisy proxy ($a_t^2$) vs. a rolling variance. Quantiles: coverage tests and quantile loss vs. a rolling historical quantile.
4. **Good VaR needs calibration *and* accuracy.** Count violations (≈ τ·H). **Kupiec** tests the frequency, **Christoffersen** tests clustering, and **conditional coverage** tests both ($\chi^2_2$). **Average quantile loss** ranks models that pass.

> **Key message**: a forecast is useful only when its out-of-sample performance supports the decision.

## Evaluation workflow
1. Select the **target**, forecast horizon and **benchmark**
2. Fix a **chronological split** and a rolling / expanding policy
3. Generate **aligned** test forecasts without leakage
4. Evaluate with a **target-appropriate** metric and diagnostic
5. Compare models, and **inspect when they fail**

## Checkpoint: which tool?
| Question | Tool |
|---|---|
| Did ARMA beat a zero-return baseline? | MAE / RMSE |
| Did GARCH beat a rolling-variance benchmark? | variance-proxy loss |
| Did a 5% VaR model produce too many exceptions? | UC (Kupiec) |
| Were exceptions concentrated after previous exceptions? | IND / CC (Christoffersen) |
| Which of two 5% quantile forecasts was more accurate? | quantile loss |

## Building blocks
1. [[6.1 Evaluation Must Respect Time|Evaluation Must Respect Time]]: Judge models on data they have not seen, without peeking.
2. [[6.2 Walk-Forward Evaluation|Walk-Forward Evaluation]]: Repeating the forecast decision step by step, as it would happen in reality.
3. [[6.3 Matching the Metric to the Target|Matching the Metric to the Target]]: Means, variances and quantiles need different benchmarks, scores and proxies.
4. [[6.4 Backtesting VaR|Backtesting VaR]]: Calibration (right frequency, no clustering) and accuracy (quantile loss).
