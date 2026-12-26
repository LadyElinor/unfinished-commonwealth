from dataclasses import replace
from unittest import TestCase
from commonwealth.incidence import audit, Lot

paid = Lot("a", 48, ("town", "driver"), "receipt", "R1")
held = Lot("b", 48, ("town", "trust"), "custody", "T1")
swept = Lot("c", 48, ("town", "trust", "fund"), "other", "F1")


def run(*lots, **changes):
    data = dict(due=48, claimant="driver", lots=lots, baseline=20, actual=10,
                shifted=2, equivalent=True, reviewer="auditor", interested={"manager"})
    return audit(**(data | changes))


class IncidenceTests(TestCase):
    def test_direct(self):
        self.assertEqual(run(paid)["saving"], 8)

    def test_sweep(self):
        for x in (held, swept):
            result = run(x)
            self.assertEqual(result["destinations"], {(x.kind, x.path[-1]): 48})
            self.assertEqual(result["undelivered"], 48)
            self.assertFalse(result["delivered"])
            self.assertIsNone(result["saving"])

    def test_split(self):
        result = run(replace(paid, amount=40), replace(held, amount=3), replace(swept, amount=5))
        self.assertEqual(result["undelivered"], 8)
        self.assertEqual(result["discrepancy"], 0)
        self.assertIsNone(result["saving"])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            run(replace(paid, amount=24), replace(paid, amount=24))

    def test_missing_and_excess(self):
        for n in (47, 49):
            result = run(replace(paid, amount=n))
            self.assertEqual(result["discrepancy"], 48-n)
            self.assertFalse(result["traced"])
        self.assertIsNone(run(paid, held)["saving"])

    def test_receipt(self):
        self.assertIsNone(run(replace(paid, evidence=" "))["saving"])
        with self.assertRaises(ValueError):
            run(replace(swept, kind="receipt"))

    def test_conflicts(self):
        for judge in ("", "driver", "manager", "town"):
            self.assertIsNone(run(paid, reviewer=judge)["saving"])

    def test_equivalence(self):
        self.assertIsNone(run(paid, equivalent=False)["saving"])

    def test_shift(self):
        for shift in (10, 11):
            self.assertIsNone(run(paid, shifted=shift)["saving"])

    def test_invalid(self):
        for value in (-1, True, None, 0.5):
            with self.assertRaises(ValueError):
                run(paid, shifted=value)
