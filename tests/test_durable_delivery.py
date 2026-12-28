import unittest
from commonwealth.durable_delivery import PHASES, REPORTS, can_start, grid, observe


class DurableDeliveryTests(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(grid(), dict(runtime=False, cases=84, starts=2, blocked=46, observations=36))

    def test_no_authority_from_silence(self):
        self.assertFalse(can_start("unknown", True, True, True))
        self.assertEqual(observe("unknown", "repair", True), "unknown")
        for phase in PHASES:
            for report in REPORTS:
                self.assertEqual(observe(phase, report, False), phase)

    def test_renew_permission_after_fence(self):
        phase = observe("unknown", "fence", True)
        self.assertFalse(can_start(phase, False, True, True))
        self.assertTrue(can_start(phase, True, True, True))
        closed = observe(phase, "repair", True)
        self.assertEqual(closed, "repaired")
        self.assertEqual(observe(closed, "delivery", True), "disputed")
