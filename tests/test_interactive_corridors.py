import unittest
import numpy as np
from interactive_corridors import historical_snapshots, CYCLE

class TestReplay(unittest.TestCase):
    def test_future_changes_do_not_change_bands(self):
        h=np.arange(0, 3*CYCLE+1, 1000)
        p=2**(h/CYCLE)
        s=historical_snapshots(h,p)[0]
        modified=p.copy(); modified[h>s['origin']]*=20
        t=historical_snapshots(h,modified)[0]
        np.testing.assert_allclose(s['bands'],t['bands'])
        np.testing.assert_allclose(s['q'],[2,2,2])
        self.assertEqual(s['origin'],315000)
        self.assertEqual(s['end'],420000)
    def test_no_incomplete_cycle_and_no_lookahead_origin(self):
        h=np.arange(100, 2*CYCLE+20000, 1370)
        p=np.exp(h/CYCLE)
        for s in historical_snapshots(h,p):
            self.assertLessEqual(s['end'],h[-1])
            self.assertLessEqual(s['origin'],s['cycle']*CYCLE+CYCLE//2)
            self.assertIn(s['origin'],h)
            self.assertTrue(np.all(np.isfinite(s['bands'])))
