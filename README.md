# 101 trusts had a gap of at least 20 points in both cancer surveys

Prepared for Perci Health by Rounak Das, 16 December 2026

Across 102 trusts, patients answered two different questions about support with side effects. In 101, information on immediate effects scored at least 20 percentage points above discussions of longer-term effects in both 2024 and 2025. The largest sustained gap was 41.8 points at West Hertfordshire Teaching Hospitals NHS Trust. The comparison suggests where to ask about follow-up support.

## Data and checks

Pulled on 16 December 2026.

- [2025 national survey · trust workbook](https://www.ncpes.co.uk/wp-content/uploads/2026/07/DT1.1-NCPES25_Excel-Data-Table_Trust_Final.xlsx)
- [Survey publisher](https://www.ncpes.co.uk/latest-local-results/)

On the Year on year scores sheet, compare information about support for immediate side effects (Q46) with definitely being able to discuss managing longer-term effects (Q48). Subtract Q48 from Q46 for each year before rounding. Require 100 answers per question in both years to reduce small-sample variation.

Rank by the smaller of the two yearly percentage-point gaps, rounded to one decimal. Use trust code to break ties.

The questions, respondents and thresholds for positive answers differ. These are unadjusted trust scores, not a measure of change in the same people, insurance coverage, need for treatment or trust performance.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python -m pip install openpyxl==3.1.5
python analyse.py
python render.py
```

The first command installs the spreadsheet reader used for workbook sources. The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
