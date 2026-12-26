"""Tests for the data file and the analysis functions."""

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import education_trends_analysis as eta

INDICATORS = {eta.LIT_MALE, eta.LIT_FEMALE, eta.PRIMARY_GROSS, eta.PRIMARY_NET,
              eta.SECONDARY_GROSS, eta.GPI}


class TestDataFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = eta.load_data()

    def test_columns(self):
        self.assertEqual(list(self.df.columns), ["country_code", "country", "indicator", "year", "value"])

    def test_all_indicators_present_for_nepal(self):
        nepal = self.df[self.df["country_code"] == "NPL"]
        self.assertEqual(set(nepal["indicator"]), INDICATORS)

    def test_no_duplicates_or_missing(self):
        self.assertFalse(self.df.isna().any().any())
        self.assertFalse(self.df.duplicated(["country_code", "indicator", "year"]).any())

    def test_value_ranges(self):
        pct = self.df[self.df["indicator"].isin({eta.LIT_MALE, eta.LIT_FEMALE, eta.PRIMARY_NET})]
        self.assertTrue(pct["value"].between(0, 100).all())
        gross = self.df[self.df["indicator"].isin({eta.PRIMARY_GROSS, eta.SECONDARY_GROSS})]
        self.assertTrue(gross["value"].between(0, 200).all())  # gross enrolment can pass 100
        gpi = self.df[self.df["indicator"] == eta.GPI]
        self.assertTrue(gpi["value"].between(0, 2).all())

    def test_starts_from_first_year(self):
        self.assertGreaterEqual(self.df["year"].min(), eta.FIRST_YEAR)


class TestFunctions(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            "country_code": ["NPL", "NPL", "NPL", "IND", "IND"],
            "country": ["Nepal", "Nepal", "Nepal", "India", "India"],
            "indicator": [eta.LIT_FEMALE] * 5,
            "year": [2011, 1991, 2001, 2001, 2011],
            "value": [48.8, 17.4, 34.9, 47.8, 59.3],
        })

    def test_series_is_sorted_by_year(self):
        s = eta.series(self.df, eta.LIT_FEMALE)
        self.assertEqual(list(s.index), [1991, 2001, 2011])
        self.assertEqual(s.iloc[-1], 48.8)

    def test_latest_by_country_takes_most_recent_year(self):
        latest = eta.latest_by_country(self.df, eta.LIT_FEMALE)
        self.assertEqual(latest.loc["Nepal", "year"], 2011)
        self.assertEqual(latest.loc["India", "value"], 59.3)

    def test_lowest_wording(self):
        self.assertEqual(eta.lowest(1), "the lowest")
        self.assertEqual(eta.lowest(3), "the third-lowest")


class TestPointsPerYear(unittest.TestCase):
    def test_uses_real_years_not_the_number_of_surveys(self):
        values = pd.Series([10.0, 20.0, 25.0, 40.0], index=[1981, 1991, 1996, 2011])
        self.assertEqual(eta.points_per_year(values, 1991), 1.0)  # 20 points in 20 years

    def test_one_year_of_data_is_a_clear_error(self):
        with self.assertRaises(ValueError):
            eta.points_per_year(pd.Series([10.0, 20.0], index=[1981, 1991]), 1991)


class TestLiteracyGap(unittest.TestCase):
    def setUp(self):
        rows = [("NPL", "Nepal", eta.LIT_MALE, 1991, 49.0), ("NPL", "Nepal", eta.LIT_FEMALE, 1991, 17.0),
                ("NPL", "Nepal", eta.LIT_MALE, 2001, 62.0), ("NPL", "Nepal", eta.LIT_FEMALE, 2001, 35.0),
                ("NPL", "Nepal", eta.LIT_MALE, 2011, 71.0)]   # no female value for 2011
        self.df = pd.DataFrame(rows, columns=["country_code", "country", "indicator", "year", "value"])

    def test_gap_in_points(self):
        self.assertEqual(eta.literacy_gap(self.df).to_dict(), {1991: 32.0, 2001: 27.0})

    def test_years_with_only_one_sex_are_dropped(self):
        self.assertNotIn(2011, eta.literacy_gap(self.df).index)

    def test_real_data_gap_is_positive(self):
        self.assertTrue((eta.literacy_gap(eta.load_data()) > 0).all())


class TestChangeByDecade(unittest.TestCase):
    def test_averages_and_changes(self):
        values = pd.Series([10.0, 20.0, 40.0, 50.0, 90.0], index=[1981, 1989, 1991, 1999, 2005])
        out = eta.change_by_decade(values)
        self.assertEqual(out["average"].to_dict(), {1980: 15.0, 1990: 45.0, 2000: 90.0})
        self.assertTrue(pd.isna(out.loc[1980, "change"]))
        self.assertEqual(out.loc[1990, "change"], 30.0)
        self.assertEqual(out.loc[2000, "change"], 45.0)

    def test_real_female_literacy_rises_every_decade(self):
        out = eta.change_by_decade(eta.series(eta.load_data(), eta.LIT_FEMALE))
        self.assertTrue((out["change"].dropna() > 0).all())


class TestSaveTables(unittest.TestCase):
    def test_writes_four_readable_csv_files(self):
        df = eta.load_data()
        with tempfile.TemporaryDirectory() as tmp:
            names = eta.save_tables(df, Path(tmp) / "tables")
            self.assertEqual(len(names), 4)
            gap = pd.read_csv(Path(tmp) / "tables" / "literacy_gap.csv")
            self.assertEqual(list(gap.columns), ["year", "gap_points"])
            self.assertEqual(len(gap), len(eta.literacy_gap(df)))


class TestSummary(unittest.TestCase):
    def test_summary_matches_the_data(self):
        df = eta.load_data()
        s = eta.summarise(df)
        female = eta.series(df, eta.LIT_FEMALE)
        self.assertAlmostEqual(s["female_last"], female.iloc[-1])
        self.assertLess(s["female_first"], s["female_last"])
        self.assertAlmostEqual(s["gap_last"], s["male_last"] - s["female_last"])
        self.assertGreaterEqual(s["gpi_peak"], 1.0)
        self.assertLessEqual(s["gpi_parity_year"], s["gpi_peak_year"])

    def test_parity_drop_from_peak(self):
        s = eta.summarise(eta.load_data())
        self.assertAlmostEqual(s["gpi_drop_from_peak"], s["gpi_peak"] - s["gpi_last"])
        self.assertGreater(s["gpi_drop_from_peak"], 0.05)  # parity has slipped, as the README says

    def test_charts_are_written(self):
        df = eta.load_data()
        s = eta.summarise(df)
        with tempfile.TemporaryDirectory() as tmp:
            path = eta.save_single(eta.draw_literacy, "literacy", "x.png", df, s, Path(tmp))
            self.assertGreater(path.stat().st_size, 10_000)

    def test_gap_chart_is_written(self):
        df = eta.load_data()
        s = eta.summarise(df)
        with tempfile.TemporaryDirectory() as tmp:
            path = eta.save_single(eta.draw_gap, "gap", "gap.png", df, s, Path(tmp))
            self.assertGreater(path.stat().st_size, 10_000)


class TestOver100Since(unittest.TestCase):
    def test_a_later_dip_restarts_the_count(self):
        values = pd.Series([90, 110, 95, 105, 120], index=[2000, 2001, 2002, 2003, 2004])
        self.assertEqual(eta.over_100_since(values), 2003)

    def test_none_when_the_latest_value_is_below(self):
        self.assertIsNone(eta.over_100_since(pd.Series([110, 90], index=[2000, 2001])))


if __name__ == "__main__":
    unittest.main()
