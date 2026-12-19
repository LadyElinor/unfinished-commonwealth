"""Finite review examples plus a separate exhaustive assignment oracle."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import unittest

from commonwealth.governance_v1 import run, schedule, time_review, trace

CASE = json.loads((Path(__file__).resolve().parents[1] /
                   "examples/governance-v1.json").read_text(encoding="utf-8"))


class Governance(unittest.TestCase):
    def test_retire_descendants_keep_separate_protection(self):
        before, at, after = run(CASE)["rules"]
        self.assertEqual(before["follow_up"], {})
        self.assertEqual(before["status"]["expanded@1"], "out-of-scope")
        self.assertEqual(at["lineage"]["handoff@3"],
                         ["handoff@3", "digest@2", "guide@1", "notice@1"])
        self.assertEqual(len(at["stale_under_source_only"]), 3)
        self.assertEqual(at["follow_up"]["N"]["action"], "reopen")
        self.assertEqual(at["follow_up"]["A"]["action"], "review-loss")
        self.assertEqual(at["follow_up"]["A"]["remaining"], ["access@1"])
        self.assertNotIn("K", at["follow_up"])
        self.assertEqual(at["status"], after["status"])
        self.assertEqual(at["status"]["access@1"], "retained")
        self.assertFalse(run(CASE)["permits_execution"])

    def test_silent_expansion_or_late_review(self):
        decisions = deepcopy(CASE["decisions"])
        decisions[0]["bases"] = ["expanded@1"]
        for tick, action in ((4, "reopen"), (7, "review-loss")):
            report = trace(CASE["nodes"][::-1], decisions, "notice@1", "booking", 5, tick)
            self.assertEqual(report["follow_up"]["N"]["action"], action)

    def test_ambiguous_records(self):
        for parent in ("lost", "digest@2", "handoff@3", " "):
            case = deepcopy(CASE)
            case["nodes"][2]["source"] = parent
            with self.assertRaises(ValueError):
                run(case)
        for field in ("nodes", "work", "decisions"):
            with self.assertRaises(ValueError):
                run(dict(CASE, **{field: CASE[field] * 2}))
        with self.assertRaises(ValueError):
            run(dict(CASE, withdraw="digest@2"))
        with self.assertRaises(ValueError):
            run(dict(CASE, scope="all"))

    def test_displacement_is_visible(self):
        rows = run(CASE)["capacity"]
        self.assertEqual(set(rows[0]["open"]), {"correction"})
        self.assertEqual(set(rows[1]["open"]), {"catalog"})
        self.assertEqual(rows[1]["reviewer"], "commissioner")
        self.assertEqual(rows[1]["open"]["catalog"]["by"], 3)
        self.assertEqual(set(rows[3]["assignment"]), {"urgent", "correction"})
        self.assertFalse(rows[5]["all_fit"])
        self.assertTrue(rows[7]["all_fit"])
        self.assertIsNone(rows[7]["reviewer"])

    def test_joint_feasibility_against_all_small_matchings(self):
        # Every 3-task 3-slot availability matrix. Brute force permits gaps.
        slots = [0, 1, 2]
        choices = [[t for t, allowed in zip(slots, flags) if allowed]
                   for flags in product((0,1), repeat=3)]
        for options in product(choices, repeat=3):
            work = [dict(id=str(i), owner="desk", kind=kind, slots=opt, by=3)
                    for i, (kind, opt) in enumerate(zip(("ordinary","repair","urgent"),options))]
            possible = []
            for plan in product(*[o + [None] for o in options]):
                used = [v for v in plan if v is not None]
                if len(used) == len(set(used)):
                    possible.append((sum(v is not None for v in plan[1:]),len(used)))
            result = schedule(work, slots, "commissioner", True)["assignment"]
            self.assertEqual((len(set(result) & {"1","2"}), len(result)), max(possible))
            self.assertEqual(len(set(result.values())), len(result))
            self.assertTrue(all(t in options[int(i)] for i,t in result.items()))

    def test_no_budget_or_consent_by_duplication(self):
        for supply in ([1, 1], [False], [-1]):
            with self.assertRaises(ValueError):
                schedule(CASE["work"], supply, "office", True)
        offers = run(CASE)["rotation"]
        self.assertEqual([(o["decision"], o["refusal_cost"]) for o in offers
                          if o["screen_passes"]], [("yes", 0)])
        self.assertFalse(any(o["commitment_created"] for o in offers))
        with self.assertRaises(ValueError):
            time_review(dict(CASE["volunteer"], refusal_cost=False))
