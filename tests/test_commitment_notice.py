"""Compare original commitment events and independently filed, scoped notices."""

import unittest

from commonwealth.commitments import commitment_reference, review
from commonwealth.integrity_v1.claims import review as historical_review


class NoticeTests(unittest.TestCase):
    def setUp(self):
        self.commitment = dict(actor="office", topic="clinic", expected="keep-evening-hours", specific=True,
                               condition="met", made_at=2, due=5, source="council-minutes", promise_revision="clause-6-v1")
        self.action = dict(actor="office", topic="clinic", actual="close-clinic", status="performed",
                           at=5, source="event", notice_at=4, explanation="Historical summary.",
                           change_revision="closure-plan-v2")
        self.notice = dict(source="notice-v1", issued_at=4, filed_at=4, explanation="Closing the clinic.",
                           change=dict(actor="office", topic="clinic", actual="close-clinic", revision="closure-plan-v2"),
                           commitments=[commitment_reference(self.commitment)])

    def check_review(self, expected, *, notice, commitment=None, action=None, as_of=7):
        report = review(commitment if commitment is not None else self.commitment,
                        action if action is not None else self.action, as_of=as_of, notice=notice)
        self.assertEqual(report["disclosure_timing"], expected)
        self.assertEqual(report["change_disclosed_before_action"], expected == "before-action")
        self.assertEqual("notice-v1" in report["sources"], expected != "not-established")
        return report

    def test_before_equal_after_and_as_of(self):
        for issued, filed, as_of, timing in [
            (2, 4, 5, "before-action"), (5, 5, 5, "same-tick-order-unknown"), (6, 7, 7, "after-action"),
            (4, 5, 7, "not-established"), (4, 6, 7, "not-established"), (5, 6, 7, "not-established"),
            (2, 4, 4, "not-established"), (2, 6, 5, "not-established"), (1, 1, 7, "not-established"),
        ]:
            with self.subTest(issued=issued, filed=filed, as_of=as_of):
                self.check_review(timing, notice=dict(self.notice, issued_at=issued, filed_at=filed), as_of=as_of)

    def test_one_notice_covers_only_the_named_promises(self):
        walk_in = dict(self.commitment, expected="keep-walk-in-service", promise_revision="clause-7-v1")
        both = dict(self.notice, commitments=[commitment_reference(self.commitment), commitment_reference(walk_in)])
        self.check_review("before-action", notice=self.notice)
        self.check_review("not-established", commitment=walk_in, notice=self.notice)
        self.check_review("before-action", notice=both)
        self.check_review("before-action", commitment=walk_in, notice=both)
        self.check_review("not-established", notice=dict(self.notice, commitments=[]))
        self.check_review("not-established", notice=self.notice, commitment=dict(self.commitment, due=7))
        self.check_review("not-established", notice=self.notice, commitment=dict(self.commitment, source="other-minutes"))
        # Two differently conditioned clauses can have identical visible descriptions and dates.
        self.check_review("not-established", notice=self.notice, commitment=dict(self.commitment, promise_revision="clause-8-v1"))
        missing_identity = {k: v for k, v in self.commitment.items() if k != "promise_revision"}
        self.assertEqual(self.check_review("not-established", notice=self.notice, commitment=missing_identity)["status"],
                         "unmet-in-record")

    def test_action_revision_and_notice_contents(self):
        for field, value in (("actor", "other-office"), ("topic", "hospital"),
                             ("actual", "close-pharmacy"), ("revision", "closure-plan-v1")):
            with self.subTest(field=field):
                self.check_review("not-established", notice=dict(self.notice, change={**self.notice["change"], field: value}))
        self.check_review("not-established", notice=dict(self.notice, explanation="  "))
        without_revision = {key: val for key, val in self.action.items() if key != "change_revision"}
        self.check_review("not-established", action=without_revision, notice=self.notice)
        # The current verdict uses the explanatory text and dates of the identified notice.
        current_action = {k: v for k, v in self.action.items() if k not in {"notice_at", "explanation"}}
        self.check_review("before-action", action=current_action, notice=self.notice)

    def test_legacy_timestamp_cannot_establish_coverage(self):
        action = {key: val for key, val in self.action.items() if key != "change_revision"}
        for expected in ("keep-evening-hours", "keep-walk-in-service"):
            promise = dict(self.commitment, expected=expected)
            report = review(promise, action, as_of=7)
            self.assertEqual(report["status"], "unmet-in-record")
            self.assertEqual(report["disclosure_timing"], "not-established")
            self.assertFalse(report["change_disclosed_before_action"])
            legacy = {k: v for k, v in promise.items() if k != "promise_revision"}
            self.assertTrue(historical_review(legacy, action, as_of=7)["change_disclosed_before_action"])

    def test_change_must_be_established_to_credit_notice(self):
        for promise, action, status in [
            ({}, {"status": "proposed"}, "proposal-only"),
            ({"specific": False}, {}, "insufficient-specificity"),
            ({"condition": "unknown"}, {}, "condition-unknown"),
            ({"condition": "unmet"}, {}, "condition-unmet"),
            ({}, {"actor": "other-office"}, "not-attributable"),
            ({}, {"actual": "keep-evening-hours"}, "fulfilled"),
            ({}, {"at": 1}, "predates-commitment"),
        ]:
            with self.subTest(status=status):
                c = {**self.commitment, **promise}
                n = dict(self.notice, commitments=[commitment_reference(c)])
                report = self.check_review("not-established", commitment=c, action=self.action | action, notice=n)
                self.assertEqual(report["status"], status)
        pending = dict(self.commitment, due=9)
        n = dict(self.notice, commitments=[commitment_reference(pending)])
        self.assertEqual(self.check_review("before-action", commitment=pending, notice=n)["status"],
                         "pending-with-divergence")

    def test_malformed_notice_is_refused(self):
        for n in [
            dict(self.notice, issued_at=4, filed_at=3), dict(self.notice, issued_at=True),
            dict(self.notice, commitments="promise"), dict(self.notice, source=" "),
            dict(self.notice, change={"actor": "office"}),
        ]:
            with self.subTest(notice=n), self.assertRaises(ValueError):
                review(self.commitment, self.action, as_of=7, notice=n)

    def test_historical_tie_remains_replayable(self):
        action = {key: val for key, val in self.action.items() if key != "change_revision"}
        legacy = {k: v for k, v in self.commitment.items() if k != "promise_revision"}
        historical = historical_review(legacy, dict(action, notice_at=5), as_of=7)
        self.assertTrue(historical["change_disclosed_before_action"])
        self.check_review("same-tick-order-unknown", notice=dict(self.notice, issued_at=5, filed_at=5))
