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
| `Obsidian_context_vault/` | course notes and project overview |

## Paper: Overleaf and GitHub

- `paper/` is tracked by **two** git repos: this GitHub repo (`main`) and the TUM Overleaf project (`master`). The team edits the paper in Overleaf.
- Locally, the Overleaf repo is used with `git overleaf <command>` from the repo root (its git data is in `.git/overleaf-paper`). Plain `git` is GitHub.
- Always **pull both** before a change and **push both** after it: `git overleaf pull` + `git pull`, then commit and push in each.
- Layout: `main.tex` includes `content_folder/` (0_Abstract to 6_Conclusion), `front_and_back_matter/` (title page, abbreviations, appendix, AI declaration), `bib/` (one `.bib` per section with sources) and `figures/`.
- Write abbreviations as `\ac{VaR}` and define them in `front_and_back_matter/abbreviations.tex`; start appendices with `\appendixsection{Title}`.

## Style guide for figures

- Use matplotlib, following the existing style in `src/salp_plot_prices.py`.
- Colours, in this order: `#257de0`, `#f47230`, `#00b894`, `#f2a600`, `#ee7fac`, `#008a17`, `#6a4ce2`. Text `#191919`, secondary text `#666666`, grid `#e6e6e6`. Mark July 2026 with a light red band (`#ec4647`, alpha 0.1).
- No top/right spines, light horizontal grid only, legend without frame, axis labels with units.
- No title inside the figure in the paper: the LaTeX `\caption` is the title.
- Save to `results/figures/` and copy the figure used in the paper to `paper/figures/` (Overleaf only sees `paper/`). Prefer PDF; PNG at 300 dpi otherwise.
