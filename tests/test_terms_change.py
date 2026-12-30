from dataclasses import replace
from itertools import product
import unittest
from commonwealth.terms_change import (Ordinary, Emergency, Outcome, ordinary_ok,
    emergency_ok, closed, episode, matrix, adversarial, MOBILE, DEPENDENT)

class TermsChangeTests(unittest.TestCase):
    def setUp(self):
        self.valid = Ordinary(1,2,2,2,0,10,10,True,True,True,True,True,True,40,40,True)
        self.emergency = Emergency(0,1,2,4,4,True,True,True,True,True,3)
        self.receipt = Outcome(1,1,2,2,True,True,True,False)

    def test_full_ordinary_evidence(self):
        self.assertTrue(ordinary_ok(self.valid))
        fields = ("notice_verified","informed_opt_in","old_access_verified",
                  "portable_verified","protected_challenge","accountable_owner","non_retaliation")
        for values in product((None,False,True), repeat=len(fields)):
            with self.subTest(values=values):
                self.assertEqual(ordinary_ok(replace(self.valid, **dict(zip(fields,values)))),
                                 all(v is True for v in values))

    def test_stale_or_late(self):
        for change in (dict(consent_revision=1),dict(notice_revision=1),
                       dict(notice_time=1),dict(min_notice=0),dict(min_notice=-1),
                       dict(migration_ready=41),dict(new_revision=1)):
            self.assertFalse(ordinary_ok(replace(self.valid, **change)))

    def test_emergency_is_temporary_and_separate(self):
        self.assertTrue(emergency_ok(self.emergency))
        for change in (dict(now=4),dict(expires=5),dict(start=3),dict(review_due=1),
                       dict(independent_review=None),dict(least_intrusive=False)):
            self.assertFalse(emergency_ok(replace(self.emergency, **change)))
        self.assertFalse(ordinary_ok(replace(self.valid,informed_opt_in=None)))
        self.assertFalse(closed(replace(self.receipt,observed_effect=None)))

    def test_repair_evidence_noncompensatory(self):
        self.assertTrue(closed(self.receipt))
        for change in (dict(receipt_scope=2),dict(receipt_revision=1),
                       dict(observed_effect=None),dict(independent_receipt=False),
                       dict(remedy_satisfied=None),dict(unanswered_objection=True)):
            self.assertFalse(closed(replace(self.receipt, **change)))

    def test_eight_conditions_two_populations(self):
        self.assertEqual(len(matrix()),16)
        self.assertTrue(episode(MOBILE,True,True,False)["actual_exit_feasible"])
        self.assertFalse(episode(DEPENDENT,True,True,False)["actual_exit_feasible"])
        self.assertEqual(episode(DEPENDENT,True,True,False)["lost_service_days"],20)
        self.assertTrue(episode(DEPENDENT,True,True,True)["actual_exit_feasible"])
        self.assertTrue(episode(DEPENDENT,True,False,False)["nonconsensual_continuation_risk"])
        self.assertFalse(episode(DEPENDENT,True,True,False)["nonconsensual_continuation_risk"])

    def test_adversarial_exit(self):
        a = adversarial()
        for k in ("delayed_export","unportable_export","retaliatory_cutoff","short_transition"):
            self.assertFalse(a[k]["actual_exit_feasible"],k)
        self.assertTrue(a["sufficient_transition"]["actual_exit_feasible"])
        self.assertTrue(a["unportable_export"]["unresolved_migration"])

if __name__ == "__main__":
    unittest.main()
