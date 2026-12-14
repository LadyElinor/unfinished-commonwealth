"""Advisory consultation checks on exposed, fictional records."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from commonwealth.consultation_v1 import review


class Consultation(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "consultation-v1.json"
        self.packet = json.loads(path.read_text(encoding="utf-8"))
        self.rider, self.driver, self.other = self.packet["issues"]

    def connection(self):
        return review(self.packet)["issues"]["connection"]

    def test_last_useful_time_can_precede_vote(self):
        self.assertEqual(self.connection()["timing"], "late")
        self.rider["reply"]["received"] = 35
        self.assertEqual(self.connection()["timing"], "late")
        self.rider["reply"]["received"] = 34
        self.assertEqual(self.connection()["timing"], "before-close")
        self.packet["closes"] = 32
        self.assertEqual(self.connection()["timing"], "late")

    def test_notice_after_decision_and_early_answer_on_old_terms(self):
        self.packet["closes"] = 19
        result = review(self.packet)
        self.assertFalse(result["published_before_close"])
        early = result["issues"]["counts"]
        self.assertEqual(early["timing"], "before-close")
        self.assertIn("check-new-terms", early["follow_up"])
        self.driver["reply"]["revision"] = "timetable-b"
        with self.assertRaises(ValueError):
            review(self.packet)

    def test_summary_challenge_survives_a_timely_adoption(self):
        self.rider["reply"].update(disposition="adopt", received=30)
        original = deepcopy(self.packet)
        first = review(self.packet)
        self.assertEqual(self.packet, original)
        self.assertIn("review-disputed-summary", first["issues"]["connection"]["follow_up"])
        self.rider["summary"] = "Office records support for its plan."
        second = review(self.packet)
        self.assertNotEqual(first["packet_digest"], second["packet_digest"])
        self.assertEqual(first["issues"], second["issues"])
        self.assertNotIn(self.rider["account"], json.dumps(second))

    def test_shared_source_preserves_two_accounts(self):
        result = review(self.packet)
        self.assertEqual(result["shared_sources"], {"october-boardings": ["connection", "counts"]})
        self.assertEqual(len(result["issues"]), 3)
        self.assertEqual(result["groups_without_accounts"], ["former-riders"])
        self.packet["issues"] = []
        result = review(self.packet)
        self.assertEqual(result["groups_without_accounts"], sorted(self.packet["groups"]))
        self.assertFalse(result["authority_granted"])

    def test_issuance_without_receipt_is_unconfirmed_and_deferral_remains_open(self):
        self.packet["as_of"] = 47
        issue = review(self.packet)["issues"]["last-trip"]
        self.assertEqual(issue["timing"], "unconfirmed")
        self.assertIn("verify-receipt", issue["follow_up"])
        self.packet["as_of"] = 48
        self.assertEqual(review(self.packet)["issues"]["last-trip"]["timing"],
                         "window-closed-unconfirmed")
        self.other["reply"]["received"] = 47
        self.assertEqual(review(self.packet)["issues"]["last-trip"]["follow_up"],
                         ["return-to-deferred-issue"])

    def test_missing_and_declined_are_distinct(self):
        self.rider["reply"] = None
        self.assertIn("seek-answer", self.connection()["follow_up"])
        self.rider["reply"] = dict(revision="timetable-b", office="route planner",
                                   disposition="decline", reason="No spare bus.", change=None,
                                   issued=30, received=32)
        row = self.connection()
        self.assertEqual(row["disposition"], "decline")
        self.assertEqual(row["follow_up"], ["review-disputed-summary"])
        self.assertFalse(review(self.packet)["authority_granted"])

    def test_invalid_evidence_cannot_overwrite_an_issue(self):
        for field, invalid in (("id", "counts"), ("group", "unknown"), ("filed", True),
                               ("sources", ["s", "s"]), ("summary", " "), ("closes", -1)):
            packet = deepcopy(self.packet)
            packet["issues"][0][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                review(packet)

    def test_impossible_chronology_and_unsupported_change(self):
        for field, invalid in (("issued", 4), ("received", 25), ("received", 61),
                               ("disposition", "decline"), ("reason", ""), ("change", None)):
            packet = deepcopy(self.packet)
            packet["issues"][0]["reply"][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                review(packet)
