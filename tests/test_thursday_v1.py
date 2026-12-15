"""Exposed synthetic inputs. Check outcomes separately from the saved replay."""

from copy import deepcopy
from itertools import groupby, product
import json
from pathlib import Path
import unittest

from commonwealth.shared_goods_v1 import burden_path, shared_opportunity
from commonwealth.thursday_v1 import run

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class Thursday(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((EXAMPLES / "thursday-v1.json").read_text(encoding="utf-8"))
        self.readers = self.case["readers"]

    def test_four_arms_and_cost_bearers(self):
        base = run(self.case)["base"]
        self.assertIsNone(base["delivery"]["review"]["common_time"])
        self.assertTrue(all(p["book_before"] for p in base["delivery"]["review"]["readers"].values()))
        for key, expected in (("relocation", (0, 60)), ("remote", (60, 0)), ("repair", (60, 60))):
            review = base[key]["review"]
            self.assertEqual(tuple(review["readers"][k]["time"]["usable"]
                                   for k in ("Nora", "Arthur")), expected)
            self.assertEqual(review["common_time"]["longest"], min(expected))
            self.assertIsNone(review["participation_observed"])
        work = base["repair"]["work"]
        self.assertEqual(work["unpaid_minutes"], {"daughter": 120})
        self.assertEqual(work["paid_minutes"], {"library": 75, "caretaker": 15, "engineer": 90})
        self.assertEqual(work["credits"], 120)

    def test_matched_controls_and_paid_alternative(self):
        cells = run(self.case)["evening_comparisons"]
        self.assertEqual(len(cells), 9)
        for arm in ("relocation", "remote", "repair"):
            no, swap, paid = (cells[arm + "/" + choice]
                              for choice in ("none", "shift_swap", "respite"))
            self.assertFalse(no["feasible_within_budget"])
            self.assertTrue(swap["feasible_within_budget"])
            self.assertTrue(paid["feasible_within_budget"])
            self.assertEqual(paid["work"]["credits"] - swap["work"]["credits"], 36)
            self.assertNotIn("daughter", paid["work"]["unpaid_minutes"])
        self.assertEqual(cells["remote/respite"]["work"]["unpaid_minutes"], {"Arthur": 10})

    def test_equal_individual_totals_can_be_disjoint(self):
        self.readers["Nora"]["busy"] = [[600, 630]]
        self.readers["Arthur"]["busy"] = [[630, 660]]
        r = shared_opportunity(self.readers, "room", 600, 60, 30, True)
        self.assertEqual([v["time"]["longest"] for v in r["readers"].values()], [30, 30])
        self.assertEqual(r["common_time"]["usable"], 0)
        self.assertFalse(r["opportunity_supported"])

    def test_exhaustive_short_windows_against_independent_bit_masks(self):
        # Every pair of six-minute calendars, including interrupted shared time.
        for a, b in product(range(64), repeat=2):
            for who, mask in (("Nora", a), ("Arthur", b)):
                self.readers[who]["busy"] = [[i, i + 1] for i in range(6) if mask >> i & 1]
            r = shared_opportunity(self.readers, "room", 0, 6, 3, True)
            free = 63 ^ (a | b)
            longest = max((len(list(g)) for bit, g in groupby(f"{free:06b}")
                           if bit == "1"), default=0)
            self.assertEqual(r["common_time"]["usable"], free.bit_count())
            self.assertEqual(r["common_time"]["longest"], longest)
            self.assertEqual(r["opportunity_supported"], longest >= 3)

    def test_cover_releases_only_on_call_time_within_shift(self):
        self.readers["Arthur"]["busy"] = [[1100, 1110], [1105, 1115]]
        shift = dict(self.case["coverage"]["respite"], start=1090, minutes=50)
        result = shared_opportunity(self.readers, "room", 1080, 60, 30, True, shift)
        self.assertEqual(result["common_time"], {"nominal": 60, "usable": 35, "longest": 25})
        self.assertFalse(result["opportunity_supported"])

    def test_unknowns_and_refusal(self):
        self.readers["Nora"]["busy"] = None
        self.readers["Nora"]["choices"]["room"] = None
        self.case["coverage"]["shift_swap"]["confirmed"] = None
        review = run(self.case)["base"]["repair"]["review"]
        self.assertIsNone(review["common_time"])
        self.assertCountEqual(review["barriers"], ["support-unconfirmed", "Nora:schedule-unknown",
                                                   "Nora:choice-unknown"])
        self.assertFalse(review["opportunity_supported"])

    def test_support_is_specific_and_must_be_renewed(self):
        self.case["coverage"]["shift_swap"]["accepted"] = False
        report = run(self.case)
        self.assertTrue(report["evening_comparisons"]["repair/respite"]["feasible_within_budget"])
        self.assertFalse(report["base"]["repair"]["feasible_within_budget"])
        self.assertNotIn("daughter", report["challenges"]["next-week-no-cover"]["work"]["unpaid_minutes"])

    def test_time_neither_establishes_choice_nor_discharges_a_duty(self):
        report = run(self.case)
        self.assertTrue(report["base"]["repair"]["feasible_within_budget"])
        for label, record in report["challenges"].items():
            self.assertFalse(record["feasible_within_budget"], label)
        refused = report["challenges"]["remote-declined"]["review"]
        self.assertEqual(refused["common_time"]["longest"], 60)
        self.assertEqual(refused["barriers"], ["Nora:declined"])
        duty = report["prior_duties_all_plans"]["missed-discussion"]
        self.assertEqual(duty, {"status": "open", "owner": "librarian", "due": "Tuesday"})
        self.case["prior_obligations"][0]["evidence"] = "unreviewed letter"
        self.assertEqual(run(self.case)["prior_duties_all_plans"]["missed-discussion"]["status"],
                         "verify-evidence")

    def test_budget_cutoff_is_independent_of_shared_time(self):
        for budget in (119, 120):
            self.case["budget_credits"] = budget
            record = run(self.case)["base"]["repair"]
            self.assertTrue(record["review"]["opportunity_supported"])
            self.assertEqual(record["feasible_within_budget"], budget == 120)

    def test_rules_respond_to_changed_inputs_and_abstain(self):
        trace = run(self.case)["rule_rehearsal"]
        self.assertEqual([row["cheapest_shared"] for row in trace],
                         ["remote/shift_swap", "remote/respite", "relocation/respite", None])
        self.assertEqual(trace[0]["shared_without_unpaid_work"], "relocation/respite")
        self.case["steps"]["route"]["credits"] = 150
        self.assertEqual(run(self.case)["rule_rehearsal"][0]["cheapest_service"], "remote/shift_swap")
        self.case["budget_credits"] = 0
        self.assertTrue(all(v is None for row in run(self.case)["rule_rehearsal"] for v in row.values()))

    def test_reject_ambiguous_costs_and_impossible_times(self):
        for key, value in (("budget_credits", True), ("session_minutes", 0),
                           ("minimum_continuous_minutes", 61), ("version", "other")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                run(dict(self.case, **{key: value}))
        for steps in (["host", "host"], ["unknown"]):
            with self.assertRaises(ValueError):
                burden_path(self.case["steps"], steps)
        for low, high in ((30, 30), (-1, 4), (1, 1441), (False, 12)):
            self.readers["Nora"]["busy"] = [[low, high]]
            with self.assertRaises(ValueError):
                run(self.case)

    def test_replay_and_no_authority(self):
        before = deepcopy(self.case)
        report = run(self.case)
        saved = json.loads((EXAMPLES / "thursday-v1-results.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, report)
        self.assertEqual(self.case, before)
        self.assertFalse(report["authority_granted"])
        self.assertFalse(report["production_ready"])
        self.readers["Nora"]["account"] = "  My own words.  "
        revised = run(self.case)
        self.assertEqual(revised["supplied"]["readers"]["Nora"]["account"], "  My own words.  ")
        self.assertEqual(revised["base"], report["base"])
        self.assertNotEqual(revised["input_digest"], report["input_digest"])
