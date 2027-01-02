# Literature review

One CSV per subsection of the Related Literature chapter (`paper/sections/02_literature.tex`):

| File | Subsection |
|---|---|
| `2-1_concentration_and_tail_risk.csv` | 2.1 Concentration and Tail Risk |
| `2-2_risk_based_exposure_rules.csv` | 2.2 Risk-Based Exposure Rules |
| `2-3_forecasting_econometric_vs_ml.csv` | 2.3 Forecasting Volatility and VaR: Econometric vs ML Models |

All three files have the same columns. One row per paper. `literature_review.ipynb` reads them with pandas.

| Column | Content | Example |
|---|---|---|
| `apa_in_text` | APA in-text citation (includes the year) | `Engle & Manganelli (2004)`; three or more authors: `Moreira et al. (2017)` |
| `title` | Full title | |
| `journal` | Journal, publisher or website | `Journal of Business & Economic Statistics` |
| `doi_or_url` | DOI without `https://doi.org/`, otherwise a link | |
| `bibtex_key` | Key in `paper/references.bib`; empty = not in the bib yet | `engle2004caviar` |
| `method_and_data` | Models and sample, one line | `CAViaR; S&P 500, 1986-1999, daily` |
| `key_findings` | Main result, one or two sentences | |
| `use_in_our_paper` | What it supports in our argument | |
| `status` | `to read`, `read`, `cited` | |
| `notes` | Anything else | |

Full author lists, volume and pages live in `paper/references.bib`.

Rules: keep commas inside a field in double quotes (`"Title, with comma"`). Once a paper is cited, add it to `paper/references.bib` and fill in `bibtex_key`.
