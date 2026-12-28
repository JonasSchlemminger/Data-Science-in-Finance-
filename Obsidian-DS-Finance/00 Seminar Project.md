---
type: project-root
tags: [dsf/project]
---

# Seminar Project: What if Situational Awareness had a risk department?

> *Risk models, backtests and risk rules for the July 2026 loss of Situational Awareness LP*

**Research question**: Situational Awareness LP (SALP), Leopold Aschenbrenner's AI-focused hedge fund, lost about 67% net in July 2026. What would the course's risk models have shown on 1 July 2026, and would simple risk rules built on them (VaR limit, volatility targeting) have limited the July loss?

We do **not** explain why the loss happened and do not judge the fund. We ask what a risk department using standard models would have seen.

## Course chapters the project builds on
| Chapter | Role in the project |
|---|---|
| [[01 Understanding Financial Data\|I · Financial Data]] | Portfolio returns of the 13F long book: moments, Jarque-Bera, concentration, drawdowns (Notebook 00). |
| [[04 Volatility and Tail Risk\|IV · Volatility]] | GARCH-N, GARCH-t and GJR-GARCH estimated on data up to 30 Jun 2026: volatility level, persistence, fat tails. See groups 4.2–4.4. |
| [[05 Quantile Regression and Conditional Tails\|V · Conditional Tails]] | One-day 5% VaR: HS250 (benchmark), GARCH-based (parametric), CAViaR SAV (semiparametric). See groups 5.3–5.4. |
| [[06 Validation and Model Comparison\|VI · Backtesting]] | Kupiec (UC), Christoffersen (IND / CC), quantile loss for VaR; QLIKE for volatility. See groups 6.2–6.4. |

Chapters II–III enter as supporting steps (conditional mean close to zero, Ljung-Box).

## Project notes
- [[P.1 Machine Learning Models|Machine Learning Models]]: tree family overview, models suited to the task (HAR, LightGBM), what is not suited.

## Data
- **Holdings**: SEC Form 13F-HR for 30 Jun 2026 (CIK 0002045724, USD 20.24 bn; SNDK + MU ≈ 56%). Long book of 20 stocks; CBRS, WYFI, SHAZ dropped (too short a history), weights rescaled and fixed at 30 Jun.
- **Prices**: daily adjusted closes from Yahoo Finance, common sample 31 Mar 2025 – 11 Dec 2026, 314 training days up to 30 Jun 2026.
- **Not in the 13F**: shorts (proxied by IGV), leverage (scenario 1.6x long / 1.0x short), non-US stocks, private stakes.

## Design
- Estimate on training data up to 30 Jun 2026, forecast one day ahead from 1 Jul to 30 Sep 2026 using only information up to the day before. Expanding and rolling re-estimation as robustness checks.
- Risk rules (calibrated on training data only): fixed exposure vs VaR limit vs volatility targeting, walked through day by day.

## Caveats
- **One fund, one crash**: the advisor asked us to generalise the findings as far as possible.
- **13F snapshot**: fixed weights, no shorts or intra-quarter trades; only the Q2 2026 filing (and Q3 for 30 Sep) is available before the paper deadline.
- **Short sample**: 314 training days for GARCH and CAViaR; about 60 test days, so about 3 expected 5% VaR violations.

## Status and deadlines
| What | When |
|---|---|
| ✅ Holdings, prices, descriptive notebook | done |
| ✅ Project consultation, topic approved | 15 Dec 2026 |
| Risk models and backtests (branch `salp-risk-models`) | in progress |
| **Paper** (max. 30 pages) | **12 Jan 2027, 23:59** |
| **Slides** | **17 Jan 2027, 23:59** |
| Final presentation | 19 Jan 2027 |

Project spec: `docs/salp_alternative.md` in the project repository. Consultation prep and notes: `docs/advisor_meeting_2026-12-15.md`.
