from dataclasses import replace
from itertools import product
import unittest

from commonwealth.semiotic_constitution import Conditions, Question, Reflection, reliance, supported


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


class ReflectionTests(unittest.TestCase):
    full = Conditions(7, 4, *([True] * 11))
    audit = Reflection(7, 4, Question.NECESSITY, 10, 20, *([True] * 6))

    def check(self, a, now=10, c=None):
        return reliance(7, 4, now, self.full if c is None else c, Question.NECESSITY, a)

    def test_all_combinations(self):
        for q in Question:
            reviews = [Reflection(7, 4, q, 10, 20, *bits)
                       for bits in product((False, True), repeat=6)]
            for b in product((False, True), repeat=11):
                c = Conditions(7, 4, *b)
                required = {Question.FORMATION: b[1:4], Question.NECESSITY: b[4:7],
                            Question.BECOMING: b[7:]}[q]
                expected = b[0] and all(required)
                for i, review in enumerate(reviews):
                    self.assertEqual(reliance(7, 4, 12, c, q, review), expected and i == 63)

    def test_window(self):
        for now in (9, 10, 19, 20, 21):
            self.assertEqual(self.check(self.audit, now), now in (10, 19))
        for due in (9, 10):
            self.assertFalse(self.check(replace(self.audit, due=due)))

    def test_replay(self):
        for change in (dict(scope=8), dict(revision=3), dict(question=Question.BECOMING)):
            self.assertFalse(self.check(replace(self.audit, **change)))
        self.assertFalse(self.check(self.audit, c=replace(self.full, uncontested=False)))
        self.assertFalse(self.check(self.audit, c=replace(self.full, revision=3)))

    def test_truthy_substitutes_and_missing_evidence(self):
        for bad in (None, {}, True, 'reviewed', Reflection(7, 4, Question.NECESSITY, 10, 20)):
            self.assertFalse(self.check(bad))
        for name in vars(self.audit):
            for value in (None, 'yes', 1.0, -1, 1 if type(vars(self.audit)[name]) is bool else True):
                self.assertFalse(self.check(replace(self.audit, **{name: value})))
        for now in (True, 12.0, -1, None):
            self.assertFalse(self.check(self.audit, now))
