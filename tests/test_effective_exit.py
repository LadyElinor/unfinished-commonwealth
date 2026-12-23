import itertools
import unittest
from commonwealth.effective_exit import *
from commonwealth.exit_experiment import report

class EffectiveExitTest(unittest.TestCase):
    def test_adversarial_fixtures(self):
        r = report()
        self.assertEqual((r["total"], r["matched"], r["unexpected_mismatches"], r["residuals"]),
                         (35, 33, 0, 2))
    def test_prefix_arithmetic_independent_oracle(self):
        for b,i,j,n,m in itertools.product(range(4), repeat=5):
            fs = (Flow(0,i,n,0,0),Flow(1,j,m,0,0))
            expect = min(b+i-n,b+i+j-n-m) >= 0
            self.assertEqual(prefix_covered(b,fs),expect)
    def test_malformed_numeric_values(self):
        for x in (-1, True, 1.0, "1", None):
            self.assertFalse(prefix_covered(x,()))
            self.assertFalse(prefix_covered(2,(Flow(0,x,0,0,0),)))
    def test_noncompensation(self):
        for e,d,u in itertools.product((True,False,None),repeat=3):
            for benefit in (0, 1, 10**30):
                self.assertEqual(ethical_screen(e,d,u,benefit), all(x is True for x in (e,d,u)))
