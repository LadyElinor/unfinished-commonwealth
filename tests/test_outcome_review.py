import unittest
from itertools import product
from dataclasses import replace
from commonwealth.durable_delivery import PHASES, observe
from commonwealth.outcome_review import Review, pending

clear = Review(1, 2, True, True, True, True, False, False, True)


class OutcomeTests(unittest.TestCase):
    def test_full_grid(self):
        closed = []
        count = 0
        for phase, key, rev, flags in product(PHASES, (1, 2), (1, 2, 3),
                                               product((False, True), repeat=7)):
            r = Review(key, rev, *flags)
            count += 1
            if not pending(phase, 1, 2, r):
                closed.append((phase, r))
        self.assertEqual(count, 4608)
        self.assertCountEqual(closed, [(p, replace(clear, reported=b))
                                       for p in ('delivered', 'repaired')
                                       for b in (True, False)])

    def test_reopen_then_reconcile(self):
        self.assertFalse(pending('delivered', 1, 2, clear))
        self.assertTrue(pending(observe('delivered', 'fence', True), 1, 2, clear))
        self.assertTrue(pending('delivered', 1, 3, clear))
        revised = replace(clear, revision=3, harm_open=True)
        self.assertTrue(pending('delivered', 1, 3, revised))
        self.assertFalse(pending('delivered', 1, 4, replace(clear, revision=4)))

    def test_missing_or_malformed(self):
        for r in (None, {}, replace(clear, key=True), replace(clear, revision=2.0),
                  replace(clear, independent='yes'), replace(clear, disputed=None),
                  replace(clear, harm_open=0), replace(clear, standing=1)):
            self.assertTrue(pending('delivered', 1, 2, r))
        self.assertTrue(pending('delivered', True, 2, clear))
        self.assertTrue(pending('repaired', 1, -1, replace(clear, revision=-1)))
        self.assertTrue(pending('complete', 1, 2, clear))
