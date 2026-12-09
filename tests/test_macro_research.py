import unittest
from datetime import date
from types import SimpleNamespace
from macro_research import research_markdown, PAGE

class TestMacroReport(unittest.TestCase):
    def test_missing_money_still_has_concepts(self):
        page = research_markdown([date(2026,1,1)], [900000], [100000], None, [], None)
        self.assertIn('assets/spiral-concept.png', page)
        self.assertIn('assets/dollar-system.svg', page)
        self.assertIn('Show-Charts.md', page)
        self.assertIn('M2 data unavailable', page)
        self.assertNotIn('charts/btc-spiral-floor/bitcoin-vs-fiat-spirals.png', page)
        self.assertEqual(PAGE, 'Bitcoin-vs-Fiat.md')
    def test_money_results_on_separate_page(self):
        import numpy as np
        d = date(2026,1,1)
        result = ([d,d], [100,200], np.array([10,12]), np.array([np.nan,2.]), np.array([np.nan,20.]))
        page = research_markdown([d], [900000], [100000], None, [], result)
        self.assertIn('money-supply-cycle-gap.png', page)
        self.assertIn('Research candidate', page)
        self.assertIn('not yet automated', page)
