from dataclasses import replace
import json
import unittest
from unittest.mock import patch

import cascade_pairs as cp


class MatchedPolicyTests(unittest.TestCase):
    def setUp(self):
        self.report = json.loads(cp.serialize(cp.evaluate()))
        self.cases = {row["case"]: row for row in self.report["trials"]}

    def test_pair_identity_and_exactly_one_change(self):
        self.assertEqual(len(self.cases), 12)
        self.assertEqual(len(self.report["trials"]), 12)
        for pair in cp.pairs():
            with self.subTest(case=pair.name):
                change = self.cases[pair.name]["change"]
                group, key = change["field"].split(".")
                before = getattr(pair.before, group)
                self.assertEqual(change["before"], getattr(before, key))
                altered = replace(before, **{key: change["after"]})
                self.assertEqual(replace(pair.before, **{group: altered}), pair.after)
                self.assertNotEqual(pair.before, pair.after)

    def test_reject_no_change_and_compound_changes(self):
        expiry = cp.pairs()[0]
        with self.assertRaises(ValueError):
            replace(expiry, after=expiry.before).change()
        compound = replace(expiry.after, live=replace(expiry.after.live, stay=True))
        with self.assertRaises(ValueError):
            replace(expiry, after=compound).change()

    def test_independent_reason_contract(self):
        blocked = {"expiry": "expired-or-future", "assessor-conflict": "role-conflict",
                   "close-with-stale-review": "incident-epoch-mismatch",
                   "raise-objection": "objection-open", "impose-stay": "stay-active",
                   "lift-stay-under-objection": "objection-open"}
        clear = {"before-expiry", "renew-for-current-epoch", "lift-stay",
                 "renew-window", "resolve-objection", "restore-independent-assessor"}
        self.assertEqual(set(self.cases), set(blocked) | clear)
        for name, row in self.cases.items():
            expected = [] if name in clear else [blocked[name]]
            self.assertEqual(row["expected"], expected)
            self.assertEqual(row["results"]["reference"]["observed"], expected)
        self.assertEqual(self.cases["expiry"]["change"], dict(field="live.now", before=9, after=10))
        self.assertEqual(self.cases["expiry"]["before"]["review"]["valid_until"], 10)

    def test_error_directions_and_denominators(self):
        self.assertEqual((self.report["blocked"], self.report["clear"]), (6, 6))
        expected = {"always-clear": (6, 0, 6), "always-block": (0, 6, 0),
                    "stale-state": (4, 5, 1), "reference": (0, 0, 12)}
        for policy, (a, b, c) in expected.items():
            self.assertEqual(self.report["totals"][policy],
                             dict(false_clearances=a, false_holds=b, exact_reasons=c))
        self.assertTrue(self.cases["impose-stay"]["results"]["always-clear"]["false_clearance"])
        self.assertTrue(self.cases["renew-window"]["results"]["always-block"]["false_hold"])

    def test_right_hold_with_outdated_reason(self):
        for case, reason in (("close-with-stale-review", "incident-open"),
                             ("lift-stay-under-objection", "stay-active")):
            stale = self.cases[case]["results"]["stale-state"]
            self.assertFalse(stale["false_clearance"] or stale["false_hold"])
            self.assertFalse(stale["exact"])
            self.assertEqual(stale["extra"], [reason])
            self.assertEqual(stale["missing"], [])

    def test_changed_live_screen_exposes_false_clearance(self):
        original = cp.assess

        def ignore_expiry(review, live):
            return tuple(x for x in original(review, live) if x != "expired-or-future")

        expiry = cp.pairs()[0]
        with patch.object(cp, "pairs", return_value=(expiry,)), patch.object(cp, "assess", ignore_expiry):
            result = cp.evaluate()["trials"][0]["results"]["reference"]
        self.assertTrue(result["false_clearance"])
        self.assertEqual(result["missing"], ["expired-or-future"])
