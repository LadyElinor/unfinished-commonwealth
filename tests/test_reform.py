import itertools
import unittest
from commonwealth.reform import closure, absence_eligible, cost_pressure, review


class ReformTests(unittest.TestCase):
    def check_review(self, rows, **overrides):
        flags = dict(reviewed=True, comparable=True, protected=True, objections_clear=True)
        return review(("a", "b"), rows, **(flags | overrides))

    def test_replacement_fee(self):
        self.assertTrue(cost_pressure(30, 27, 4, 0))

    def test_equal_cost_not_certification(self):
        self.assertFalse(cost_pressure(30, 27, 3, 0))
        self.assertFalse(self.check_review([("a", "access"), ("b", "failed")])["correction_screen"])

    def test_cost_stacking(self):
        self.assertTrue(cost_pressure(30, 0, 20, 11))

    def test_cost_invalid(self):
        for value in (-1, None, True, 1.2):
            with self.subTest(value=value), self.assertRaises(ValueError):
                cost_pressure(30, value, 0, 0)

    def test_voluntary_stay(self):
        self.assertTrue(self.check_review([("a", "access"), ("b", "stay")])["correction_screen"])

    def test_missing_or_excluded(self):
        for rows in ([("a", "access")], [("a", "access"), ("b", "unknown")],
                     [("a", "access"), ("b", "excluded")], [("a", "access"), ("b", "lost")],
                     [("a", "access"), ("c", "access")], [("a", "access"), ("b", "access"), ("c", "stay")],
                     [("a", "access"), ("b", "access"), ("b", "access")]):
            with self.subTest(rows=rows):
                result = self.check_review(rows)
                self.assertFalse(result["accounted"])
                self.assertFalse(result["correction_screen"])

    def test_known_failure_not_missing(self):
        result = self.check_review([("a", "access"), ("b", "failed")])
        self.assertTrue(result["accounted"])
        self.assertFalse(result["correction_screen"])

    def test_empty_or_duplicate_expected(self):
        for cohort in ((), ("a", "a")):
            self.assertFalse(review(cohort, [], reviewed=True, comparable=True,
                                    protected=True, objections_clear=True)["correction_screen"])

    def test_assurance_failures(self):
        for flag in ("reviewed", "comparable", "protected", "objections_clear"):
            for value in (False, None, 1):
                with self.subTest(flag=flag, value=value):
                    self.assertFalse(self.check_review([("a", "access"), ("b", "stay")],
                                                       **{flag: value})["correction_screen"])

    def test_all_boolean_combinations(self):
        for fn, size in ((closure, 6), (absence_eligible, 5)):
            for flags in itertools.product((False, True), repeat=size):
                self.assertEqual(fn(*flags), flags == (True,) * size)

    def test_absence_not_evidence_if_inquiry_barred(self):
        self.assertFalse(absence_eligible(True, False, True, True, True))
        self.assertFalse(absence_eligible(True, True, False, True, True))
        self.assertFalse(absence_eligible(True, True, True, False, True))
        self.assertFalse(absence_eligible(True, True, True, True, None))

    def test_cost_monotonic_exhaustive(self):
        for inside, p, s, o in itertools.product(range(4), repeat=4):
            if cost_pressure(inside, p, s, o):
                for dp, ds, do in itertools.product(range(2), repeat=3):
                    self.assertTrue(cost_pressure(inside, p + dp, s + ds, o + do))


if __name__ == "__main__":
    unittest.main()
