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
| `id` | Running number within the file | `1` |
| `apa_in_text` | APA in-text citation | `Engle & Manganelli (2004)`; three or more authors: `Moreira et al. (2017)` |
| `authors_full` | All authors, `Last, F.` separated by `;` | `Engle, R. F.; Manganelli, S.` |
| `year` | Publication year | `2004` |
| `title` | Full title | |
| `journal_or_venue` | Journal, conference, publisher or website | `Journal of Business & Economic Statistics` |
| `publication_type` | `article`, `working paper`, `book`, `report`, `news`, `regulation` | |
| `peer_reviewed` | `yes` / `no` | |
| `doi` | DOI without the `https://doi.org/` prefix | |
| `url` | Link, if there is no DOI | |
| `bibtex_key` | Key in `paper/references.bib` | `engle2004caviar` |
| `in_references_bib` | `yes` / `no` | |
| `paper_section` | Where we cite it | `2.3`, `4.2` |
| `research_question` | What the paper asks, one sentence | |
| `data_and_sample` | Assets, period, frequency | `S&P 500, 1986-1999, daily` |
| `method` | Models or approach | `CAViaR, quantile regression` |
| `key_findings` | Main result, one or two sentences | |
| `relevance_1_to_3` | 3 = must cite, 2 = useful, 1 = background | |
| `use_in_our_paper` | What it supports in our argument | |
| `quote_or_page` | Page or short quote we want to use | `p. 370` |
| `status` | `to read`, `read`, `cited` | |
| `added_by` | Initials | |
| `notes` | Anything else | |

Rules: keep commas inside a field in double quotes (`"Title, with comma"`). Once a paper is cited, add it to `paper/references.bib` and set `in_references_bib` to `yes`.
