from dataclasses import replace
import unittest

from commonwealth.necessity import blockers
from commonwealth.necessity_experiment import evidence, experiment, fixture
from commonwealth.independent_safeguards import digest


class ContinuingReview(unittest.TestCase):
    def setUp(self):
        self.reg = fixture()
        self.base = self.reg.baseline
        self.big, self.small = self.base.options
        self.p, self.js = evidence(self.reg, self.small)

    def check(self, p, js=None):
        return blockers(self.reg, self.base, self.small, p,
                        self.js if js is None else js, p.pin())

    def test_matrix(self):
        self.assertEqual(experiment(), dict(cases=648, passes=6, concealed=54, misclassified=54))

    def test_two_exploits_with_fresh_pins(self):
        for options in ((self.big,), (self.big, replace(self.small, adequate=False))):
            forged = replace(self.base, options=options)
            self.assertTrue(forged.permits(self.big))
            p, js = evidence(replace(self.reg, baseline=forged), self.big)
            self.assertTrue(blockers(self.reg, forged, self.big, p, js, p.pin()))
            self.assertTrue(blockers(self.reg, self.base, self.big, p, js, p.pin()))

    def test_no_self_certification(self):
        a, b = self.p.channels
        self.assertFalse(self.check(self.p))
        for channels in ((a,), (a, replace(b, role=0)), (a, replace(b, roots=a.roots)),
                         (a, replace(b, roots=())), (a, replace(b, expires=5)),
                         (a, replace(b, controllers=(30,)))):
            self.assertTrue(self.check(replace(self.p, channels=channels)))
        for lineage in ((), (0,), (10,), (21,)):
            self.assertTrue(self.check(replace(self.p, reviewed_lineage=lineage)))

    def test_replay_and_objections(self):
        self.assertTrue(self.check(replace(self.p, carried=(digest('pending'),))))
        self.assertTrue(self.check(self.p, self.js[:1]))
        self.assertTrue(blockers(self.reg, self.base, self.small, self.p, self.js, digest('other')))
        for reg in (replace(self.reg, grant=2), replace(self.reg, epoch=2)):
            self.assertTrue(blockers(reg, self.base, self.small, self.p, self.js, self.p.pin()))
        p, js = evidence(self.reg, self.small, (2, 1))
        self.assertTrue(self.check(p, js))

    def test_real_need_and_no_revival(self):
        reg = fixture(False)
        for b, allowed in ((reg.baseline, True), (reg.baseline.hand_back(frozenset()), False),
                           (replace(reg.baseline, expiry=5), False)):
            r = replace(reg, baseline=b)
            p, js = evidence(r, self.big)
            self.assertEqual(not blockers(r, b, self.big, p, js, p.pin()), allowed)
            self.assertEqual(b.outstanding, frozenset({'ride'}))
