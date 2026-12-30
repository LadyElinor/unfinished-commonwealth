from dataclasses import replace
from itertools import product
import unittest

from commonwealth.semiotic_constitution import Conditions, Question, supported


class FormationTests(unittest.TestCase):
    full = Conditions(7, 4, *([True] * 11))

    def test_all_evidence_patterns(self):
        for bits in product((False, True), repeat=11):
            c = Conditions(7, 4, *bits)
            for q, group in ((Question.FORMATION, bits[1:4]),
                             (Question.NECESSITY, bits[4:7]),
                             (Question.BECOMING, bits[7:])):
                self.assertIs(supported(7, 4, c, q), bits[0] and all(group), (q, bits))

    def test_scope_and_revision_replay(self):
        for q in Question:
            for s, r in ((8, 4), (7, 5), (7, 3), (7.0, 4), (7, None)):
                self.assertFalse(supported(s, r, self.full, q))
            for k in (True, -1, 0.0, None):
                self.assertFalse(supported(k, k, replace(self.full, scope=k, revision=k), q))
            self.assertFalse(supported(1, 4, replace(self.full, scope=True), q))
            self.assertFalse(supported(7, 4, None, q))

    def test_no_truthy_attestations(self):
        for q, field in ((Question.FORMATION, 'safe_refusal'),
                         (Question.NECESSITY, 'independent_outcome'),
                         (Question.BECOMING, 'safe_return')):
            for bad in (None, 1, 'false', [True]):
                for name in (field, 'uncontested'):
                    self.assertFalse(supported(7, 4, replace(self.full, **{name: bad}), q))
            self.assertFalse(supported(7, 4, self.full, q.value))

    def test_provider_cannot_submit_usage_as_review(self):
        for q in Question:
            self.assertFalse(supported(7, 4, dict(wants=True, uses=1000), q))
            self.assertFalse(supported(7, 4, Conditions(7, 4, uncontested=True), q))

    def test_restored_route_works_equally_well(self):
        c = replace(self.full, unmet_elsewhere=False)
        self.assertTrue(supported(7, 4, c, Question.FORMATION))
        self.assertFalse(supported(7, 4, c, Question.NECESSITY))
        self.assertTrue(supported(7, 4, c, Question.BECOMING))
