from dataclasses import replace
from itertools import product
import unittest
from commonwealth.inclusion import Assurance, Cohort, Observation, cohort_pass, passes, review

class Tests(unittest.TestCase):
    def setUp(self):
        self.registry={"priority":frozenset("abcdefghij"),"other":frozenset("klmnopqrst")}
        self.thresholds={"priority":6,"other":6}
        self.obs={x:Observation(0,1) for x in "abcdefghijklmnopqrst"}
    def screen(self, **changes):
        return review(**(dict(registry=self.registry, thresholds=self.thresholds,
                             observations=self.obs, assurance=Assurance()) | changes))
    def test_positive_control(self): self.assertTrue(self.screen()["passed"])
    def test_elite_only(self):
        o={x:Observation(0,0 if x in "abcdefghi" else 1000) for x in self.obs}
        self.assertFalse(self.screen(observations=o)["passed"])
    def test_outsized_gain_cannot_buy_rights(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),equal_rights=False))["passed"])
    def test_connection_not_reliability(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),reliable=False))["passed"])
    def test_forced_exit(self):
        r=self.screen(assurance=replace(Assurance(),support=False))
        self.assertFalse(r["passed"]); self.assertFalse(r["care_eligibility_changed"])
    def test_unanswerable(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),answerable=False))["passed"])
    def test_provider_review(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),independent=False))["passed"])
    def test_denominator_move(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),frozen=False))["passed"])
    def test_unmatched(self):
        self.assertFalse(self.screen(assurance=replace(Assurance(),comparable=False))["passed"])
    def test_disappearance(self):
        o=dict(self.obs); del o["a"]
        self.assertEqual(self.screen(observations=o)["unobserved"],1)
        self.assertFalse(self.screen(observations=o)["passed"])
    def test_substitution_equal_count(self):
        o=dict(self.obs); del o["a"]; o["z"]=Observation(0,1)
        r=self.screen(observations=o); self.assertFalse(r["passed"])
        self.assertEqual((r["unobserved"],r["unexpected"]),(1,1))
    def test_zero_threshold(self):
        with self.assertRaises(ValueError): self.screen(thresholds={"priority":0,"other":6})
    def test_empty_population(self):
        with self.assertRaises(ValueError): self.screen(registry={},thresholds={})
    def test_unknown_assurance(self):
        with self.assertRaises(ValueError): self.screen(assurance=replace(Assurance(),support=None))
    def test_overlap(self):
        r=self.screen(registry=self.registry | {"rural":frozenset("abc")}, thresholds=self.thresholds | {"rural":2})
        self.assertTrue(r["passed"])
    def test_threshold_boundary(self):
        for k in (5,6,7):
            o=dict(self.obs)
            for x in "abcdefghij"[k:]: o[x]=Observation(0,0)
            self.assertEqual(self.screen(observations=o)["passed"],k>=6)
    def test_exhaustive_gates(self):
        for flags in product((False,True), repeat=8):
            a=Assurance(*flags)
            for c in (Cohort(2,2,2,1), Cohort(2,1,1,1), Cohort(2,2,0,1)):
                self.assertEqual(passes(a,[c]),all(flags) and c == Cohort(2,2,2,1))
    def test_exhaustive_counts(self):
        for t,o,i,r in product(range(3),repeat=4):
            self.assertEqual(cohort_pass(Cohort(t,o,i,r)), t>0 and o==t and r>0 and i>=r and i<=t)
if __name__ == "__main__": unittest.main()
