from dataclasses import replace
import unittest

from commonwealth.chilling import (Climate, Probe, Signal, advance, cases, ready,
                                   review, synthetic_reports)
from commonwealth.witness import Result


class ChillingTests(unittest.TestCase):
    def setUp(self):
        routes = frozenset({'outside', 'paper', 'after_hours'})
        a = Probe('hall:1', 5, 'route-a', frozenset({'trust'}), routes, True, True, True)
        b = replace(a, tick=8, origin='route-b', controls=frozenset({'union'}))
        self.c = Climate('hall:1', frozenset({'office'}), routes,
                         (Signal('A', 2, 'loss witnessed'),), 4, (a, b), 9, 12, True)
        self.w = Result(False, True, False)

    def test_quiet_is_inconclusive(self):
        for cost, futility, expected in ((10, 10, 80), (70, 10, 20), (10, 70, 20), (70, 30, 0)):
            self.assertEqual(synthetic_reports(cost, futility), expected)
        self.assertEqual(100-98, 2-0)
        for n in (0, 1, 100):
            self.assertTrue(review(replace(self.c, repaired=0), self.w, n))
            self.assertFalse(review(self.c, self.w, n))

    def test_direct_repair_does_not_restore_group_access(self):
        a, b = self.c.checks
        for field, value in (('voluntary', False), ('confidential', False),
                             ('answered', False), ('routes', frozenset({'paper'})),
                             ('scope', 'other')):
            self.assertTrue(review(replace(self.c, checks=(a, replace(b, **{field: value}))), self.w, 0))
        self.assertTrue(review(replace(self.c, checks=(a,)), self.w, 0))
        self.assertTrue(review(replace(self.c, required=frozenset({'paper'})), self.w, 0))

    def test_no_override_or_false_closure(self):
        for w in (Result(True, True, False), Result(False, False, False),
                  Result(False, True, None)):
            self.assertTrue(review(self.c, w, 0))
        self.assertFalse(review(self.c, Result(False, True, True), 0))

    def test_informal_threat_alone_reopens_even_with_no_report(self):
        for kind in ('threat to family', 'loss of shifts', 'legal threat', 'unsafe disclosure'):
            more = replace(self.c, signals=self.c.signals + (Signal('B', 9, kind),))
            self.assertIn('new_or_unrepaired_signal', review(advance(self.c, more), self.w, 0))
            with self.assertRaises(ValueError):
                advance(more, self.c)
            a, b = more.checks
            restored = replace(more, repaired=10, checks=(replace(a, tick=11), replace(b, tick=13)),
                               now=13, expires=16)
            self.assertFalse(review(advance(more, restored), self.w, 0))

    def test_control_and_copied_evidence(self):
        a, b = self.c.checks
        for change in (dict(controls=a.controls), dict(origin=a.origin),
                       dict(controls=self.c.office), dict(controls=frozenset())):
            self.assertIn('independence', review(replace(self.c, checks=(a, replace(b, **change))),
                                                 self.w, 0))

    def test_timing_and_missing_history(self):
        for change in (dict(now=12), dict(now=7), dict(repaired=5), dict(history_verified=False),
                       dict(signals=self.c.signals*2), dict(repaired=True)):
            self.assertTrue(review(replace(self.c, **change), self.w, 0))
        with self.assertRaises(ValueError):
            advance(self.c, replace(self.c, required=frozenset({'outside'})))

    def test_finite_grid(self):
        rows = list(cases())
        self.assertEqual(len(rows), 408)
        for row in rows:
            l, d, a, b, n, e, _ = row[6:]
            expected = all(row[:6]) and min(d-l, a-d, b-a, n-b+1, e-n) > 0
            self.assertEqual(ready(*row), expected)
