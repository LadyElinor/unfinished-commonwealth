import unittest

from commonwealth.safeguards_experiment import report, intake
from commonwealth.independent_safeguards import Target, Observation, CostLine, digest, review


class SafeguardsTest(unittest.TestCase):
    def test_synthetic_oracle(self):
        r = report()
        self.assertEqual(r["unexpected"], [])
        self.assertEqual(r["kernel_mismatches"], 0)
        self.assertEqual(r["admission_mismatches"], 0)
        self.assertEqual(r["cost_mismatches"], 0)
        self.assertEqual(r["delivery_mismatches"], 0)
        self.assertEqual(r["known_limits"], 5)

    def test_malformed_fields(self):
        with self.assertRaises(ValueError):
            Target("coercion", (True,), digest("x"))
        with self.assertRaises(ValueError):
            CostLine((1,2,3), -1, 0, 4)
        with self.assertRaises(ValueError):
            Observation(Target("coercion", (1,), digest("x")), 0, True, digest("record"))

    def test_target_specific_pins(self):
        a = Target("coercion", (1,), digest("x"))
        b = Target("capture", (1,), digest("x"))
        p, j, pin = intake(a)
        self.assertFalse(review(a, 3, p, j, pin))
        self.assertTrue(review(b, 3, p, j, pin))
