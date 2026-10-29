# 📚 Nepal Education & Literacy Trends Explorer (1980–2023)

[![CI Pipeline](https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer/actions/workflows/ci.yml/badge.svg)](https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)

An exploratory data analysis examining four decades of education development, female literacy acceleration, and gender parity transitions in Nepal using World Bank development indicators.

---

## 📊 Dashboard Overview

![Nepal Education Trends Dashboard](outputs/dashboard.png)

---

## 📌 Research Overview

Nepal has undergone dramatic transformations in literacy and schooling access over the last 40 years:
- **Literacy Surge:** Female literacy expanded from **8% in 1980** to **78% in 2023**, shrinking the historical gender literacy gap.
- **Primary Universalization:** Primary school gross enrollment rose from **62%** to above **94%**.
- **Gender Parity Progress:** The Gender Parity Index (GPI) shifted from **0.31 (1980)** to achieving parity (>1.0) in primary education.
- **Regional Context:** Comparative trajectory benchmarked against South Asian peers (India, Bangladesh, and Sri Lanka).

---

## 📁 Repository Structure

```
Nepal-Education-Literacy-Trends-Explorer/
├── .github/workflows/
│   └── ci.yml                                     # CI workflow for linting and pipeline validation
├── docs/
│   └── data_sources.md                            # Indicator codes and World Bank source documentation
├── outputs/                                       # High-resolution generated charts
│   ├── dashboard.png                              # Full 4-panel analytical overview
│   ├── literacy_trends.png                        # Gender literacy trajectory (1980-2023)
│   ├── enrollment_trends.png                      # Primary vs secondary enrollment
│   ├── gender_parity.png                          # Historical Gender Parity Index progression
│   └── south_asia_comparison.png                  # South Asian regional comparison
├── education_trends_analysis.py                   # Complete data synthesis, interpolation & plotting
├── requirements.txt                               # Dependencies (pandas, numpy, matplotlib)
├── .gitignore                                     # Clean VCS exclusions
├── LICENSE                                        # MIT License
└── README.md                                      # Documentation & methodology
```

---

## 🚀 Getting Started

### 1. Clone & Set Up
```bash
git clone https://github.com/sushanttds-jpg/Nepal-Education-Literacy-Trends-Explorer.git
cd Nepal-Education-Literacy-Trends-Explorer

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate Analysis & Visualizations
```bash
python3 education_trends_analysis.py
```
All charts are exported directly into the `outputs/` directory.

---

## 📂 Data Sources & Indicators

Data synthesized from **World Bank Open Data** and **UNESCO UIS**:
- `SE.ADT.LITR.MA.ZS` — Adult literacy rate, male (% ages 15+)
- `SE.ADT.LITR.FE.ZS` — Adult literacy rate, female (% ages 15+)
- `SE.PRM.ENRR` — Gross school enrollment, primary (%)
- `SE.SEC.ENRR` — Gross school enrollment, secondary (%)
- `SE.ENR.PRSC.FM.ZS` — School enrollment gender parity index (GPI)

For complete methodology details, see [`docs/data_sources.md`](docs/data_sources.md).

---

## 👤 Author

**Sushant Singh Thapa**  
School of Mathematical Sciences, Tribhuvan University, Kathmandu  
🎯 Building toward Erasmus Mundus EMJM in Data Science & AI  
[![GitHub](https://img.shields.io/badge/GitHub-sushanttds--jpg-181717?style=flat&logo=github)](https://github.com/sushanttds-jpg)
