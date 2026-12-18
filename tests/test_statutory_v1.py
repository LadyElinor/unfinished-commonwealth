from copy import deepcopy
import json
from pathlib import Path
import unittest

from commonwealth.statutory_v1 import handoff, meeting, range_review, review


class StatutoryReview(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples/statutory-change-v1.json"
        self.packet = json.loads(path.read_text(encoding="utf-8"))
        self.work = self.packet["work"]
        self.vote = self.packet["meeting"]

    def test_replay_and_original_record(self):
        before = deepcopy(self.packet)
        result = review(self.packet)
        self.assertEqual(result, review(self.packet))
        self.assertEqual(self.packet, before)
        self.work["proposed"] = "replacement"
        changed = review(self.packet)
        self.assertNotEqual(result["packet_digest"], changed["packet_digest"])
        self.assertEqual(changed["work"], result["work"] | {"proposed": "replacement"})

    def test_gap_and_late_successor(self):
        for t, count, timely in [(0,0,False), (4,1,True), (5,0,False), (6,0,False),
                                 (8,1,False), (10,1,False), (11,0,False)]:
            row = handoff(self.work, t)
            self.assertEqual((row["active_matches"], row["timely_scope_match"]), (count, timely))
            self.assertTrue(row["follow_up"])
            self.assertTrue(row["review_scheduled_too_late"])
            self.assertEqual(row["review_due_now"], t >= 6)
            self.assertEqual(row["past_due"], t > 9)
        self.work["mandates"][1]["valid_from"] = 6
        self.assertTrue(handoff(self.work, 6)["timely_scope_match"])
        self.work["due"] = 5
        self.assertFalse(handoff(self.work, 6)["timely_scope_match"])

    def test_disputed_and_discharged(self):
        for survival, follow in (("unresolved", True), ("discharged", False)):
            row = handoff(self.work | {"survival": survival}, 4)
            self.assertEqual(row["follow_up"], follow)
            self.assertFalse(row["timely_scope_match"])

    def test_exact_scope_and_ambiguity(self):
        for key in self.work["request"]:
            request = self.work["request"] | {key: "different"}
            self.assertFalse(handoff(self.work | {"request": request}, 4)["timely_scope_match"])
        self.work["mandates"] *= 2
        self.assertFalse(handoff(self.work, 4)["timely_scope_match"])

    def test_whole_range_and_no_silent_repair(self):
        record = self.packet["citation"]
        report = range_review(record)
        self.assertEqual(report["printed"], "17-62-203")
        self.assertEqual([r["missing"] for r in report["comparisons"]], [[10,11,12], []])
        self.assertIsNone(report["adopted_replacement"])
        record["candidates"][0]["children"] = [10,10,12]
        row = range_review(record)["comparisons"][0]
        self.assertEqual((row["missing"], row["repeated"]), ([11], [10]))
        with self.assertRaises(ValueError):
            range_review(record | {"last": 9})

    def test_vote_is_bound_to_motion_and_prerequisites(self):
        self.assertEqual(meeting(self.vote)["closure_screen"], "failed")
        self.assertEqual(meeting(self.vote | {"route":"required_closure"})["closure_screen"], "passed")
        self.vote["yes"] = 5
        for key in ("quorum","noticed_open","permitted_purpose"):
            self.assertEqual(meeting(self.vote | {key: False})["closure_screen"], "failed")
            self.assertEqual(meeting(self.vote | {key: None})["closure_screen"], "review")
        for patch in ({"motion": "approve_contract"}, {"route": "other"}):
            self.assertEqual(meeting(self.vote | patch)["closure_screen"], "review")
        for patch in ({"yes": True}, {"yes": 6}, {"present": 0}, {"quorum": 1}):
            with self.assertRaises(ValueError):
                meeting(self.vote | patch)

    def test_passing_every_screen_still_grants_nothing(self):
        self.packet["slot"] = 4
        self.vote["yes"] = 4
        result = review(self.packet)
        self.assertTrue(result["work"]["timely_scope_match"])
        self.assertEqual(result["meeting"]["closure_screen"], "passed")
        self.assertFalse(result["authority_granted"])
        self.assertFalse(result["permits_execution"])
