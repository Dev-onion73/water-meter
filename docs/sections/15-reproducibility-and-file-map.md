# 15. Reproducibility and file map

[Main report](../REPORT.md) · [Documentation index](../README.md)

The public evidence tree is `.results/`. The documentation tree is `docs/`. The old symlink view is in `.dump/results-pre-paper` and is not public.

Key files:

- `.results/numbers/acoustic/240_*` — 240 mm results.
- `.results/numbers/acoustic/600_*` — 600 mm results.
- `.results/numbers/acoustic/convergence.csv` — gate table.
- `.results/numbers/acoustic/contact-240.csv` and `contact-600.csv` — contact matrix.
- `.results/numbers/antenna/` — selected openEMS JSON.
- `.results/numbers/physics/` — RF and acoustic calculations.
- `.results/numbers/energy/` — corrected energy budgets.
- `.results/figures/` — publication figures.
- `.results/webviews/` — offline interactive pages.
- `.results/techstack/` — code that produced the numbers.
- `.results/reports/` — selected source reports.
- `.results/Survey/` — cited literature and patents.

The `.results` tree contains real files. It contains no symlinks. Every Markdown link is relative and resolves in the GitHub UI.

---
