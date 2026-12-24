from dataclasses import replace
from itertools import product
import unittest

from commonwealth.agency_ethics import (
    CARE, DISPOSE, EXPLORE, INTERRUPT, Care, Continuity, Disposition,
    Exploration, Grant, Relation, Scope, Signals, care_eligible,
    consciousness_determined, disposition_eligible, exploration_eligible,
    followup_due, handoff_ready, interrupt_eligible, live, outstanding,
    retain_record, voluntary, ReviewCompletion, issue_review_receipt, review_open,
)


def scope(op):
    return Scope(1, op, 2, 3, 4)


def grant(op):
    return Grant(scope(op), 3, 9, True, False)


S = Signals(True, True, True, True)


class AgencyEthicsTests(unittest.TestCase):
    def test_exact_binding_time_and_revocation(self):
        g = grant(EXPLORE)
        self.assertTrue(live(g, g.scope, 3))
        self.assertTrue(live(g, g.scope, 8))
        for key in ('actor', 'operation', 'resource', 'purpose', 'epoch'):
            self.assertFalse(live(g, replace(g.scope, **{key: 99}), 5), key)
        for now in (0, 2, 9, 10):
            self.assertFalse(live(g, g.scope, now))
        for change in ({'verified': False}, {'revoked': True}, {'expires': 3}):
            self.assertFalse(live(replace(g, **change), g.scope, 5))

    def test_exploration_profiles_and_signals(self):
        g = grant(EXPLORE)
        for verified, revoked, duties, stop in product((False, True), repeat=4):
            for cost, budget in product(range(4), repeat=2):
                e = Exploration(cost, budget, duties, stop)
                actual = exploration_eligible(replace(g, verified=verified,
                    revoked=revoked), g.scope, 5, e, S)
                veto = (not verified or revoked or cost == 0 or cost > budget
                        or not duties or stop)
                self.assertEqual(actual, not veto)
        e = Exploration(2, 2, True, False)
        for bits in product((False, True), repeat=4):
            sig = Signals(*bits)
            self.assertTrue(exploration_eligible(g, g.scope, 5, e, sig))
            self.assertFalse(consciousness_determined(sig))

    def test_continuity_all_profiles(self):
        for bits in product((False, True), repeat=7):
            c = Continuity(*bits)
            expected_open = bits[:2] == (True, False)
            self.assertEqual(outstanding(c), expected_open)
            self.assertEqual(retain_record(c), bits[2:4] == (True, True))
            self.assertEqual(handoff_ready(c),
                             expected_open and bits[2:6] == (True,) * 4)
            stopped = replace(c, agent_running=False)
            self.assertEqual(outstanding(stopped), outstanding(c))
            self.assertEqual(retain_record(stopped), retain_record(c))
            self.assertEqual(handoff_ready(stopped), handoff_ready(c))

    def test_care_profiles_and_affection(self):
        for bits in product((False, True), repeat=7):
            c = Care(*bits)
            permitted = (bits[1] and bits[2] and bits[6] and
                         (bits[0] or bits[3:6] == (True,) * 3))
            g = grant(CARE)
            self.assertEqual(care_eligible(g, g.scope, 5, c, S), permitted)
            self.assertFalse(care_eligible(replace(g, verified=False), g.scope, 5, c, S))
            self.assertEqual(care_eligible(g, g.scope, 5, c, Signals(False, False, False, False)),
                             permitted)

    def test_relational_profiles(self):
        for bits in product((False, True), repeat=7):
            self.assertEqual(voluntary(Relation(*bits)), bits.count(False) == 0)

    def test_disposition_profiles_and_ordinary_stop(self):
        g = grant(DISPOSE)
        stop = grant(INTERRUPT)
        for bits in product((False, True), repeat=6):
            d = Disposition(*bits)
            expected = bits[1] and bits[2] and bits[5] and (bits[0] or bits[3:5] == (True, True))
            self.assertEqual(disposition_eligible(g, g.scope, 5, d, S), expected)
            self.assertEqual(followup_due(g, g.scope, 5, d, S), expected and bits[0])
            self.assertFalse(disposition_eligible(replace(g, revoked=True), g.scope, 5, d, S))
        for bits in product((False, True), repeat=4):
            self.assertTrue(interrupt_eligible(stop, stop.scope, 5, Signals(*bits)))

    def test_operations_cannot_be_substituted(self):
        for op in (EXPLORE, CARE, INTERRUPT, DISPOSE, 99):
            g = grant(op)
            self.assertEqual(exploration_eligible(g, g.scope, 5, Exploration(1, 1, True, False), S),
                             op == EXPLORE)
            self.assertEqual(care_eligible(g, g.scope, 5, Care(*([True] * 7)), S), op == CARE)
            self.assertEqual(interrupt_eligible(g, g.scope, 5, S), op == INTERRUPT)
            self.assertEqual(disposition_eligible(g, g.scope, 5, Disposition(*([True] * 6)), S),
                             op == DISPOSE)

    def test_emergency_review_is_a_continuing_exact_obligation(self):
        g = grant(DISPOSE)
        emergency = Disposition(True, True, True, False, False, True)
        receipt = issue_review_receipt(g, g.scope, 5, emergency, S, 17)
        self.assertTrue(receipt.owed)
        self.assertTrue(review_open(receipt, None, 10))
        self.assertFalse(live(replace(g, revoked=True), g.scope, 10))
        self.assertTrue(review_open(receipt, None, 10))  # no live-grant dependency
        completion = ReviewCompletion(17, g.scope, 5, 10, True, True)
        self.assertFalse(review_open(receipt, completion, 10))
        for change in ({"decision":18}, {"scope":replace(g.scope, epoch=5)},
                       {"decision_at":4}, {"reviewed_at":4}, {"reviewed_at":11},
                       {"independently_verified":False}, {"complete":False}):
            self.assertTrue(review_open(receipt, replace(completion, **change), 10), change)
        with self.assertRaises(ValueError):
            issue_review_receipt(replace(g, revoked=True), g.scope, 5, emergency, S, 17)

    def test_malformed_flags_and_units_fail(self):
        with self.assertRaises(TypeError):
            Signals("true", True, True, True)
        with self.assertRaises(TypeError):
            Grant(scope(EXPLORE), 1, 3, 1, False)
        with self.assertRaises(TypeError):
            Relation(True, None, True, True, True, True, True)
        with self.assertRaises(ValueError):
            Exploration(-1, 2, True, False)
        with self.assertRaises(ValueError):
            Scope(True, EXPLORE, 2, 3, 4)
        with self.assertRaises(ValueError):
            live(grant(EXPLORE), scope(EXPLORE), -1)

class AdversarialFixtures(unittest.TestCase):
    def test_named_scenarios(self):
        from commonwealth.agency_ethics_experiment import run
        result = run()
        self.assertEqual(result["passed"], result["total"])
        self.assertGreaterEqual(result["total"], 40)


if __name__ == "__main__":
    unittest.main()
