import json
from pathlib import Path
import unittest

from commonwealth.hindrance_v1 import review
from commonwealth.thursday_v1 import run


class Hindrance(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((Path(__file__).resolve().parents[1] /
                                "examples/thursday-v1.json").read_text(encoding="utf-8"))
        self.a, self.b = "repair/shift_swap", "relocation/shift_swap"
        self.w = {key: dict(mandated=True, protects=True) for key in (self.a, self.b)}

    def check_routes(self, *reports):
        return review(self.case, self.a, self.b, self.w, list(reports))

    def test_apparent_saving_transfers_work(self):
        r = self.check_routes()
        self.assertEqual(r["credit_change"], -88)
        self.assertIn(dict(kind="paid_minutes", party="library", minutes=5), r["labor_changes"])
        self.assertFalse(r["lighter_alternative"])
        self.assertFalse(r["authority_granted"])
        self.assertEqual(r["reports"], {"Nora": "unknown", "Arthur": "unknown"})

    def test_no_transfer_and_protection(self):
        self.case["steps"]["booking"]["minutes"] = 15
        self.assertTrue(self.check_routes()["lighter_alternative"])
        for field in ("mandated", "protects"):
            for state in (False, None):
                self.w[self.b][field] = state
                self.assertFalse(self.check_routes()["lighter_alternative"])
            self.w[self.b][field] = True
        self.case["coverage"]["shift_swap"]["accepted"] = False
        self.assertFalse(self.check_routes()["lighter_alternative"])
        self.assertTrue(self.check_routes()["reconsider"])

    def test_claims_do_not_close_duties(self):
        original = run(self.case)
        report = dict(digest=original["input_digest"], route=self.a,
                      reader="Nora", participated=True)
        self.assertEqual(self.check_routes(report)["reports"]["Nora"], "reported-present")
        against = dict(report, participated=False)
        r = self.check_routes(report, against)
        self.assertEqual(r, self.check_routes(against, report, report))
        self.assertEqual(r["reports"], {"Nora": "conflict", "Arthur": "unknown"})
        self.assertEqual(r["duties"], original["prior_duties_all_plans"])
        for change in [dict(route=self.b), dict(digest="stale"), dict(reader="Other"),
                       dict(participated=1), dict(rank="chair")]:
            with self.assertRaises(ValueError):
                self.check_routes(dict(report, **change))

    def test_unknown_mandate_and_bad_flags(self):
        self.w[self.a]["mandated"] = None
        self.assertTrue(self.check_routes()["reconsider"])
        self.w[self.b]["protects"] = 1
        with self.assertRaises(ValueError):
            self.check_routes()
