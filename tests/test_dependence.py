from unittest import TestCase
from commonwealth.dependence import Scenario, experiment, assess


class DependenceTests(TestCase):
    def test_cliff(self):
        self.assertEqual(experiment(), dict(margins=(10, -10), pressure=True,
                         cliff=True, gap=20, passed=False))

    def test_boundary(self):
        for x in range(32):
            result = experiment(after=Scenario(70, 80, x))
            self.assertEqual(result["passed"], x >= 20)
            self.assertEqual(result["cliff"], x < 10)
            self.assertEqual(result["gap"], max(20-x, 0))

    def test_cost_relief(self):
        self.assertTrue(experiment(after=Scenario(70, 60))["passed"])

    def test_floor(self):
        self.assertEqual(experiment(floor=100)["margins"], (10, 20))
        self.assertTrue(experiment(floor=90)["passed"])
        self.assertFalse(experiment(floor=89)["passed"])

    def test_baseline_loss(self):
        result = experiment(before=Scenario(100, 120))
        self.assertFalse(result["pressure"])
        self.assertFalse(result["cliff"])
        self.assertFalse(result["passed"])
        self.assertEqual(result["gap"], 10)

    def test_missing_or_no_improvement(self):
        for args in (dict(comparable=False), dict(followed=9), dict(stable_after=2),
                     dict(stable_after=1)):
            result = experiment(floor=100, **args)
            self.assertIsNone(result["pressure"])
            self.assertIsNone(result["cliff"])
            self.assertIsNone(result["gap"])
            self.assertFalse(result["passed"])

    def test_safety(self):
        for key in ("voluntary", "continuity", "reconciled"):
            self.assertFalse(experiment(floor=100, **{key: False})["passed"])

    def test_interests(self):
        for actor in ("provider", "payer", "referrer", ""):
            self.assertFalse(experiment(floor=100, examiner=actor)["passed"])
        self.assertFalse(experiment(floor=100, interests=set())["passed"])

    def test_contract(self):
        self.assertEqual(experiment(rate=2, before=Scenario(100, 90, 8),
                         floor=75)["margins"], (118, 70))

    def test_bad_data(self):
        for args in (dict(rate=-1), dict(cohort=True), dict(stable_after=11),
                     dict(followed=11), dict(continuity=None)):
            with self.assertRaises(ValueError):
                experiment(**args)

    def test_zero_margin(self):
        self.assertEqual(assess(True, True, True, True, 2, 2, 1, 1), (False, False, True))
        self.assertEqual(assess(True, True, True, True, 2, 2, 1, 2), (True, True, False))
