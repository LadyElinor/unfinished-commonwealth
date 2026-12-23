from dataclasses import replace
from itertools import product
from unittest import TestCase
from commonwealth.truthfulness import Finding, audit, YES, NO, UNKNOWN, CONFLICT


class TruthTests(TestCase):
    def test_false_and_filed(self):
        f = Finding("x", YES, YES)
        self.assertEqual(f.status(), UNKNOWN)
        self.assertEqual(replace(f, speaker_knowledge=YES).status(), UNKNOWN)
        self.assertEqual(replace(f, speaker_knowledge=YES, intent=CONFLICT).status(), CONFLICT)

    def test_reports_do_not_count_as_lies(self):
        cases = ["x", "y"]
        a = Finding("x", YES, YES, YES, YES, disclosed=True)
        b = replace(a, case="y", disclosed=False)
        self.assertEqual(audit(cases, [a])["possible_deception"], [1, 2])
        self.assertEqual(audit(cases, [a, b])["disclosures"], 1)
        self.assertEqual(audit(cases, [a, b])["possible_deception"], [2, 2])

    def test_all_withdrawals(self):
        ids = "abcd"
        for states in product((YES, NO, UNKNOWN, CONFLICT), repeat=4):
            rows = [Finding(i, s, YES, YES, YES) for i, s in zip(ids, states)]
            lo, hi = audit(ids, rows)["possible_deception"]
            for mask in range(16):
                kept = [r for j, r in enumerate(rows) if mask & (1 << j)]
                lower, upper = audit(ids, kept)["possible_deception"]
                self.assertLessEqual(lower, lo)
                self.assertGreaterEqual(upper, hi)

    def test_security_to_report(self):
        f = Finding("x", suppression=NO, retaliation=NO)
        def checked(rows):
            return audit(["x"], rows, coverage=True, safe=True,
                         independent=True)["reporting_conditions_verified"]
        self.assertTrue(checked([f]))
        for state in (YES, UNKNOWN, CONFLICT):
            self.assertFalse(checked([replace(f, retaliation=state)]))
            self.assertFalse(checked([replace(f, suppression=state)]))
        self.assertFalse(checked([]))

    def test_remedy(self):
        f = Finding("x", harm=10, corrected=True, disclosed=True)
        self.assertEqual(f.owed(), 10)
        self.assertEqual(replace(f, repair=4).owed(), 6)
        self.assertIsNone(Finding("x").owed())
        with self.assertRaises(ValueError):
            replace(f, repair=11)

    def test_bad_roster(self):
        for ids, rows in [("aa", []), ("a", [Finding("b")]), ("a", [Finding("a")]*2)]:
            with self.assertRaises(ValueError):
                audit(ids, rows)
