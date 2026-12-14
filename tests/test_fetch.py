import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fetch_data


def api_row(year, value):
    return {"countryiso3code": "NPL", "country": {"id": "NP", "value": "Nepal"},
            "date": str(year), "value": value}


class TestParseRows(unittest.TestCase):
    def test_flattens_a_row(self):
        out = fetch_data.parse_rows("SE.X", [api_row(2019, 59.41234)])
        self.assertEqual(out, [{"country_code": "NPL", "country": "Nepal", "indicator": "SE.X",
                                "year": 2019, "value": 59.412}])

    def test_skips_years_without_a_value(self):
        out = fetch_data.parse_rows("SE.X", [api_row(2018, None), api_row(2019, 50.0)])
        self.assertEqual([r["year"] for r in out], [2019])

    def test_year_is_an_integer(self):
        self.assertIsInstance(fetch_data.parse_rows("SE.X", [api_row(2019, 1.0)])[0]["year"], int)

    def test_all_indicators_have_a_description(self):
        self.assertEqual(len(fetch_data.INDICATORS), 6)
        self.assertTrue(all(fetch_data.INDICATORS.values()))


if __name__ == "__main__":
    unittest.main()
