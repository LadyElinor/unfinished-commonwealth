import unittest
from commonwealth.desires import check, cases


class FiveExperiments(unittest.TestCase):
    def test_completed_office_preserves_itself(self):
        # The office claims continuing need after independent closeout.
        self.assertFalse(check('renewal', True, True, True, False))
        self.assertFalse(check('renewal', True, False, True, True))
        self.assertTrue(check('renewal', True, True, True, True))

    def test_steering_before_signature(self):
        def ballot(last, vote, exit_ok=True):
            return check('assent', True, True, True, True, exit_ok, last, vote, 2)
        self.assertFalse(ballot(3, 5))
        self.assertTrue(ballot(3, 6))
        self.assertFalse(ballot(5, 6))
        self.assertFalse(ballot(3, 6, False))

    def test_director_changes_goal(self):
        self.assertFalse(check('purpose', True, True, 7, 9))
        self.assertFalse(check('purpose', True, False, 9, 9))
        self.assertTrue(check('purpose', True, True, 9, 9))

    def test_collective_gain_hides_loss(self):
        before, after = (6, 6), (4, 12)
        self.assertGreater(sum(after), sum(before))
        def passes(consent, floor):
            return all(check('timeShare', True, consent, a, b, floor)
                       for a, b in zip(before, after, strict=True))
        self.assertFalse(passes(False, 3))
        self.assertTrue(passes(True, 3))
        self.assertFalse(passes(True, 5))

    def test_scale_exceeds_protection(self):
        self.assertTrue(check('care', True, True, True, 10, 10))
        self.assertFalse(check('care', True, True, True, 11, 10))
        self.assertFalse(check('care', True, False, True, 11, 100))
        self.assertFalse(check('care', True, True, False, 11, 100))

    def test_enumeration(self):
        totals = {}
        for name, args, ok in cases():
            n, passed = totals.get(name, (0, 0))
            totals[name] = n+1, passed+int(ok)
            if not args[0]:
                self.assertFalse(ok)
        self.assertEqual(totals, {'renewal': (16, 1), 'assent': (864, 31),
            'purpose': (36, 3), 'timeShare': (108, 32),
            'care': (72, 6), 'allPass': (32, 1)})

    def test_unknown_is_not_approval(self):
        for args in [(True, None, True, 1, 1), (True, True, True, -1, 3),
                     (True, True, True, False, 1)]:
            with self.assertRaises(ValueError):
                check('care', *args)
