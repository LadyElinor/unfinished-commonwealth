import unittest
from dataclasses import replace
from commonwealth.consultative_unity import GOOD, OBSERVED, DECISION_CHECKS, OUTCOME_CHECKS, ready, closed, sweep

class ConsultativeUnityTests(unittest.TestCase):
    def test_valid_without_unanimity(self):
        self.assertTrue(ready(GOOD))
        self.assertTrue(closed(OBSERVED))
    def test_no_compensation(self):
        for field in DECISION_CHECKS:
            for value in (None,False,1,'verified'):
                with self.subTest(field=field,value=value):
                    self.assertFalse(ready(replace(GOOD,**{field:value},unanimous=True,confident=True)))
    def test_refusal_and_dissent(self):
        self.assertFalse(ready(replace(GOOD,refusal_protected=False,unanimous=True)))
        self.assertFalse(ready(replace(GOOD,dissent_preserved=False,unanimous=True)))
        self.assertFalse(ready(replace(GOOD,owed_access_protected=False)))
    def test_binding_and_expiry(self):
        for updates in ({'scope':0,'reviewed_scope':0},{'reviewed_scope':9},{'reviewed_revision':1},
                        {'now':4},{'now':5},{'now':-1},{'scope':True},{'revision':0,'reviewed_revision':0}):
            self.assertFalse(ready(replace(GOOD,**updates)))
    def test_forgiveness_and_intention_not_delivery(self):
        for field in OUTCOME_CHECKS:
            for value in (None,False,1,'verified'):
                self.assertFalse(closed(replace(OBSERVED,**{field:value},forgiven=True)))
        self.assertFalse(closed(replace(OBSERVED,observed_scope=9)))
        self.assertFalse(closed(replace(OBSERVED,observed_revision=1)))
        self.assertFalse(closed(replace(OBSERVED,scope=0,observed_scope=0)))
    def test_finite_adversarial_sweep(self):
        self.assertEqual(sweep(),dict(decision_cases=26244,admitted=4,outcome_cases=162,settled=2))

if __name__ == '__main__':
    unittest.main()
