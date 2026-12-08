# Research proposal (draft v0.1)

**Working title:** *Is this 1999 again? Volatility and tail-risk dynamics of the AI boom versus the dot-com bubble*

**Course:** Data Science in Finance (TUM, WS 2026/27), Dr. Sara Boni
**Group:** Jonas Schlemminger, _[member 2]_, _[member 3]_
**Status:** draft for the project consultation on 15 Dec 2026

---

## 1. Motivation and research question

Since the release of ChatGPT (Nov 2022) a small group of "AI stocks" (NVDA, AVGO, AMD, MSFT) has driven a large share of US equity returns, and the comparison with the late-1990s technology bubble is everywhere in the financial press. Most of that debate is about valuations. We instead ask whether the **statistical behaviour of returns** looks alike:

> **RQ:** Do AI-era technology stocks show the same conditional mean, conditional volatility and conditional tail-risk patterns as technology stocks during the dot-com boom, and do risk models that would have been in use before the 2000 crash behave the same way today?

Sub-questions, one per course block:

1. **Conditional mean:** Is there more short-horizon autocorrelation (momentum) in the boom phase than in calm periods, as bubble theories predict?
2. **Conditional variance:** How do GARCH persistence, the leverage effect (GJR γ) and the level of volatility compare between the two booms in "event time" since the boom started?
3. **Conditional tails:** Do GARCH-based and CAViaR 1% / 5% VaR forecasts pass Kupiec and Christoffersen backtests in both eras, and did failures cluster before the 2000 peak?

We explicitly **do not** try to predict whether AI is a bubble or when it ends. We compare risk profiles.

## 2. Data

Daily adjusted close prices from Yahoo Finance (`yfinance`), daily log returns in %.

| Era | Sample | Boom start | Stocks | Benchmarks |
|---|---|---|---|---|
| Dot-com | 1995-01-01 to 2002-12-31 | 9 Aug 1995 (Netscape IPO) | CSCO, INTC, ORCL, MSFT, QCOM | Nasdaq-100 (^NDX), S&P 500 (^GSPC) |
| AI | 2020-01-01 to today | 30 Nov 2022 (ChatGPT) | NVDA, AMD, AVGO, MSFT, SMH (ETF) | Nasdaq-100, S&P 500 |

MSFT appears in both eras and acts as a natural "control" stock. Descriptive statistics (Block 01): mean, volatility, skewness, kurtosis, Jarque-Bera, ACF of returns and squared returns.

## 3. Methods

| Block | Model | What we compare |
|---|---|---|
| 02/03 Conditional mean | AR(p) / ARMA(p,q) chosen by BIC, Ljung-Box; rolling AR(1) coefficient; optional predictive regression of returns on lagged market return or volume | Autocorrelation / momentum in boom vs. other periods |
| 04 Conditional variance | GARCH(1,1) and GJR-GARCH(1,1) with Student-t errors, AR(1) mean | α, β, γ, persistence, half-life, unconditional vol, ν (tail thickness) |
| 05 Conditional tails | Rolling one-day 1% / 5% VaR from GJR-GARCH-t; CAViaR (Engle & Manganelli 2004, symmetric absolute value and asymmetric slope); historical simulation as naive benchmark | VaR paths, especially in the 12 months before the 2000 peak and today |
| 06 Backtesting | Kupiec unconditional coverage, Christoffersen independence and conditional coverage; quantile (tick) loss | Which models fail, when, and whether failure patterns match across eras |

Estimation: expanding or rolling window (e.g. 1,000 days), refit monthly, one-step-ahead forecasts. Main comparisons are done in **event time** (trading days since boom start) so the two eras are aligned.

## 4. Expected results (hypotheses)

* H1: Volatility persistence is high in both eras (α+β ≈ 0.98–0.99), but the dot-com boom shows a **rising volatility level** in the final 12 months before the peak (Schwert 2002).
* H2: The leverage effect is weaker during booms than in normal times, because rallies also come with high volatility.
* H3: VaR models estimated in calm boom phases under-predict losses in the crash; violation clustering (Christoffersen test failing) precedes the 2000 peak.
* Any outcome is informative: "AI looks like 1997, not 1999" is as valid a finding as "AI looks like 1999".

## 5. Main caveats

* **No crash yet for AI:** we can only compare the boom phase; the crash backtest exists only for 2000–2002.
* **Survivorship bias:** dot-com sample uses surviving large caps (CSCO, INTC, ORCL, MSFT, QCOM), not the firms that went bankrupt. Index results (^NDX) partly address this.
* **Different market structure:** decimalisation (2001), ETFs, options volume and index concentration differ between eras.
* **Choice of dates:** boom start / peak dates are conventions; we will run robustness checks with alternative dates.

## 6. Key literature (to be extended)

* Engle (1982), *Econometrica*: ARCH.
* Bollerslev (1986), *Journal of Econometrics*: GARCH.
* Glosten, Jagannathan & Runkle (1993), *Journal of Finance*: GJR-GARCH.
* Engle & Manganelli (2004), *JBES*: CAViaR.
* Kupiec (1995), *Journal of Derivatives*; Christoffersen (1998), *International Economic Review*: VaR backtests.
* Schwert (2002), *Journal of Monetary Economics*: "Stock volatility in the new millennium: how wacky is Nasdaq?"
* Ofek & Richardson (2003), *Journal of Finance*: "DotCom mania".
* Pástor & Veronesi (2006), *Journal of Financial Economics*: "Was there a Nasdaq bubble in the late 1990s?"
* Phillips, Wu & Yu (2011), *International Economic Review*: explosive behaviour in the Nasdaq.
* Greenwood, Shleifer & You (2019), *Journal of Financial Economics*: "Bubbles for Fama".
* Course readings: Sahiner (2022) on GARCH forecasting with rolling windows; Merlo, Petrella & Raponi (2021) on joint VaR/ES quantile regression.

## 7. Timeline

| Week | Date | Milestone |
|---|---|---|
| 1 | by 15 Dec 2026 | Proposal, data pipeline, first GARCH comparison, **consultation (15 Dec)**, register for final presentation |
| 2 | 16–22 Dec | Descriptives and conditional-mean block (ARMA, rolling AR(1)) |
| 3 | 23 Dec – 2 Jan | GARCH block final; rolling VaR and CAViaR |
| 4 | 3–8 Jan 2027 | Backtests, robustness, figures; write results |
| 5 | 9–12 Jan | Final text, proofreading; **paper due 12 Jan 2027, 23:59** |
| 6 | 13–17 Jan | Slides; **due 17 Jan, 23:59**; presentation 19 Jan |

## 8. Open questions for the advisor

See [`advisor_meeting_2026-12-15.md`](advisor_meeting_2026-12-15.md).
