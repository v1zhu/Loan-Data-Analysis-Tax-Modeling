# Loan Data Analysis & Tax Modeling

An end-to-end analysis of a Lending Club-style loan dataset combining data cleaning, statistical hypothesis testing, progressive tax-bracket financial modeling, and an investigation of Simpson's Paradox in lending patterns.

Built for DSC 80 (The Practice of Data Science) at UC San Diego.

## What it does

Starting from raw, messy loan records, this project cleans the data, explores relationships between loan variables, rigorously tests a missingness mechanism, models each borrower's true disposable income using real federal and state tax law, and investigates whether aggregate lending trends can mislead when subgroups are ignored.

## Features

- **Data cleaning** — normalizes inconsistent employment title text (e.g., abbreviations like "RN" → "registered nurse"), parses loan term strings into numeric months, and computes each loan's term-end date.
- **Correlation analysis** — computes pairwise Pearson correlations between loan variables.
- **Interactive visualization** — a Plotly boxplot of interest rate vs. credit score, segmented by loan term length.
- **Missingness mechanism testing** — a custom-built permutation test investigating whether borrowers who included a personal statement received systematically different interest rates, rather than assuming the field is missing at random.
- **Progressive tax-bracket calculator** — computes federal and state income tax owed using real marginal tax bracket logic (not a flat rate), built from scratch.
- **Messy data cleaning** — parses a raw state tax table with merged cells, percentage strings, and dollar-formatted limits into a clean, usable format.
- **Cross-dataset merging** — reconciles inconsistent state naming conventions between the loan dataset and tax dataset using a JSON-based mapping.
- **Disposable income modeling** — computes each borrower's true disposable income after federal and state tax obligations.
- **Simpson's Paradox detection** — a general-purpose function that detects when a subgroup-level trend (e.g., interest rates by employment type, split by verification status) reverses when aggregated overall, validated against a real example in the data (nurses vs. teachers).

## Tech stack

- **Python**
- **Pandas** / **NumPy** — data wrangling and numerical computation
- **Plotly** — interactive visualization
- Custom permutation testing (no external stats library dependency)

## Project structure

```
proj2/
├── project.py               # Core analysis logic (all functions)
├── project.ipynb             # Notebook walkthrough with explanations and testing
├── project-validation.py     # Validation/testing script
├── data/                     # Raw loan and tax datasets
├── imgs/                     # Saved output visualizations
└── .OTTER_LOG                  # Autograder log (Otter Grader)
```

## How the analysis works

1. **Clean** raw loan data — normalize text fields, parse terms, compute derived dates.
2. **Explore** relationships between loan variables via correlation analysis and visualization.
3. **Test** whether the presence of a personal statement is associated with different interest rates, using a permutation test to characterize the missingness mechanism.
4. **Model** federal and state income tax using real progressive bracket structures.
5. **Merge** loan data with cleaned state tax data via a state-name mapping.
6. **Compute** each borrower's disposable income after taxes.
7. **Detect** Simpson's Paradox — check whether subgroup-level patterns reverse once aggregated.

## Notes

This analysis was built and validated against the course's autograder (Otter Grader) to ensure correctness across edge cases in data cleaning, tax calculation, and statistical testing.
