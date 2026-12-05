# Data sources

All data comes from the World Bank's World Development Indicators (WDI) API, downloaded by `fetch_data.py` into `data/nepal_education_wb.csv`. The WDI education series are compiled by the UNESCO Institute for Statistics (UIS).

Countries: Nepal (NPL), India (IND), Bangladesh (BGD), Sri Lanka (LKA), Pakistan (PAK), Bhutan (BTN).

| Code | Indicator | Used for |
|---|---|---|
| `SE.ADT.LITR.MA.ZS` | Literacy rate, adult male (% of males ages 15 and above) | Literacy chart, South Asia chart |
| `SE.ADT.LITR.FE.ZS` | Literacy rate, adult female (% of females ages 15 and above) | Literacy chart, South Asia chart |
| `SE.PRM.ENRR` | School enrollment, primary (% gross) | Enrolment chart |
| `SE.PRM.NENR` | School enrollment, primary (% net) | Enrolment chart |
| `SE.SEC.ENRR` | School enrollment, secondary (% gross) | Enrolment chart |
| `SE.ENR.PRSC.FM.ZS` | School enrollment, primary and secondary (gross), gender parity index (GPI) | Gender parity chart |

## File format

One row per country, indicator and year (years with no value are left out):

```
country_code,country,indicator,year,value
NPL,Nepal,SE.ADT.LITR.FE.ZS,2019,59.41
```

The analysis drops years before 1980 (only a single 1970 value exists before that).

## Definitions

- **Gross enrolment ratio:** all pupils enrolled at a level, of any age, divided by the population of the official age for that level. It can exceed 100% when over-age or repeating pupils are enrolled.
- **Net enrolment rate:** pupils of the official age enrolled at that level, divided by the population of that age. It cannot exceed 100%.
- **Gender parity index (GPI):** the female value divided by the male value. 1 means parity; below 1 favours boys, above 1 favours girls.

## Links

- World Bank WDI: <https://data.worldbank.org/>
- API documentation: <https://datahelpdesk.worldbank.org/knowledgebase/topics/125589>
- UNESCO UIS: <https://uis.unesco.org/>
