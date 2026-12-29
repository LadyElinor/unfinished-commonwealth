import unittest
from dataclasses import replace
from itertools import product

try:
    from commonwealth.scientific_correction import Use, impacted, outstanding, review_ready, independent_roots, benefit_ready, screening_ready
except ModuleNotFoundError as error:
    if error.name != "commonwealth":
        raise
    from scientific_correction import Use, impacted, outstanding, review_ready, independent_roots, benefit_ready, screening_ready

class ScientificCorrectionTest(unittest.TestCase):
    def setUp(self):
        self.rows = (Use("paper"), Use("review", ("paper",), ("journal",)),
                     Use("renewal", ("review",), ("grant-office", "patients")),
                     Use("independent-trial"), Use("unknown-use", ancestry_known=False))
        self.withdrawn = frozenset({"paper"})

    def test_transitive_material_reliance(self):
        self.assertEqual(impacted(self.rows, self.withdrawn), {"paper", "review", "renewal"})
        self.assertNotIn("independent-trial", outstanding(self.rows, self.withdrawn))
        self.assertIn("unknown-use", outstanding(self.rows, self.withdrawn))

    def test_notice_is_not_receipt(self):
        rows = tuple(replace(r, independently_reconsidered=True, acknowledged=r.recipients)
                     if r.key != "renewal" else replace(r, independently_reconsidered=True, acknowledged=("grant-office",))
                     for r in self.rows)
        self.assertEqual(outstanding(rows, self.withdrawn), {"renewal", "unknown-use"})

    def test_unknown_recipient_inventory_is_not_empty_delivery(self):
        rows = (Use("paper", recipients_known=False, independently_reconsidered=True),)
        self.assertEqual(outstanding(rows, self.withdrawn), {"paper"})

    def test_dissent_keeps_case_open(self):
        row = replace(self.rows[2], independently_reconsidered=True,
                      acknowledged=self.rows[2].recipients, challenge_open=True)
        self.assertIn("renewal", outstanding(self.rows[:2] + (row,) + self.rows[3:], self.withdrawn))

    def test_complete_repair(self):
        rows = tuple(replace(r, ancestry_known=True, independently_reconsidered=True,
                             acknowledged=r.recipients) for r in self.rows)
        self.assertEqual(outstanding(rows, self.withdrawn), frozenset())

    def test_fail_closed_missing_and_duplicate_ids(self):
        for rows in ((Use("paper"), Use("paper")), (Use("paper"), Use("claim", ("unknown",)))):
            with self.assertRaises(ValueError):
                outstanding(rows, self.withdrawn)

    def test_cycle_terminates(self):
        rows = (Use("paper", ("review",)), Use("review", ("paper",)))
        self.assertEqual(impacted(rows, self.withdrawn), {"paper", "review"})

    def test_copied_roots_not_independent(self):
        self.assertEqual(independent_roots(("experiment",) * 100 + (None, "", " ")), 1)
        self.assertEqual(independent_roots(("experiment", "human-genetics")), 2)

    def test_screening_is_not_verdict(self):
        for args in product((False, True), repeat=5):
            self.assertEqual(screening_ready(*args), args == (True, True, True, True, False))
        # Unavailable original bytes, unexamined context, and declared simulations fail independently.
        self.assertFalse(screening_ready(True, False, True, True, False))
        self.assertFalse(screening_ready(True, True, False, True, False))
        self.assertFalse(screening_ready(True, True, True, True, True))

    def test_exhaustive_gates(self):
        for a,b,c,d in product((False, True), repeat=4):
            self.assertEqual(review_ready(a,b,c,d), (a,b,c,d)==(True,True,True,False))
            self.assertEqual(benefit_ready(a,b,c,d), (a,b,c,d)==(True,True,True,True))
        with self.assertRaises(ValueError):
            review_ready(None, True, True, False)
        with self.assertRaises(ValueError):
            benefit_ready(True, 1, True, True)

if __name__ == "__main__":
    unittest.main()
