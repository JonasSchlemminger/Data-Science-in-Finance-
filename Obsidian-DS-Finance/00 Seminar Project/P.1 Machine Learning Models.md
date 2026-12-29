---
up: "[[00 Seminar Project]]"
type: project-topic
tags: [dsf/project]
size: 160
---

# Machine Learning Models

*Can a tree-based learner forecast the risk of the SALP book better than GARCH?*

ML is an **extension** of the project, not its core: the course models (HS250, GARCH-t, GJR-GARCH-t, CAViaR) answer the research question; ML asks whether a flexible learner adds anything. Design follows Branco, Rubesam and Zevallos (2024).

## The tree family in one picture
```
Decision tree (CART, 1984)
├── Bagging: many trees in parallel, averaged        → reduces variance
│   ├── Bagged trees (1996)
│   ├── Random forest (2001): + random features per split
│   └── Extra Trees (2006): + random split points
└── Boosting: trees in sequence, each fixes the last → reduces bias
    ├── AdaBoost (1997)
    └── Gradient boosting (2001)
        ├── XGBoost (2016): + regularisation, fast
        ├── LightGBM (2017): + histogram splits, leaf-wise growth
        └── CatBoost (2018): + categorical variables
```
Random forest and gradient boosting are **siblings**, not variations of each other: both combine many trees, but in parallel vs in sequence.

## Models suited to our task
| Model | Role | Why it fits |
|---|---|---|
| **HAR** (Corsi 2009) | Benchmark for ML | OLS of squared return on its 1-, 5- and 22-day averages. Simple, strong, and the inputs every ML model also gets. Not course material: cite it. |
| **LightGBM-panel** | Main ML model (variance) | Trained on all 20 stocks at once → ~20× more observations than the 314 portfolio days. Stock forecasts combined to the portfolio with a rolling correlation matrix. |
| **LightGBM-portfolio** | Comparison | Same model on the portfolio return only: shows what the panel trick adds. |
| **LightGBM-quantile** | ML counterpart of CAViaR / Q-L-ARCH | Quantile (check) loss at τ = 5%: forecasts the VaR directly. |
| **Quantile random forest** *(optional)* | Robustness | Bagging is more stable than boosting on small samples; quantiles come from the trees' leaves. |
| **XGBoost** *(optional)* | Robustness | Same idea as LightGBM; results should be almost identical, so only worth a footnote. |

**Inputs (all lagged, no look-ahead)**: HAR terms, lagged and absolute returns, 5- and 22-day returns, downside variance, max absolute move, market (equal-weight) return and variance, cross-sectional dispersion, VIX/VXN.

## Not suited
- **Single decision tree**: unstable, forecasts are step functions.
- **AdaBoost**: built for classification, not variance or quantiles.
- **RNN / LSTM / GRU**: need thousands of observations; with 314 days they overfit or learn the mean. Mention as outlook (longer sample, many funds).

## What we found so far (branch `salp-risk-models`, Notebook 03)
- LightGBM **under-forecasts the level** of volatility before July and ranks near the bottom (QLIKE, and only 5–21% of the July loss avoided in the risk rules).
- GARCH-t and GJR-GARCH-t stay best. With 314 days, structure (GARCH) beats flexibility (ML).

> Takeaway: ML belongs in one short section or the appendix: "a flexible learner does not beat GARCH on a short, concentrated sample".
