"""Timing of reported disclosure in the current review and the historical I1 replay."""

import unittest

from commonwealth.commitments import review
from commonwealth.integrity_v1.claims import review as historical_review


class NoticeTests(unittest.TestCase):
    def setUp(self):
        self.commitment = dict(actor="office", topic="limit", expected="retain", specific=True,
                               condition="met", made_at=2, due=5, source="fixture")
        self.action = dict(actor="office", topic="limit", actual="change", status="performed",
                           at=5, source="fixture", notice_at=5, explanation="Recorded reason.")

    def check_timing(self, expected, as_of=7, **overrides):
        result = review(self.commitment, {**self.action, **overrides}, as_of=as_of)
        self.assertEqual(result["disclosure_timing"], expected)
        self.assertEqual(result["change_disclosed_before_action"], expected == "before-action")
        return result

    def test_before_equal_and_after(self):
        for notice, timing in [(2, "before-action"), (4, "before-action"),
                               (5, "same-tick-order-unknown"), (6, "after-action")]:
            with self.subTest(notice=notice):
                self.assertEqual(self.check_timing(timing, notice_at=notice)["status"], "unmet-in-record")

    def test_as_of_boundary(self):
        self.check_timing("before-action", as_of=5, notice_at=4)
        self.check_timing("same-tick-order-unknown", as_of=5)
        self.check_timing("not-established", as_of=4, notice_at=3)
        self.check_timing("not-established", as_of=5, notice_at=6)

    def test_unattributed_missing_or_inapplicable(self):
        for change in (dict(notice_at=None), dict(notice_at=1), dict(actor="other"),
                       dict(topic="other"), dict(actual="retain"), dict(explanation="  "), dict(at=1)):
            with self.subTest(change=change):
                self.check_timing("not-established", **change)

    def test_change_must_be_established_to_credit_notice(self):
        for promise, action, status in [
            ({}, {"status": "proposed"}, "proposal-only"),
            ({"specific": False}, {}, "insufficient-specificity"),
            ({"condition": "unknown"}, {}, "condition-unknown"),
            ({"condition": "unmet"}, {}, "condition-unmet"),
        ]:
            with self.subTest(status=status):
                report = review({**self.commitment, **promise},
                                {**self.action, "notice_at": 4, **action}, as_of=7)
                self.assertEqual(report["status"], status)
                self.assertEqual(report["disclosure_timing"], "not-established")
                self.assertFalse(report["change_disclosed_before_action"])

        pending = review({**self.commitment, "due": 9},
                         {**self.action, "notice_at": 4}, as_of=7)
        self.assertEqual(pending["status"], "pending-with-divergence")
        self.assertTrue(pending["change_disclosed_before_action"])

    def test_historical_replay_preserves_the_original_result(self):
        historical = historical_review(self.commitment, self.action, as_of=7)
        current = self.check_timing("same-tick-order-unknown")
        self.assertTrue(historical.pop("change_disclosed_before_action"))
        current.pop("change_disclosed_before_action")
        current.pop("disclosure_timing")
        self.assertEqual(current, historical)
