# FIN 3318 - Short Sale Module

## Project Overview

This folder contains the Short Sale module for FIN 3318 Investment Analysis.
Materials include numerical examples, a solution notebook, a standalone slide deck,
WordPress-ready HTML, and video walkthrough notes.

## Tech Stack

| Layer | Tool |
|---|---|
| Code & notebooks | Python (Jupyter via VS Code) |
| AI assistance | Claude (Claude Code CLI) / OpenAI Codex |
| Video creation | VS Code screen recording or Antigravity |
| Video hosting | School Yuja account |
| Web delivery | School WordPress site |
| Version control | Git (this repo) |

## Module Topic

**Short Sale** - mechanics, margin requirements, profit/loss calculations,
return on margin, and margin calls.

## Folder Structure

```
fin3318/
+-- .gitignore
+-- short-sale/
|   +-- CLAUDE.md
|   +-- notebooks/
|   |   +-- 01_short_sale.ipynb
|   +-- reading/
|   |   +-- 01_short_sale.md
|   +-- scripts/
|   |   +-- render_notebook_to_wordpress.py
|   +-- slides/
|   |   +-- 01_short_sale_slides.html
|   |   +-- abc_pnl_chart.png
|   |   +-- xyz_pnl_chart.png
|   +-- videos/
|   |   +-- scripts/
|   |       +-- 01_short_sale_script.md
|   +-- wordpress/
|       +-- 01_short_sale.html
```

## Coding Conventions

- All numerical examples must use **realistic but round numbers** for pedagogy.
- Every notebook must contain: (1) concept summary, (2) worked example, (3) solution, (4) practice problem.
- Use `matplotlib` / `plotly` for charts; prefer `plotly` when interactive output is needed.
- Keep dependencies minimal: `numpy`, `pandas`, `scipy`, `matplotlib`, `plotly`.
- Python 3.10+.

## Claude Workflow Guidelines

- When asked to build a new module: scaffold the notebook first, then fill in examples.
- Numerical answers should be shown step-by-step, matching how a student would solve by hand.
- When generating practice problems, vary parameters but keep the same template structure.
- Do not add extra dependencies beyond the approved stack without asking.
- Video scripts should match the notebook walkthrough section-by-section.

## Deployment Notes

- Notebooks export to HTML via `jupyter nbconvert` for WordPress embedding.
- Yuja video links are embedded in WordPress pages using Yuja's LTI/iframe embed code.
- Keep all student-facing files in `slides/` or `wordpress/` - raw notebooks stay in `notebooks/`.
