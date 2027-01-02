# AGENTS.md

Seminar project *Data Science in Finance* (TUM, WS 2026/27): risk models for the July 2026 loss of Situational Awareness LP. Details in [README.md](README.md).

## Structure

| Folder | Content |
|---|---|
| `src/` | Python scripts (data download, plots) |
| `notebooks/` | analysis notebooks |
| `data/` | `raw/` 13F holdings, `processed/` prices and returns |
| `results/` | `figures/` and `tables/` produced by the code |
| `paper/` | LaTeX source of the seminar paper (see below) |
| `literature_review/` | literature review: one CSV of papers per subsection of chapter 2 (columns in `literature_review/README.md`) |
| `Obsidian-DS-Finance/` | course notes and project overview |

## Paper: Overleaf and GitHub

- `paper/` is tracked by **two** git repos: this GitHub repo (`main`) and the TUM Overleaf project (`main`, https://sharelatex.tum.de/git/6b27c5704f2c12a994413787). The team edits the paper in Overleaf.
- Locally, the Overleaf repo is used with `git overleaf <command>` from the repo root (its git data is in `.git/overleaf-paper`). Plain `git` is GitHub.
- Always **pull both** before a change and **push both** after it: `git overleaf pull` + `git pull`, then commit and push in each.
- Layout: `main.tex` loads `preamble.tex` and `sections/` (`00_titlepage`, `00_abstract`, `01_introduction` to `07_conclusion`, `99_appendix`); sources go in `references.bib`, cited with natbib (`\citet{key}`, `\citep{key}`, style `plainnat`; not biblatex), figures in `figures/`.
- Abbreviations: acronym package. Define them in `sections/00_lists.tex` with `\acro{VaR}{Value-at-Risk}` and write `\ac{VaR}` in the text (`\acp` plural, `\acs` in headings and captions); never type "Value-at-Risk (VaR)" by hand.
- Use the helpers from `preamble.tex`: `\todo{...}` for open points, `\hyp{H1}{...}` for hypotheses, `\figplaceholder{...}` until a figure exists; cross-reference with `\cref`.

## Style guide for figures

- Use matplotlib, following the existing style in `src/salp_plot_prices.py`.
- Colours, in this order: `#257de0`, `#f47230`, `#00b894`, `#f2a600`, `#ee7fac`, `#008a17`, `#6a4ce2`. Text `#191919`, secondary text `#666666`, grid `#e6e6e6`. Mark July 2026 with a light red band (`#ec4647`, alpha 0.1).
- No top/right spines, light horizontal grid only, legend without frame, axis labels with units.
- No title inside the figure in the paper: the LaTeX `\caption` is the title.
- Save to `results/figures/` and copy the figure used in the paper to `paper/figures/` (Overleaf only sees `paper/`). Prefer PDF; PNG at 300 dpi otherwise.
