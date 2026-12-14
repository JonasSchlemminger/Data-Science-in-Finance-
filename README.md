# Data Science in Finance: AI boom vs. dot-com bubble

Seminar project for **Data Science in Finance** (TUM School of Management, WS 2026/27).

**Research question:** Do AI-era technology stocks show the same conditional mean, volatility and tail-risk patterns as tech stocks in the dot-com boom, and do standard risk models behave the same way?

* Proposal: [`docs/proposal.md`](docs/proposal.md)
* Consultation prep (15 Dec 2026): [`docs/advisor_meeting_2026-12-15.md`](docs/advisor_meeting_2026-12-15.md)
* Alternative topic, Situational Awareness LP (data prep only): [`docs/salp_alternative.md`](docs/salp_alternative.md), code in `src/salp_*.py`

## Deadlines

| What | When |
|---|---|
| Project consultation (Zoom, 30 min) | 15 Dec 2026 |
| Register for final presentation | 15 Dec 2026 |
| Seminar paper (max. 30 pages, English) | 12 Jan 2027, 23:59 |
| Presentation slides | 17 Jan 2027, 23:59 |
| Final presentations | 19 Jan 2027 |

## Repository structure

```
docs/            proposal and meeting notes
src/
  config.py      tickers, sample periods, boom start/peak dates
  data.py        download daily prices from Yahoo Finance -> data/raw/prices.csv
  garch_comparison.py  AR(1)-GARCH / GJR-GARCH (Student-t) for both eras + plot
data/raw/        downloaded data (not committed, recreate with src/data.py)
results/
  figures/       plots for the paper
  tables/        parameter tables (CSV)
notebooks/       exploratory notebooks
paper/           LaTeX / Overleaf export of the paper
Obsidian_context_vault/  course notes (lectures 01–06) + project overview; open the folder as a vault in Obsidian
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/data.py               # download prices (needs internet)
python src/garch_comparison.py   # fit models, writes results/tables + results/figures
```

`python src/garch_comparison.py --synthetic` runs the same pipeline on simulated data (no internet), to check the setup works.

## Roadmap

- [x] Project structure, data download, first GARCH / GJR-GARCH comparison
- [ ] Descriptive statistics (Block 01): moments, Jarque-Bera, ACF of r and r²
- [ ] Conditional mean (Block 02/03): ARMA by BIC, Ljung-Box, rolling AR(1)
- [ ] Rolling one-step 1% / 5% VaR from GJR-GARCH-t and historical simulation
- [ ] CAViaR (SAV and asymmetric slope)
- [ ] Backtests (Block 06): Kupiec, Christoffersen, tick loss
- [ ] Robustness: alternative boom dates, window lengths
- [ ] Write paper and slides

## Team workflow

* Work on a branch per task (`git checkout -b garch-var`), open a pull request, let one teammate review, then merge into `main`.
* Don't commit raw data; commit code, final figures and tables.
