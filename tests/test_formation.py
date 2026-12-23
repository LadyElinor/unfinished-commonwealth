from dataclasses import replace
import unittest

from commonwealth.formation import (
    Scope, Bound, Proposal, Duty, eligible, blockers, duty_status,
)
from commonwealth.formation_experiment import baseline, trials, profile_rows, duty_rows, report


class FormationTests(unittest.TestCase):
    def test_positive_and_adversarial(self):
        for trial in trials():
            with self.subTest(case=trial.label):
                actual = eligible(*trial.args)
                self.assertEqual(actual != trial.expected, trial.residual)

    def test_boolean_and_typed_profiles(self):
        for args, expected in profile_rows():
            self.assertEqual(eligible(*args), expected, args)

    def test_duty_status_cases(self):
        for duty, receipt, expected in duty_rows():
            self.assertEqual(duty_status(duty, receipt), expected, (duty, receipt))

    def test_separate_duty_after_refusal(self):
        p, c, m, s, r = baseline()
        duty = Duty(1, 2, 3, 4, True)
        self.assertEqual(duty_status(duty, None), "open")
        for idx in range(1, 5):
            args = [p, c, m, s, r]
            args[idx] = None
            self.assertFalse(eligible(*args))
            self.assertEqual(duty_status(duty, None), "open")

    def test_uncertain_evidence_and_multiple_blockers(self):
        p, c, _, _, _ = baseline()
        self.assertEqual(blockers(replace(p, kind="sacrifice", resource_owner=9),
                                  replace(c, voluntary=None), None, None, None),
                         ("consent", "mandate", "safeguards", "public_claim", "sacrifice"))

    def test_formation_has_no_emergency_override(self):
        p, c, m, s, r = baseline()
        with self.assertRaises(ValueError):
            replace(p, kind="emergency")
        self.assertFalse(eligible(p, None, m, s, r))

    def test_malformed_runtime_inputs_refused(self):
        p, c, m, s, r = baseline()
        for field, value in (("now", True), ("resource_owner", -1),
                             ("public_reliance", "false"), ("kind", "unknown")):
            with self.assertRaises(ValueError):
                replace(p, **{field: value})
        with self.assertRaises(ValueError):
            replace(p.scope, epoch=True)
        with self.assertRaises(ValueError):
            replace(c.binding, live=1)
        with self.assertRaises(ValueError):
            eligible(p, m, m, s, r)
        with self.assertRaises(ValueError):
            duty_status(p, None)

    def test_residuals_are_not_successes(self):
        result = report()
        self.assertEqual(result["matched"], 27)
        self.assertEqual(len(result["declared_residuals"]), 4)
        self.assertTrue(result["false_receipt_residual"])
        self.assertEqual(result["unexpected_mismatches"], [])
        self.assertEqual(result["profile_mismatches"], 0)
        self.assertEqual(result["duty_mismatches"], 0)
