---
up: "[[00 Data Science in Finance]]"
type: chapter
chapter: "I"
lecture: "01. Understanding Financial Data (10 Nov 2026)"
tags: [dsf/chapter]
size: 250
---

# I · Understanding Financial Data

> **Guiding question**: What do financial returns look like, and how do we describe them honestly?

## Executive summary
Before choosing any model, you need to understand and check the data. This chapter builds a defensible description of financial data in five steps:

1. **Know the observation.** Be clear what one record, its units and its variables are, and whether the data is a cross-section, a time series or a panel.
2. **Construct the right variable.** Price levels are not comparable across assets, so we use **returns** from adjusted prices. Gross returns multiply over time; **log returns add up**, which is why models use them.
3. **Explore before summarising.** A time plot shows *when* things happen; a histogram shows the *shape*. Identical summary statistics can hide completely different data (Anscombe).
4. **Don't stop at the mean.** Describe the center (mean, median, geometric mean), the spread (standard deviation as volatility, IQR), the **downside tail** (quantiles, empirical CDF), and the **shape** (negative skewness, heavy tails). The normal distribution typically fails in the tails.
5. **Study relationships.** Covariance and correlation measure **linear** co-movement only. That is not independence and not causality.

Finally, every statistic comes from **one sample**. Another period gives other numbers, which leads to inference in chapter 02.

> **Key message**: what financial data can tell us depends on what we measure and how we analyse it.

## Building blocks
1. [[1.1 Data and Returns|Data and Returns]]: Know the observation and construct the right variable.
2. [[1.2 Center and Variability|Center and Variability]]: Explore before summarising, then describe the typical return and how much returns fluctuate.
3. [[1.3 Tails and Shape|Tails and Shape]]: Don't stop at the mean: look at the downside and at extremes.
4. [[1.4 Relationships and Uncertainty|Relationships and Uncertainty]]: How assets move together, and how far our numbers can be trusted.
