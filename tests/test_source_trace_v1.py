"""Exercise dependencies using synthetic records only."""

import json
from pathlib import Path
import unittest

from commonwealth.source_trace_v1 import trace
from commonwealth.study_v1.engine import digest


class SourceTrace(unittest.TestCase):
    def setUp(self):
        base = Path(__file__).resolve().parents[1] / "examples"
        self.packet, self.data = [json.loads((base / name).read_text(encoding="utf-8"))
                                  for name in ("consultation-v1.json", "source-trace-v1.json")]
        self.rows = self.data["records"]

    def run_trace(self):
        return trace(self.packet, self.data)

    def change_sources(self, sources):
        self.packet["issues"][1]["sources"] = sources
        self.data["consultation_digest"] = digest(self.packet)

    def test_different_citations_can_reuse_an_observation(self):
        self.change_sources(["shift-register"])
        result = self.run_trace()
        self.assertEqual(result["shared_origins"], {"counter-log": ["connection", "counts"]})
        self.assertEqual(result["affected_records"], [
            "closure-brief", "counter-log", "october-boardings", "shift-register"])
        self.assertTrue(result["issues"]["counts"]["untraced"])
        self.assertTrue(result["issues"]["last-trip"]["untraced"])
        self.assertFalse(result["authority_granted"])
        self.assertEqual(result["independence"], "unassessed")

    def test_revisit_only_descendants_and_preserve_disputes(self):
        self.data["revisit"] = ["shift-register"]
        self.rows.reverse()
        r = self.run_trace()
        self.assertEqual(r["affected_records"], ["closure-brief", "shift-register"])
        self.assertEqual(r["issues"]["counts"]["revisit"], ["shift-register"])
        rider = r["issues"]["connection"]
        self.assertEqual(rider["revisit"], [])
        self.assertIn("review-disputed-summary", rider["consultation_follow_up"])
        self.assertIn("review-lost-opportunity", rider["consultation_follow_up"])

    def test_simulation_alone_cannot_supply_observation(self):
        self.change_sources(["connection-model"])
        self.assertFalse(self.run_trace()["issues"]["counts"]["has_reported_observation"])

    def test_no_double_count_through_a_diamond(self):
        self.change_sources(["closure-brief"])
        r = self.run_trace()
        self.assertEqual(r["shared_origins"]["counter-log"], ["connection", "counts"])
        self.assertEqual(len(r["issues"]["counts"]["origins"]), 3)

    def test_changed_objection_needs_a_new_trace(self):
        self.packet["issues"][0]["dispute"] = None
        with self.assertRaisesRegex(ValueError, "different consultation"):
            self.run_trace()

    def test_bad_references_and_cycles_are_rejected(self):
        for key in ("closure-brief", "no-record"):
            self.rows[3]["parents"] = [key]
            with self.assertRaises(ValueError):
                self.run_trace()

    def test_unknown_target_or_duplicate_record_is_rejected(self):
        self.data["revisit"] = ["absent"]
        with self.assertRaises(ValueError):
            self.run_trace()
        self.data["revisit"] = []
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError):
            self.run_trace()

    def test_no_implicit_origins(self):
        self.change_sources(["absent"])
        with self.assertRaisesRegex(ValueError, "undeclared"):
            self.run_trace()
        self.rows[0]["kind"] = "derived"
        with self.assertRaisesRegex(ValueError, "parents"):
            self.run_trace()
