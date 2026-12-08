# Project consultation: 15 Dec 2026 (30 min, Zoom)

Slot: _[fill in when we receive it]_ · Advisor: Dr. Sara Boni

## Before the meeting (checklist)

- [ ] Everyone has read `docs/proposal.md` and agrees on the research question
- [ ] Run `python src/data.py` and `python src/garch_comparison.py` on real data
- [ ] Put the volatility figure (`results/figures/conditional_vol.png`) and the GJR table on 1–2 slides to share on screen
- [ ] Register for the final presentation (deadline 15 Dec)
- [ ] Decide who presents which part in the meeting (5 min pitch, rest questions)

## Agenda (30 min)

1. 5 min: pitch: question, data, methods per block, first GARCH result
2. 15 min: our open questions (below)
3. 5 min: scope and expectations for the 30-page paper
4. 5 min: next steps and deadlines

## Questions for the advisor

**Scope and framing**
1. Is a two-era comparison (dot-com vs. AI) a good fit for the seminar, or should we narrow it, e.g. to VaR backtesting around one AI sell-off (DeepSeek, 27 Jan 2025)?
2. Since there has been no AI crash, is a comparison of risk profiles (no crash prediction) acceptable as the contribution?
3. Should all three blocks (mean, variance, tails) get equal weight, or is it fine to focus on volatility and VaR with the conditional mean as a shorter section?

**Data**
4. Is Yahoo Finance data acceptable, or should we use a university source (Refinitiv/Datastream, CRSP via WRDS) to handle delisted dot-com firms and survivorship bias?
5. Individual stocks, indices or both? How many series are enough?
6. Daily data only, or should we include intraday / realised volatility?

**Methods**
7. Which CAViaR specifications does she expect (SAV, asymmetric slope, indirect GARCH)? Is a Python implementation via our own quantile-loss optimisation fine?
8. Rolling vs. expanding window for the VaR forecasts, and which window length?
9. Besides Kupiec and Christoffersen, should we add the Dynamic Quantile test or a loss-based comparison (Diebold-Mariano on tick loss)?
10. Is aligning the eras in "event time" since the boom start a reasonable design? Which dates would she use?

**Formalities**
11. Confirm deadlines: paper 12 Jan 2027 23:59, slides 17 Jan 23:59, presentation 19 Jan.
12. Should code be submitted (e.g. GitHub link) together with the paper? Any citation style or template?
13. How is the grade split between paper and presentation?

## Notes from the meeting

_(write here during the call)_
