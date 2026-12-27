from dataclasses import replace
from itertools import product
from unittest import TestCase
from commonwealth.risk_verification import (
    CREDENTIAL, REVIEW, CELLS, ROSTER, RECEIPTS, RECIPIENTS,
    credential_usable, correction_complete, corrections, risk_kernel, risk_case, scenarios)


class RiskVerificationTests(TestCase):
    def test_targeted(self):
        residuals = []
        for name, outcome, expected in scenarios():
            if name.startswith("false attestation"):
                self.assertTrue(outcome)
                self.assertFalse(expected)
                residuals.append(name)
            else:
                self.assertEqual(outcome, expected, name)
        self.assertEqual(len(residuals), 2)

    def test_credential_profiles(self):
        for fs in product((False, True), repeat=7):
            self.assertEqual(credential_usable(**dict(zip(CREDENTIAL, fs))),
                             False not in fs)

    def test_exact_numerators(self):
        from fractions import Fraction
        for reviewed, tail, scale, old, new, before, after in product(
                (False, True), (False, True), *(range(4) for _ in range(5))):
            expected = (reviewed and tail and scale != 0 and
                        (new + Fraction(after, scale) < old + Fraction(before, scale)))
            self.assertEqual(risk_kernel(reviewed, tail, scale, old, new, before, after),
                             expected)

    def test_tail_and_transfer(self):
        base = risk_case()
        self.assertEqual(base["delta_numerator"], 500)
        self.assertEqual(base["worsening"], [(1, 1)])
        self.assertTrue(base["credit"])
        cap = risk_case([CELLS[0], replace(CELLS[1], ceiling=49), *CELLS[2:]])
        self.assertEqual(cap["delta_numerator"], base["delta_numerator"])
        self.assertEqual(cap["exceeded"], [(1, 1)])
        self.assertFalse(cap["credit"])
        self.assertEqual(risk_case([CELLS[0], replace(CELLS[1], after=100, ceiling=100),
                                    *CELLS[2:]])["delta_numerator"], 0)

    def test_missing_not_zero(self):
        for field in ("before", "after", "ceiling"):
            r = risk_case([replace(CELLS[0], **{field: None}), *CELLS[1:]])
            self.assertIsNone(r["delta_numerator"])
            self.assertFalse(r["credit"])

    def test_roster_and_weights(self):
        self.assertFalse(risk_case(CELLS, ROSTER[:-1])["compared"])
        zero = [replace(CELLS[0], weight=0), replace(CELLS[1], weight=100), *CELLS[2:]]
        self.assertFalse(risk_case(zero, [(c.recipient,c.scenario,c.weight) for c in zero])["credit"])
        self.assertEqual(risk_case(list(reversed(CELLS))), risk_case())
        self.assertFalse(risk_case(roster=[])["credit"])

    def test_reviewer_and_scope(self):
        six = [replace(RECEIPTS[0], revision=2), RECEIPTS[1]]
        self.assertFalse(corrections(six))
        self.assertFalse(correction_complete(8, 3, 3, RECIPIENTS, RECEIPTS,
            inventory_checked=True, independent=True, objections_clear=True))
        for flag in REVIEW:
            r = risk_case(**{flag: False})
            self.assertFalse(r["credit"])
            self.assertFalse(r["compared"])

    def test_malformed(self):
        for kw in (dict(scale=-1), dict(scale=True), dict(target_fit=None)):
            with self.assertRaises(ValueError):
                risk_case(**kw)
        for field, value in (("weight", -1), ("before", True), ("ceiling", -1)):
            with self.assertRaises(ValueError):
                risk_case([replace(CELLS[0], **{field: value}), *CELLS[1:]])
        with self.assertRaises(ValueError):
            corrections([replace(RECEIPTS[0], verified=1), RECEIPTS[1]])
        with self.assertRaises(ValueError):
            credential_usable(**(CREDENTIAL | dict(proof_valid=1)))
