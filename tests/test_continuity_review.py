import unittest
from dataclasses import replace

from examples.continuity_review import Ride, review


class ContinuityTest(unittest.TestCase):
    ready = Ride(accepted=4, fresh_grant=5, staffed=5)

    def test_each_requirement(self):
        for key in ("accepted", "fresh_grant", "staffed"):
            self.assertEqual(review(replace(self.ready, **{key: None}), 6)["follow_up"], "local")
        self.assertEqual(review(self.ready, 5)["follow_up"], "regional")

    def test_no_hindsight(self):
        self.assertEqual(review(self.ready, 4), review(Ride(accepted=4), 4))

    def test_payment_is_not_a_ride(self):
        self.assertEqual(review(Ride(paid=2), 6), review(Ride(), 6))
        self.assertEqual(review(Ride(), 6)["next_review"], "review backup now")

    def test_capacity_loss(self):
        case = replace(self.ready, ready_lost=6, notice_received=7)
        self.assertEqual(review(case, 6)["follow_up"], "regional")
        self.assertTrue(review(case, 6)["correction_due"])
        self.assertFalse(review(case, 7)["correction_due"])
        self.assertEqual(review(case, 7)["next_review"], "escalate missed window")
        self.assertTrue(review(replace(case, notice_received=5), 7)["correction_due"])

    def test_window(self):
        for t, desk in [(8, "regional"), (9, "local")]:
            self.assertEqual(review(replace(self.ready, staffed=t), t)["follow_up"], desk)
        self.assertEqual(review(replace(self.ready, ready_lost=5), 6)["follow_up"], "local")

    def test_late_loss_stays_visible(self):
        case = replace(self.ready, ride_confirmed=12)
        self.assertEqual(review(case, 11)["receipt"], "unknown")
        result = review(case, 12)
        self.assertEqual(result["receipt"], "late")
        self.assertEqual(result["repair"], "review outstanding loss")
        self.assertEqual(result["authority"], "NONE")
        self.assertEqual(review(Ride(ride_confirmed=10), 11)["receipt"], "on time")

    def test_reject_invalid_times(self):
        with self.assertRaises(ValueError):
            review(Ride(staffed=-1), 6)
