import unittest

from governance_experiment import cases, rule, run


class GovernanceTest(unittest.TestCase):
    def test_gate_matrix(self):
        self.assertEqual(run(), {"PROCEED": 1, "CONFIRM_HUMAN": 255, "HALT": 896})
        for case in cases():
            route, score, stop, disputed, dissent, dense, mock, independent, failed = case
            with self.subTest(row=case):
                outcome = rule(*case)
                if stop or score > 70 or route == 2:
                    self.assertEqual(outcome, 2)
                if disputed or dissent or dense or mock or failed or not independent:
                    self.assertGreaterEqual(outcome, 1)

    def test_reservation_matrix(self):
        from governance_experiment import reservations
        self.assertEqual(reservations(), {"reserved": 1, "duplicate": 1, "deferred": 94})
