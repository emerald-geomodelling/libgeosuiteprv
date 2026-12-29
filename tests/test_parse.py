import io
import unittest

import numpy as np
import pandas as pd

import libgeosuiteprv


class TestHeaderDate(unittest.TestCase):
    def parse_date(self, date):
        prv = f"BH1 PRV {date}\ncolumns\nT1 1 2.5 3 4 5 6 7 8 9 10 11 clay\n*\n"
        result = libgeosuiteprv.parse(io.BytesIO(prv.encode()), borehole_id="BH1")[0]
        self.assertEqual(result["data"].loc[0, "depth"], 2.5)
        self.assertEqual(result["data"].loc[0, "comments"], "clay")
        return result["main"][0]["date"]

    def test_valid_dates(self):
        for date in ("03.04.2021", "3.4.2021", "03/04/2021", "03-04-2021",
                     "2021-04-03", "20210403"):
            with self.subTest(date=date):
                self.assertEqual(self.parse_date(date), pd.Timestamp(2021, 4, 3))
        self.assertEqual(self.parse_date("09/04/99"), pd.Timestamp(1999, 4, 9))

    def test_missing_dates(self):
        for date in ("-", ""):
            with self.subTest(date=date):
                self.assertTrue(np.isnan(self.parse_date(date)))

    def test_invalid_dates_keep_original_value(self):
        for date in ("?", "31.02.2021", "not-a-date", "2021", "202104"):
            with self.subTest(date=date):
                self.assertEqual(self.parse_date(date), date)
