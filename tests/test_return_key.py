import unittest
from dataclasses import replace

from commonwealth.return_key import Option, Review, experiment


class ReturnKeyTests(unittest.TestCase):
    def setUp(self):
        self.key = Option(frozenset({'enter', 'copy'}), True, True)
        self.visit = replace(self.key, rights=frozenset({'enter'}))
        self.r = Review(4, 5, False, True, (self.key, self.visit), frozenset({'fix'}))

    def test_exhaustive(self):
        self.assertEqual(experiment(), dict(cases=12288, permitted=237, excess=19,
                                            tied=8, incomparable=18))

    def test_hidden_option(self):
        self.assertFalse(replace(self.r, complete=False, options=(self.key,)).permits(self.key))
        self.assertFalse(self.r.permits(replace(self.visit, rights=frozenset())))

    def test_cost_shift_or_no_permission(self):
        for change in (dict(adequate=False), dict(authorized=False)):
            alt = replace(self.visit, **change)
            r = replace(self.r, options=(alt, self.key))
            self.assertTrue(r.permits(self.key))
            self.assertFalse(r.permits(alt))

    def test_surrender_beats_extension(self):
        after = self.r.hand_back(frozenset({'fix'}))
        self.assertFalse(replace(after, expiry=99).permits(self.visit))
        self.assertEqual(after.outstanding, frozenset({'fix'}))

    def test_appeal_cannot_expand_access(self):
        self.assertFalse(replace(self.r, outstanding=frozenset({'urgent'})).permits(self.key))
        self.assertTrue(self.r.permits(self.visit))
        self.assertFalse(replace(self.r, now=-1).permits(self.visit))
