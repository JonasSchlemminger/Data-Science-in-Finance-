# Data Science in Finance: What if Situational Awareness had a risk department?

Seminar project for **Data Science in Finance** (TUM School of Management, WS 2026/27).

**Research question:** In July 2026 the AI-focused hedge fund Situational Awareness LP (SALP) lost about 67% net. What would the course's risk models (HS250, GARCH-N/t, CAViaR) have shown on 1 July 2026, and would simple risk rules built on them (VaR limit, volatility targeting) have limited the July loss?

* Project spec: [`docs/salp_alternative.md`](docs/salp_alternative.md)
* Consultation (15 Dec 2026), prep and notes: [`docs/advisor_meeting_2026-12-15.md`](docs/advisor_meeting_2026-12-15.md)
* Descriptive notebook: [`notebooks/salp_00_data_overview.ipynb`](notebooks/salp_00_data_overview.ipynb) (HTML export next to it)
* Risk models, backtests, ML volatility and risk-rule simulation: branch `salp-risk-models` (not merged yet)

## Deadlines

| What | When |
|---|---|
| Project consultation (Zoom, 30 min) | 15 Dec 2026 (done) |
| Register for final presentation | 15 Dec 2026 |
| Seminar paper (max. 30 pages, English) | 12 Jan 2027, 23:59 |
| Presentation slides | 17 Jan 2027, 23:59 |
| Final presentations | 19 Jan 2027 |

## Repository structure

```
docs/            project spec, meeting notes, screenshots (docs/figures/)
src/
  config.py           shared paths
  salp_config.py      13F file, sample dates, excluded tickers
  salp_prices.py      download daily prices for the 13F long book + data checks
  salp_plot_prices.py price plots -> results/figures/salp_prices_*.png
data/
  raw/           13F holdings (committed); price downloads are not committed
  processed/     long-book prices, returns, weights, portfolio returns
results/
  figures/       plots for the paper
  tables/        tables (CSV)
notebooks/       analysis notebooks (salp_00 ...)
paper/           LaTeX source of the paper, synced with the TUM Overleaf project
Obsidian-DS-Finance/  course notes (lectures 01–06) + project overview; open the folder as a vault in Obsidian
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/salp_prices.py        # download prices and run data checks (needs internet)
python src/salp_plot_prices.py   # price plots
```

Then run `notebooks/salp_00_data_overview.ipynb`.

## Roadmap

- [x] Holdings from the 13F (30 Jun 2026), prices, data checks
- [x] Descriptive statistics of the long book (Notebook 00)
- [x] Consultation with Dr. Boni, topic approved
- [ ] Merge risk models: HS250, GARCH-N/t, GJR-GARCH, CAViaR (branch `salp-risk-models`)
- [ ] Backtests: Kupiec, Christoffersen, quantile loss
- [ ] Risk-rule simulation 1 Jul – 30 Sep 2026 (VaR limit, volatility targeting)
- [ ] Generalise beyond the single fund (advisor feedback)
- [ ] Write paper and slides

## Team workflow

* Work on a branch per task, open a pull request, let one teammate review, then merge into `main`.
* Don't commit raw price downloads; commit code, cleaned inputs, final figures and tables.
