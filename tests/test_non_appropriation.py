import unittest
from itertools import product
from dataclasses import replace

from non_appropriation import Case, assess


class NonAppropriationTests(unittest.TestCase):
    def test_all_profiles(self):
        for bits in product((False, True), repeat=13):
            c = Case(*bits)
            veto = False in (c.mandate, c.live, c.scoped, c.safe_exit,
                             c.conscience_free)
            refused = not c.consent and sum((c.urgent, c.necessary, c.reviewed)) < 3
            self.assertEqual(assess(c), (not (veto or refused),
                             (c.duty, c.delivered) == (True, False)), c)
            self.assertEqual(assess(c), assess(replace(
                c, dependent=not c.dependent, grateful=not c.grateful)))
            self.assertEqual(assess(replace(c, mandate=False)),
                             (False, assess(c)[1]))

    def test_housing_and_handoff(self):
        ride = Case(True, True, True, True, False, False, False,
                    True, True, True, True, True, False)
        self.assertEqual(assess(ride), (True, True))
        for field in ('consent', 'live', 'scoped', 'safe_exit', 'conscience_free'):
            self.assertEqual(assess(replace(ride, **{field: False})), (False, True))
        self.assertEqual(assess(replace(ride, mandate=False, delivered=True)),
                         (False, False))
        with self.assertRaises(TypeError):
            replace(ride, consent="false")
