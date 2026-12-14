"""Download the World Bank indicators used in this project into data/.

Run this only when you want fresher numbers; the analysis itself reads the
committed CSV, so it works offline and gives the same charts every time.

    python fetch_data.py
"""

import csv
import json
import urllib.request
from pathlib import Path

API = "https://api.worldbank.org/v2/country/{countries}/indicator/{indicator}?format=json&per_page=2000"

# Nepal plus five South Asian neighbours for the comparison chart
COUNTRIES = ["NPL", "IND", "BGD", "LKA", "PAK", "BTN"]

INDICATORS = {
    "SE.ADT.LITR.MA.ZS": "Literacy rate, adult male (% of males ages 15 and above)",
    "SE.ADT.LITR.FE.ZS": "Literacy rate, adult female (% of females ages 15 and above)",
    "SE.PRM.ENRR": "School enrollment, primary (% gross)",
    "SE.PRM.NENR": "School enrollment, primary (% net)",
    "SE.SEC.ENRR": "School enrollment, secondary (% gross)",
    "SE.ENR.PRSC.FM.ZS": "School enrollment, primary and secondary (gross), gender parity index (GPI)",
}

OUT = Path(__file__).resolve().parent / "data" / "nepal_education_wb.csv"


def parse_rows(indicator, rows):
    """Turn the API's rows into flat records, skipping years with no value."""
    return [
        {
            "country_code": r["countryiso3code"],
            "country": r["country"]["value"],
            "indicator": indicator,
            "year": int(r["date"]),
            "value": round(r["value"], 3),
        }
        for r in rows
        if r["value"] is not None
    ]


def fetch(indicator):
    url = API.format(countries=";".join(COUNTRIES), indicator=indicator)
    with urllib.request.urlopen(url, timeout=60) as response:
        meta, rows = json.load(response)
    if meta["pages"] > 1:
        raise RuntimeError(f"{indicator}: more than one page of results, raise per_page")
    return parse_rows(indicator, rows)


def main():
    records = []
    for indicator in INDICATORS:
        rows = fetch(indicator)
        print(f"{indicator}: {len(rows)} values")
        records.extend(rows)

    records.sort(key=lambda r: (r["indicator"], r["country_code"], r["year"]))
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["country_code", "country", "indicator", "year", "value"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    print(f"Saved {len(records)} rows to {OUT}")


if __name__ == "__main__":
    main()
