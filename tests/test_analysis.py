import unittest
from datetime import date, timedelta
import numpy as np
from btc_spiral_floor_analysis import (
    compare, future_floor, price_at, CYCLE, BlockCalendar, corridor_factors,
    minimum_log_gap_series, fit_decay, event_points
)

class TestSpiral(unittest.TestCase):
    def test_constant_cycle_growth(self):
        h=np.array([0, 100000, 210000, 350000, 420000, 470000])
        p=2**(h/CYCLE)
        k,now,prev,r=compare(h,p)
        np.testing.assert_allclose(r,2)
        self.assertIn(310000,k)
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

    def test_calendar_observed_and_projected(self):
        dates=[date(2026,1,1)+timedelta(days=i) for i in range(4)]
        h=np.array([100,240,400,550])
        cal=BlockCalendar(dates,h,2)
        self.assertEqual(cal.rate,155)
        self.assertEqual(cal.label(550),'2026-01-04')
        self.assertEqual(cal.label(500),'2026-01-04')
        self.assertEqual(cal.label(860),'2026-01-06 (est.)')
        x=np.array([100,220,400,550,1000])
        np.testing.assert_allclose(cal.to_block(cal.to_day(x)),x)

    def test_historical_dates_use_source_day_buckets(self):
        dates=[date(2026,1,1)+timedelta(days=i) for i in range(4)]
        cal=BlockCalendar(dates,np.array([100,240,400,550]),2)
        for block, expected in [(100,'2026-01-01'),(101,'2026-01-02'),
                                (240,'2026-01-02'),(241,'2026-01-03'),
                                (400,'2026-01-03'),(401,'2026-01-04'),
                                (550,'2026-01-04')]:
            with self.subTest(block=block):
                self.assertEqual(cal.label(block),expected)
        self.assertEqual(cal.label(99),'before price history')
        self.assertEqual(cal.label(551),'2026-01-05 (est.)')
        self.assertEqual(cal.range_label(101,400),'2026-01-02 – 2026-01-03')

    def test_calendar_short_window(self):
        dates=[date(2026,1,1),date(2026,1,2)]
        cal=BlockCalendar(dates,np.array([100,240]),90)
        self.assertEqual(cal.window,1)
        self.assertEqual(cal.rate,140)
        with self.assertRaises(ValueError):
            BlockCalendar(dates,np.array([100,240]),0)

    def test_corridor_equal_block_weight(self):
        h=np.array([0,100000,210000,350000,420000,470000])
        q,n=corridor_factors(h,2**(h/CYCLE))
        np.testing.assert_allclose(q,[2,2,2])
        self.assertEqual(n,50001)

    def test_minimum_log_gap_series(self):
        h=np.array([0, 100000, 210000, 350000, 420000, 470000, 630000])
        p=np.array([1, 2, 3, 4, 6, 8, 12], dtype=float)
        k,_,_,r=compare(h,p)
        series=minimum_log_gap_series(k,r)
        self.assertGreaterEqual(len(series),1)
        self.assertIn('log_gap', series[0])
        self.assertGreater(series[0]['min_ratio'], 1)

    def test_fit_decay(self):
        series=[{'log_gap':0.8},{'log_gap':0.4},{'log_gap':0.2}]
        fit=fit_decay(series)
        self.assertIsNotNone(fit)
        self.assertLess(fit['b'],0)
        self.assertEqual(len(fit['fitted']),3)

    def test_event_points(self):
        dates=[date(2020,3,14)+timedelta(days=i) for i in range(10)]
        h=np.array([1000 + 144*i for i in range(10)])
        p=np.array([5000 + 100*i for i in range(10)], dtype=float)
        pts=event_points(dates,h,p,[dict(date='2020-03-18',label='X',family='Fed',amount_bn=10,unit='USD bn',note='test')])
        self.assertEqual(len(pts),1)
        self.assertEqual(pts[0].label,'X')
        self.assertGreater(pts[0].block, h[0])
        self.assertGreater(pts[0].price, p[0])

if __name__=='__main__':
    unittest.main()
