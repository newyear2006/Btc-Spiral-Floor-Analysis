import unittest
import numpy as np
from btc_spiral_floor_analysis import compare, future_floor, price_at, CYCLE

class TestSpiral(unittest.TestCase):
    def test_constant_cycle_growth(self):
        h=np.array([0, 100000, 210000, 350000, 420000, 470000])
        p=2**(h/CYCLE)
        k,now,prev,r=compare(h,p)
        np.testing.assert_allclose(r,2)
        self.assertIn(310000,k) # shifted breakpoint
        self.assertEqual(k[0],CYCLE)
    def test_overlap_detected(self):
        h=np.array([0,210000,420000]); p=np.array([10,20,5])
        self.assertAlmostEqual(compare(h,p)[-1].min(),.25)
    def test_future_floor(self):
        h=np.array([0,210000,300000,420000,450000]); p=np.array([1,10,20,40,60])
        k,f=future_floor(h,p)
        self.assertEqual(k[0],450000)
        self.assertEqual(k[-1],630000)
        self.assertAlmostEqual(f[-1],40)
        self.assertIn(510000,k)
    def test_no_extrapolation(self):
        self.assertTrue(np.isnan(price_at(-1,np.array([0,1]),np.log([1,2]))))
    def test_shifted_knot_can_hold_minimum(self):
        h=np.array([0,100,210000,210200,420000]); p=np.array([1,10,20,22,100])
        k,_,_,r=compare(h,p)
        self.assertEqual(k[np.argmin(r)],210100)
        self.assertAlmostEqual(r.min(),np.sqrt(20*22)/10)

if __name__=='__main__': unittest.main()
