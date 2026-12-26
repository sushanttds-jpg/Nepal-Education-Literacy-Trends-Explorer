# Nepal Education & Literacy Trends (1981–2024)

[![CI Pipeline](https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer/actions/workflows/ci.yml/badge.svg)](https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)

How literacy, school enrolment and the gender gap in education changed in Nepal over four decades, using the World Bank's World Development Indicators, with a comparison against five South Asian neighbours.

![Nepal education dashboard](outputs/dashboard.png)

## Findings

Every number below is printed by the script from `data/nepal_education_wb.csv`.

1. **Women's literacy rose from 9.2% (1981) to 59.4% (2019).** Men's went from 31.7% to 79.8%. The gap first *widened*, to 31.8 points in 1991, because men's literacy rose faster at first. It has since narrowed to 20.3 points, because women's literacy gained 42 points after 1991 against 30.5 for men (1.50 against 1.09 points a year).
2. **Girls caught up with boys in school before women caught up in literacy.** The gender parity index of enrolment went from 0.36 in 1981 to 1.0 in 2010, peaked at 1.06 in 2016, then fell back to 0.95 by 2022, a drop of 0.10 in six years. That recent drop is worth a closer look; this project does not explain it.
3. **Secondary enrolment rose from 17.7% to 90.4%** (gross, 1981 to 2024).
4. **Primary gross enrolment has been above 100% since 1989**, peaking at 152% in 2011. That is not an error: gross enrolment counts over-age and repeating pupils too. Net enrolment, which counts only children of official primary age, reached about 96–100% in the 2010s.
5. **In South Asia, Nepal has the third-lowest women's literacy of the six countries shown** (59% against 92% in Sri Lanka and 49% in Pakistan). Nepal's latest figure is from 2019 and most others are from 2021–2024, so Nepal's position may have changed since.

## Charts

| | |
|---|---|
| ![Literacy](outputs/literacy_trends.png) | ![Literacy gap](outputs/literacy_gap.png) |
| ![Enrolment](outputs/enrollment_trends.png) | ![Gender parity](outputs/gender_parity.png) |
| ![South Asia](outputs/south_asia_comparison.png) | |

The numbers behind the charts are saved as CSV files in `outputs/tables/`.

## Run it

```bash
git clone https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer.git
cd Nepal-Education-Literacy-Trends-Explorer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 education_trends_analysis.py
```

The charts are saved to `outputs/` and the key numbers are printed. To run the tests:

```bash
python3 -m unittest discover tests
```

To download the latest World Bank data (this replaces the CSV, so the numbers above may change):

```bash
python3 fetch_data.py
```

## Data

Source: [World Bank World Development Indicators](https://data.worldbank.org/), which takes its education figures from the UNESCO Institute for Statistics. Indicator codes and definitions are in [`docs/data_sources.md`](docs/data_sources.md).

Things to know before reusing the numbers:

- **Literacy is measured rarely.** There are only eight Nepal data points (census and survey years: 1981, 1991, 2001, 2008, 2011, 2016, 2017, 2019). The charts mark them as dots; the lines between them are straight joins, not yearly data.
- **No literacy figure after 2019** is in the World Bank data for Nepal yet. Nepal's 2021 census reports literacy for ages 5 and over, which is a different measure from the adult (15+) rate used here.
- **Gross vs net enrolment.** Gross enrolment can be above 100%; net cannot. Net primary enrolment has gaps (no data for 1989–1998).
- **Gender parity index** here is gross enrolment of girls divided by that of boys, primary and secondary combined.

## Project structure

```
├── data/nepal_education_wb.csv      World Bank data (Nepal + 5 neighbours), long format
├── fetch_data.py                    Downloads the data from the World Bank API
├── education_trends_analysis.py     Summary numbers and charts
├── tests/                           Tests for the data, the analysis functions and fetch_data.py
├── outputs/                         Generated charts and tables/ (CSV)
└── docs/data_sources.md             Indicator definitions
```

## Author

**Sushant Singh Thapa**, School of Mathematical Sciences, Tribhuvan University, Kathmandu
[![GitHub](https://img.shields.io/badge/GitHub-sushanttds--jpg-181717?style=flat&logo=github)](https://github.com/sushanttds-jpg)
