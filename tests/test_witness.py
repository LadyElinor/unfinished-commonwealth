from dataclasses import replace
from itertools import product
import unittest

from commonwealth.hearing import Application, Receipt, Record, Reply, examine
from commonwealth.witness import (Exposure, Incident, Ledger, Remedy, Result,
                                  advance, assess, evaluate, signals)


class WitnessTests(unittest.TestCase):
    def setUp(self):
        one = lambda x: frozenset((x,))
        self.r = Record('hall:1', one('pupil'), one('pupil'), True, one('school'),
                        (one('reader'), one('second')), one('intake'), 'A', one('A'),
                        'B', one('B'), (), (), (), 12, 18, 2, 1)
        self.a = Application('hall:1', (), True, True, True, True, True, 1, 5)
        self.t = Receipt('R', 'other', 'opaque', 4)
        self.e = Incident('I', 6, 9, 'shift loss')
        self.l = Ledger('hall:1', (), (), one('archive'), one('safety'), True, True)
        self.risk = replace(self.l, incidents=(self.e,))
        self.m = Remedy(self.e, 9, True, True, True)

    def test_desk_refusal_and_complete_erasure(self):
        self.assertFalse(examine(self.r, self.a))
        # Entire office docket looks clean, outside attempt survives.
        lost = replace(self.l, attempts=(self.t,))
        self.assertEqual(evaluate(self.r, self.a, lost, ()), Result(True, False, None))
        # Erasure everywhere is observationally identical to no attempt.
        self.assertTrue(evaluate(self.r, self.a, self.l, ()).may_rely)

    def test_replacement_with_same_number(self):
        reply = Reply(self.t, 'A', 'explained', 'examined', 7)
        r = replace(self.r.file(self.t), replies=(reply,))
        a = replace(self.a, seen=(self.t,))
        good = replace(self.l, attempts=(self.t,))
        self.assertTrue(evaluate(r, a, good, ()).may_rely)
        altered = replace(good, attempts=(replace(self.t, evidence='replacement'),))
        self.assertFalse(evaluate(r, a, altered, ()).may_rely)
        with self.assertRaises(ValueError):
            advance(good, altered)

    def test_silence_and_refusal_never_cancel_protection(self):
        for yes in (True, False):
            a = replace(self.a, yes=yes, prior=False)
            self.assertEqual(evaluate(self.r, a, self.risk, ()), Result(True, False, True))
            self.assertFalse(evaluate(self.r, a, self.risk, (self.m,)).may_rely)

    def test_pay_shift_access_threat_and_identity(self):
        b = Exposure(4, 100, True)
        self.assertFalse(signals(b, b))
        for change in (dict(shifts=3), dict(pay=80), dict(access=False),
                       dict(threatened=True), dict(exposed=True), dict(pay=None)):
            sign, = signals(b, replace(b, **change))
            event = replace(self.e, sign=sign)
            self.assertTrue(evaluate(self.r, self.a, replace(self.l, incidents=(event,)), ()).protect)

    def test_deadline_boundary_and_late_restoration(self):
        for tick in (8, 9, 10):
            m = replace(self.m, verified=tick)
            self.assertEqual(evaluate(self.r, self.a, self.risk, (m,)), Result(False, True, tick > 9))
        for tick in (5, 13):
            self.assertTrue(evaluate(self.r, self.a, self.risk, (replace(self.m, verified=tick),)).protect)

    def test_safety_restoration_and_review_are_separate(self):
        for field in ('safe', 'restored', 'reviewed'):
            m = replace(self.m, **{field: False})
            out = evaluate(self.r, self.a, self.risk, (m,))
            self.assertEqual(out, Result(field != 'reviewed', False, field == 'safe'))

    def test_later_reprisals_and_conflicting_receipts(self):
        e2 = Incident('J', 11, 14, 'threat')
        new = advance(self.risk, replace(self.risk, incidents=(self.e, e2)))
        self.assertEqual(evaluate(self.r, self.a, new, (self.m,)), Result(True, False, False))
        self.assertTrue(evaluate(self.r, self.a, self.risk, (self.m, self.m)).protect)
        with self.assertRaises(ValueError):
            advance(new, self.risk)
        with self.assertRaises(ValueError):
            advance(new, replace(new, incidents=(replace(self.e, due=20), e2)))

    def test_identity_leak_capture_and_replay(self):
        for kwargs in (dict(private=False), dict(sealed=False), dict(scope='old'),
                       dict(custody=self.l.safeguarding), dict(safeguarding=self.r.holder),
                       dict(custody=frozenset())):
            out = evaluate(self.r, self.a, replace(self.risk, **kwargs), (self.m,))
            self.assertTrue(out.protect)
            self.assertFalse(out.may_rely)

    def test_all_combinations(self):
        for row in product((False, True), repeat=8):
            p, k, i, r, s, f, v, l = row
            self.assertEqual(assess(*row), Result(
                not k or (r and not all((i, s, f))),
                all((p, k, i)) and (not r or all((s, f, v))),
                l and (r or not k)))
