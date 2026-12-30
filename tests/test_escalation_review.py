"""Authored adversarial fixtures; not empirical estimates or legal outcomes."""
from dataclasses import replace
import unittest
from commonwealth.escalation_review import Escalation, Assessment, assess


class EscalationReviewTests(unittest.TestCase):
    def setUp(self):
        self.case = Escalation("case-A", "r2", "issuing-office", 1, 5, 10, ("objection-A",))
        self.receipt = Assessment("case-A", "r2", "review-office", 6,
            independent=True, exact_authority=True, marginal_necessity=True,
            alternatives_examined=True, harm_origin_established=True,
            contest_burden_examined=True, offense_specific_basis=True,
            intake_complete=True, addressed_objection_ids=("objection-A",),
            adverse_unresolved=False)

    def test_benign_review_is_not_a_grant(self):
        result = assess(self.case, self.receipt, 7)
        self.assertEqual(result.status, "ready_for_independent_decision")
        self.assertFalse(result.grants_authority)

    def test_each_missing_material_check_blocks(self):
        for field in ("independent", "exact_authority", "marginal_necessity",
                      "alternatives_examined", "harm_origin_established",
                      "contest_burden_examined", "offense_specific_basis",
                      "intake_complete"):
            with self.subTest(field=field):
                self.assertEqual(assess(self.case, replace(self.receipt, **{field: False}), 7).status, "hold")

    def test_adverse_evidence_and_objections_do_not_disappear(self):
        self.assertIn("material_adverse_evidence_open", assess(
            self.case, replace(self.receipt, adverse_unresolved=True), 7).blockers)
        self.assertIn("objection_unanswered", assess(
            self.case, replace(self.receipt, addressed_objection_ids=("other",)), 7).blockers)

    def test_review_as_relay_not_self_attestation(self):
        self.assertIn("independence_unverified", assess(
            self.case, replace(self.receipt, reviewer="issuing-office"), 7).blockers)

    def test_exact_scope(self):
        self.assertIn("wrong_scope", assess(self.case, replace(self.receipt, revision="r1"), 7).blockers)

    def test_rushed_and_future_reviews(self):
        for tick in (4, 8, 10):
            with self.subTest(tick=tick):
                self.assertIn("review_not_effective", assess(
                    self.case, replace(self.receipt, reviewed_tick=tick), 7).blockers)

    def test_no_notice_or_zero_answer_window(self):
        for case in (replace(self.case, notice_tick=None),
                     replace(self.case, objection_close_tick=1)):
            self.assertEqual(assess(case, self.receipt, 7).status, "hold")

    def test_no_review_holds(self):
        self.assertIn("missing_review", assess(self.case, None, 7).blockers)

    def test_late_review_cannot_restore_opportunity(self):
        result = assess(self.case, replace(self.receipt, reviewed_tick=10), 11)
        self.assertEqual(result.status, "expired_correction_open")
        self.assertIn("independent_repair_and_remedy", result.continuing_duties)
        self.assertIn("preserve_access_and_essential_duties", result.continuing_duties)
        self.assertFalse(result.grants_authority)

if __name__ == "__main__":
    unittest.main()
