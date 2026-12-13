---
type: project-root
tags: [dsf/project]
---

# Seminar Project: Is this 1999 again?

> *Volatility and tail-risk dynamics of the AI boom versus the dot-com bubble*

**Research question**: Do AI-era technology stocks show the same conditional mean, volatility and tail-risk patterns as tech stocks during the dot-com boom, and do the risk models that would have been in use before the 2000 crash behave the same way today?

We compare **risk profiles**. We do **not** predict whether AI is a bubble or when it ends.

## Course chapters the project builds on
| Chapter | Role in the project |
|---|---|
| [[04 Volatility and Tail Risk\|IV · Volatility]] | GARCH(1,1) and GJR-GARCH with Student-t shocks, AR(1) mean: persistence (α+β), leverage effect (γ), volatility level, tail thickness (ν). See groups 4.2–4.4. |
| [[05 Quantile Regression and Conditional Tails\|V · Conditional Tails]] | Rolling one-day 1% / 5% VaR: GJR-GARCH-t (parametric), historical simulation (benchmark), CAViaR SAV and asymmetric slope (semiparametric). See groups 5.3–5.4. |
| [[06 Validation and Model Comparison\|VI · Backtesting]] | Kupiec (UC), Christoffersen (IND / CC), quantile loss: which models fail, when, and whether failures cluster before the 2000 peak. See groups 6.2–6.4. |

Chapters I–III enter as supporting steps: descriptive statistics, Jarque-Bera and the ACF of returns and squared returns (I), and ARMA by BIC, Ljung-Box and a rolling AR(1) for momentum (II–III).

## Data
Daily adjusted closes from Yahoo Finance, converted to daily log returns in %.

| Era | Sample | Boom start | Stocks |
|---|---|---|---|
| Dot-com | 1995–2002 | 9 Aug 1995 (Netscape IPO) | CSCO, INTC, ORCL, MSFT, QCOM |
| AI | 2020–today | 30 Nov 2022 (ChatGPT) | NVDA, AMD, AVGO, MSFT, SMH |

- Benchmarks: Nasdaq-100, S&P 500. MSFT appears in both eras and serves as a control.
- The eras are aligned in **event time** (trading days since boom start).

## Hypotheses
- **H1**: volatility persistence is high in both eras (α+β ≈ 0.98–0.99), but the volatility *level* rose in the final 12 months before the 2000 peak.
- **H2**: the leverage effect (GJR γ) is weaker during booms.
- **H3**: VaR models fitted in calm boom phases under-predict crash losses, and violation clustering (failing Christoffersen) precedes the 2000 peak.

## Caveats
- **No AI crash yet**: a crash backtest exists only for 2000–2002.
- **Survivorship bias**: the dot-com sample uses surviving large caps; indices partly address this.
- **Market structure** differs between eras (decimalisation, ETFs, index concentration).
- **Event dates** are conventions, so we run robustness checks with alternative dates.

## Status and deadlines
| What | When |
|---|---|
| ✅ Data pipeline, first GARCH / GJR comparison | done |
| Project consultation (Zoom) + register for presentation | **15 Dec 2026** |
| Descriptives, conditional mean | 16–22 Dec |
| Rolling VaR, CAViaR | 23 Dec – 2 Jan |
| Backtests, robustness, results | 3–8 Jan 2027 |
| **Paper** (max. 30 pages) | **12 Jan 2027, 23:59** |
| **Slides** | **17 Jan 2027, 23:59** |
| Final presentation | 19 Jan 2027 |

Full proposal: `docs/proposal.md` in the project repository. Consultation prep: `docs/advisor_meeting_2026-12-15.md`.
