import unittest
from datetime import date
import numpy as np
from money_supply_analysis import parse_m2, align_m2, cycle_gap

class TestMoneySupply(unittest.TestCase):
    def test_month_end_units(self):
        self.assertEqual(parse_m2('observation_date,M2SL\n2024-01-01,10000\n2024-02-01,11000\n'), [(date(2024,1,31),10),(date(2024,2,29),11)])
    def test_reject_gap(self):
        with self.assertRaises(ValueError):
            parse_m2('DATE,M2SL\n2024-01-01,10000\n2024-03-01,11000\n')
    def test_common_coverage(self):
        rows=[(date(2024,1,31),10),(date(2024,2,29),11),(date(2024,3,31),12)]
        ds,h,v=align_m2(rows,[date(2024,1,31),date(2024,2,29)],[100,200])
        np.testing.assert_array_equal(h,[100,200]); np.testing.assert_array_equal(v,[10,11])
    def test_gaps_and_decline(self):
        a,r=cycle_gap(np.array([0,105000,210000,315000,420000]),np.array([10,12,15,14,13]))
        self.assertTrue(np.isnan(a[0])); np.testing.assert_allclose(a[2:],[5,2,-2]); np.testing.assert_allclose(r[2:],[50,100*2/12,-100*2/15])
