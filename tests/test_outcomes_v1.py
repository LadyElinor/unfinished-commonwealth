"""Exposed examples of differences that must survive an outcome review."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from commonwealth.outcomes_v1 import lived_outcome_review, temporal_autonomy


class Outcomes(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "outcomes-v1.json"
        self.case = json.loads(path.read_text(encoding="utf-8"))
        self.carer = self.case["people"][1]
        self.action = self.case["action"]
        self.nodes = self.case["correction"]["records"]

    def review(self):
        return lived_outcome_review(self.case)

    def test_completed_on_time_but_visit_late(self):
        procedure = self.case["procedure"]
        self.assertLess(procedure["completed"], self.case["deadline"])
        self.assertEqual(self.review()["delivery_timing"], "late")
        procedure["delivered"] = self.case["deadline"]
        self.assertEqual(self.review()["delivery_timing"], "within-window")
        procedure["delivered"] = None
        self.assertEqual(self.review()["delivery_timing"], "deadline-passed-unconfirmed")
        self.case["deadline"] = self.case["as_of"]
        self.assertEqual(self.review()["delivery_timing"], "unconfirmed")

    def test_transferred_work_and_missing_cost(self):
        labor = self.review()["labor"]
        self.assertEqual(labor["saved_minutes_known"], 600)
        self.assertEqual(labor["added_minutes_known"], 1200)
        self.assertEqual(labor["missing"], ["other"])
        self.assertIsNone(labor["change_by_party"]["other"])

    def test_on_call_is_not_respite(self):
        self.assertEqual(self.review()["time"]["carer"],
                         {"nominal": 240, "usable": 0, "longest": 0})
        self.carer["window"]["unavailable"] = None
        self.assertIsNone(self.review()["time"]["carer"]["longest"])

    def test_equal_minutes_distinct_opportunities(self):
        window = {"minutes": 60, "unavailable": [[40, 45], [10, 20], [15, 25]]}
        split = temporal_autonomy(window)
        window["unavailable"] = [[0, 10], [10, 20]]
        whole = temporal_autonomy(window)
        self.assertEqual(split["usable"], whole["usable"])
        self.assertEqual((split["longest"], whole["longest"]), (15, 40))

    def test_inaccessible_appointment_demands_review(self):
        self.action["capacity"]["time"] = "supported"
        self.assertEqual(self.review()["capacity"]["barriers"], ["access"])
        self.assertTrue(self.review()["capacity"]["requires_capacity_review"])
        self.action["capacity"] = None
        self.assertTrue(self.review()["capacity"]["requires_capacity_review"])
        self.action["capacity"] = dict.fromkeys(("time", "notice", "access"), "supported")
        self.assertFalse(self.review()["capacity"]["requires_capacity_review"])
        self.assertFalse(self.review()["authority_granted"])

    def test_correction_must_reach_indirect_decisions(self):
        self.assertEqual(self.review()["correction"], {
            "rota": "steps-reported", "attendance": "reconsider",
            "eligibility": "verify-receipt"})
        self.nodes[1].update(reviewed=420, repair="none-due")
        self.nodes[2].update(received=399, reviewed=421, repair="owed")
        self.assertEqual(self.review()["correction"]["eligibility"], "verify-receipt")
        self.nodes[2]["received"] = 420
        self.assertEqual(self.review()["correction"]["eligibility"], "check-repair")
        self.nodes[2]["repair"] = "delivered"
        self.assertEqual(self.review()["correction"]["eligibility"], "steps-reported")

    def test_cycle_and_unrelated_record(self):
        self.nodes[0]["uses"] = ["eligibility"]
        self.nodes.append(dict(self.nodes[0], id="unrelated", uses=[]))
        self.assertEqual(set(self.review()["correction"]), {"rota", "attendance", "eligibility"})

    def test_authorized_repair_leaves_another_duty(self):
        self.action["mandate"] = "visit-grant"
        self.case["procedure"]["reassessed"] = 550
        self.case["duties"].append(dict(self.case["duties"][0], id="refund",
                                        discharge_evidence="payment-receipt"))
        self.assertEqual(self.review()["duties_without_discharge_evidence"], ["replacement-visit"])

    def test_accurate_prediction_does_not_issue_a_mandate(self):
        self.action["prediction_correct"] = True
        self.assertTrue(self.review()["mandate_missing"])
        self.assertFalse(self.review()["authority_granted"])

    def test_trustee_prevents_loss_but_stay_is_unbounded(self):
        self.action.update(protective=True, mandate="aquifer-stay")
        self.case["procedure"]["delivered"] = 200
        self.assertTrue(self.review()["protection_without_expiry"])
        self.action["expires"] = self.case["as_of"]
        self.assertTrue(self.review()["expired"])
        self.assertFalse(self.review()["authority_granted"])

    def test_only_completers_replied(self):
        self.case["people"][0]["account"] = None
        self.carer["account"] = "Excellent service."
        self.assertEqual(self.review()["attention"]["unheard_groups"], ["staff", "withdrew"])

    def test_timely_procedure_and_reported_injustice_coexist(self):
        self.case["procedure"].update(delivered=200, reassessed=250)
        self.carer.update(account="  Unfair.\nMy sister covered.  ", interpretation="Satisfied.")
        before = deepcopy(self.case)
        report = self.review()
        self.assertEqual(self.case, before)
        self.assertEqual(report["delivery_timing"], "within-window")
        self.carer["account"] = "Changed later."
        self.assertEqual(report["supplied"], before)
        self.assertNotEqual(report["packet_digest"], self.review()["packet_digest"])

    def test_invalid_inputs(self):
        for target, key, value in [
            (self.nodes[0], "uses", ["unknown"]),
            (self.nodes[1], "id", "rota"),
            (self.carer, "before", True),
            (self.carer["window"], "unavailable", [[0, 241]]),
            (self.case["procedure"], "completed", 601),
            (self.action, "capacity", {}),
            (self.case, "version", "new"),
        ]:
            with self.subTest(key=key):
                old = target[key]
                target[key] = value
                with self.assertRaises(ValueError):
                    self.review()
                target[key] = old
