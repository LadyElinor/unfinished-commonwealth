"""Explicit matched adversarial cases, positive controls and exhaustive invariants."""
import itertools
import unittest
try:
    from commonwealth import meaning_opportunity as m
except ModuleNotFoundError:
    import meaning_opportunity as m

class OpportunityTests(unittest.TestCase):
    def test_optional_survey_penalty_and_control(self):
        self.assertEqual(m.survey_loss(True,m.S,m.C),m.S)
        self.assertEqual(m.survey_loss(True,m.S,m.S),m.C)
        self.assertEqual(m.survey_loss(False,m.S,m.C),m.U)
        self.assertEqual(m.survey_loss(True,m.S,m.U),m.U)

    def test_empty_room_same_count(self):
        self.assertEqual(m.provision(m.S,m.S,False),m.S)
        self.assertEqual(m.provision(m.C,m.S,False),m.C)
        self.assertEqual(m.provision(m.U,m.S,False),m.U)

    def test_retained_bell(self):
        self.assertEqual(m.provision(m.S,m.C,False),m.C)
        self.assertFalse(m.closure(m.C,m.U,False))
        self.assertTrue(m.closure(m.S,m.U,False))

    def test_same_attendance_no_inferred_choice(self):
        self.assertEqual(m.exercise(m.Choice.unknown,True,True,True),m.Choice.unknown)
        self.assertEqual(m.exercise(m.Choice.accepted,True,False,True),m.Choice.unknown)
        self.assertEqual(m.exercise(m.Choice.accepted,True,True,True),m.Choice.accepted)

    def test_private_meaning(self):
        self.assertIsNone(m.report(False,True,1))
        self.assertIsNone(m.report(True,False,1))
        self.assertIsNone(m.report(True,True,None))
        self.assertEqual(m.report(True,True,1),1)
        self.assertEqual(m.report(True,True,2),2)

    def test_separately_warranted_outcome(self):
        self.assertFalse(m.inquiry(True,False,True,True,True,True,True))
        self.assertTrue(m.inquiry(True,True,False,False,False,False,True))
        self.assertTrue(m.inquiry(False,False,True,True,True,True,True))
        self.assertFalse(m.inquiry(False,True,False,True,True,True,True))
        self.assertFalse(m.inquiry(False,True,True,True,True,False,True))

    def test_correction_reopens_despite_feedback(self):
        self.assertEqual(m.provision(m.S,m.S,True),m.U)
        self.assertFalse(m.closure(m.S,m.S,True))
        self.assertTrue(m.closure(m.C,m.S,False))

    def test_exhaustive_noncompensation(self):
        for choice,a,e,c in itertools.product(m.Choice,m.B,m.B,m.B):
            out=m.exercise(choice,a,e,c)
            if choice is m.Choice.declined:
                self.assertEqual(out,m.Choice.declined)
            if out is m.Choice.accepted:
                self.assertEqual(choice,m.Choice.accepted)
                self.assertTrue(a and e and c)
        for o,c,p,n,r,i,s in itertools.product(m.B,repeat=7):
            result=m.inquiry(o,c,p,n,r,i,s)
            self.assertEqual(result,(c and s) if o else (p and n and r and i and s))
        for d,a,q in itertools.product(m.Evidence,m.Evidence,m.B):
            self.assertEqual(m.closure(d,a,q),not q and m.S in (d,a))
            if q:
                self.assertFalse(m.closure(d,a,q))

if __name__ == "__main__":
    unittest.main()
