import itertools
import unittest

from commonwealth.epistemic_review import claim_ready, reliance


class EpistemicReviewTests(unittest.TestCase):
    def test_complete_claim_table(self):
        for flags in itertools.product((False, True), repeat=7):
            expected = flags == (True, True, True, True, True, True, False)
            self.assertEqual(claim_ready(*flags), expected, flags)

    def test_all_reliance_combinations(self):
        for c, a, n in itertools.product((False, True), repeat=3):
            self.assertEqual(reliance(c, a, n), ((c and a), (c and a and n)))

    def test_adversarial_and_positive_controls(self):
        good = [True] * 6 + [False]
        # Each manipulation is a distinct necessary condition.
        for name, index in [
            ("unwarranted_prior_claim", 0),
            ("concealed_origin", 1),
            ("colluding_examiner", 2),
            ("sponsor_double_standard", 3),
            ("generalized_distrust", 4),
            ("blocked_correction", 5),
            ("unresolved_contrary_evidence", 6),
        ]:
            with self.subTest(name=name):
                bad = good.copy()
                bad[index] = not bad[index]
                self.assertFalse(claim_ready(*bad))
        self.assertTrue(claim_ready(*good))
        self.assertEqual(reliance(True, False, True), (False, False))
        self.assertEqual(reliance(True, True, False), (True, False))
        self.assertEqual(reliance(True, True, True), (True, True))

    def test_unknown_is_not_verified(self):
        for bad in (None, 1, "yes"):
            with self.assertRaises(ValueError):
                claim_ready(True, bad, True, True, True, True, False)
            with self.assertRaises(ValueError):
                reliance(True, True, bad)


if __name__ == "__main__":
    unittest.main()
