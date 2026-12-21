# Project consultation: 15 Dec 2026 (30 min, Zoom)

Slot: _[fill in when we receive it]_ · Advisor: Dr. Sara Boni

**Topic:** What if Situational Awareness had a risk department?
Follows `notebooks/salp_00_data_overview.ipynb` (HTML export: `notebooks/salp_00_data_overview.html`).

## Before the meeting (checklist)

- [ ] Everyone has read the notebook (HTML export) and agrees on the question and assumptions A1–A7
- [ ] Re-run the notebook on real data (`python src/salp_prices.py`, then run all cells)
- [ ] Check APLD by hand (Yahoo vs 13F implied price on 30 Jun 2026 differs by more than 5%, flagged CHECK MANUALLY)
- [ ] Pick 3–4 figures to share on screen: `salp_nb00_weights.png`, `salp_prices_indexed.png`, `salp_nb00_value_drawdown.png`, `salp_nb00_volatility_clustering.png`
- [ ] Register for the final presentation (deadline 15 Dec)
- [ ] Decide who presents which part in the meeting (5 min pitch, rest questions)

## Agenda (30 min)

1. 5 min: pitch: question, data, assumptions, first numbers, planned models and backtests
2. 15 min: our open questions (below)
3. 5 min: scope and expectations for the 30-page paper
4. 5 min: next steps and deadlines

## Pitch (5 min)

**Question.** In July 2026 the AI-focused hedge fund Situational Awareness LP (Leopold Aschenbrenner) reportedly lost about 67% net in one month and announced a Chief Risk Officer. If the fund had already had a risk department using the course models, would the risk numbers on 30 June 2026 have shown the danger, and would a simple rule based on them ("reduce risk when the forecast gets high") have limited the loss? We do not explain why the loss happened and do not judge the fund.

**Data.**
- Holdings: SEC Form 13F-HR for 30 Jun 2026 (USD 20.24 bn, 99.6% in shares, 23 share positions, 3 option rows left out). The fund reportedly managed more than USD 45 bn in early July, so we model the disclosed stock book, not the whole fund.
- Prices: adjusted daily closes from Yahoo Finance.
- Cleaning: CBRS, WYFI, SHAZ dropped (2.6% of the weight) because their price history is too short; weights rescaled. 20 stocks, common sample 31 Mar 2025 to 11 Dec 2026, 429 daily returns, 314 up to 30 Jun 2026. Weights fixed at 30 Jun values.

**Assumptions (A1–A7).** The fund held exactly the 13F stocks on 30 Jun; only these stocks; only shares; fixed mix; short histories dropped; adjusted Yahoo closes; shorts, leverage, non-US stocks and private stakes are not modelled. The gap to the reported -67% shows how much they mattered.

**First numbers.**

| | |
|---|---|
| Top-2 weight (SNDK, MU) | 57.3% |
| Effective number of stocks | 5.4 of 20 |
| Annualised volatility | 74.7% |
| 5% quantile of the daily return | -8.0% |
| Worst day (5 Nov 2026) | -17.1% |
| Excess kurtosis / Jarque-Bera p | 1.73 / < 0.001 |
| Average pairwise correlation | 0.48 |
| Diversification ratio | 1.24 |
| July 2026 return, no leverage / 1.6x | -32.5% / -49.7% |
| Worst drawdown within July, no leverage / 1.6x | -42.2% / -60.2% |

The rebuilt portfolio reproduces the order of magnitude of the reported loss, so it is a usable test bed for risk rules.

**Plan.**
- Forecast: one-day-ahead 5% VaR for each day from July to September 2026, using only information up to the day before. Parameters estimated once on the training period (up to 30 Jun), forecasts updated daily; a moving window as robustness check.
- Models: HS250 (benchmark), GARCH-N, GARCH-t (extension), Q-L-ARCH(1), CAViaR-SAV.
- Backtests: Kupiec (number of violations), Christoffersen (independence, joint), quantile loss for VaR; MAE, RMSE, QLIKE for volatility.
- Risk rule: walk through July to September day by day with fixed exposure versus a rule that cuts exposure when the VaR forecast rises, calibrated on training data only.

## Questions for the advisor

**Scope and framing**
1. Is a single case study (one fund, one crash month) a good fit for the seminar, and is the "what if" framing (no explanation of the loss) acceptable as the contribution?
2. The test period (Jul–Sep 2026) has about 60 trading days, so a 5% VaR expects about 3 violations. Is that enough for Kupiec and Christoffersen, or should we extend the test period to 11 Dec 2026 or add a pseudo out-of-sample period before July?
3. How much weight should the risk-rule simulation get compared with the forecasting and backtesting part?

**Data and assumptions**
4. Is the 13F snapshot with fixed weights an acceptable proxy for the fund's portfolio, given that shorts, leverage, non-US stocks and private stakes are missing?
5. Should we model leverage (1.6x) and shorts as scenarios, or keep the unlevered long book only?
6. Dropping CBRS, WYFI, SHAZ (2.6%) to get enough history: fine, or should we use substitutes as a robustness check?
7. Is Yahoo Finance data acceptable, or should we use a university source?

**Methods**
8. Is 314 daily returns before 30 Jun enough to estimate GARCH and CAViaR?
9. 5% VaR only, or also 1%?
10. Is our model set (HS250, GARCH-N/t, Q-L-ARCH(1), CAViaR-SAV) what she expects? Is a Python implementation of CAViaR via our own quantile-loss optimisation fine?
11. Estimate once and update daily, or re-estimate on a moving window as the main design?

**Formalities**
12. Confirm deadlines: paper 12 Jan 2027 23:59, slides 17 Jan 23:59, presentation 19 Jan.
13. Should code be submitted (e.g. GitHub link) together with the paper? Any citation style or template?
14. How is the grade split between paper and presentation?

## Open points on our side

- APLD price deviation (CHECK MANUALLY)
- SNDK split after 30 Jun (factor 8, returns unaffected): confirm the split date

## Notes from the meeting

- A single case may only apply to one company: generalise the findings as far as possible (could become a thesis topic).
- Not too many models if the interpretation falls behind; better fewer models, well interpreted.
- Do not repeat seminar content in the paper; standard models need no citation.
- Topic approved.
