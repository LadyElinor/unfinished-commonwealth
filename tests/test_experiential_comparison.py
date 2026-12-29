import unittest
from dataclasses import replace
from commonwealth.experiential_comparison import (
    ARMS, CONDITIONS, WORLDS, audit, contrast, simulate, summarize,
)


class Experiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = simulate("unfamiliar")
        cls.roster = {r.id: r.arm for r in cls.rows}
        cls.good = dict.fromkeys(CONDITIONS, True)

    def test_frozen_predictions(self):
        for world in WORLDS:
            with self.subTest(world=world):
                rows = simulate(world)
                roster = {r.id: r.arm for r in rows}
                s = summarize(roster, rows, 90)
                self.assertEqual(audit(roster, rows, self.good), "PASS")
                for arm in ARMS:
                    self.assertEqual(s[arm]["n"], 1000)
                    self.assertEqual(sum(r.arm == arm and r.original == "p" for r in rows), 500)
                lo, hi = contrast(s)
                self.assertEqual(lo, hi)
                if world in ("known", "inertia"):
                    self.assertLessEqual(abs(lo), .07)
                if world == "unfamiliar":
                    self.assertGreaterEqual(lo, .15)
                if world == "inertia":
                    self.assertGreaterEqual(s["D"]["use_bounds"][0] - s["D"]["choice_bounds"][0], .15)
                if world == "access_limited":
                    self.assertTrue(any(not r.viable for r in rows))
                    self.assertTrue(all(not (r.use30 or r.use90) for r in rows if not r.viable))

    def test_relabel_and_replay(self):
        for world in WORLDS:
            rows = simulate(world)
            self.assertEqual(rows, simulate(world))
            self.assertEqual(rows, [replace(r, original={"p":"q","q":"p"}[r.original])
                                    for r in simulate(world, swap_labels=True)])

    def test_each_attack_and_unknown(self):
        for key in CONDITIONS:
            with self.subTest(key=key):
                self.assertEqual(audit(self.roster, self.rows, self.good | {key: False}), "FAIL")
                self.assertEqual(audit(self.roster, self.rows, self.good | {key: None}), "OPEN")

    def test_missing_rows_retained_and_bounded(self):
        rows = [r for r in self.rows if not (r.arm == "C" and r.id % 3 == 0)]
        self.assertEqual(audit(self.roster, rows, self.good), "OPEN")
        s = summarize(self.roster, rows, 90)
        self.assertEqual(s["C"]["n"], 1000)
        self.assertGreater(s["C"]["missing"], 0)
        low, high = contrast(s)
        full = contrast(summarize(self.roster, self.rows, 90))[0]
        self.assertLessEqual(low, full)
        self.assertGreaterEqual(high, full)

    def test_usage_not_consent(self):
        row = next(r for r in self.rows if r.arm == "D" and r.use90)
        rows = [replace(r, choice90=None) if r.id == row.id else r for r in self.rows]
        self.assertEqual(audit(self.roster, rows, self.good), "OPEN")
        self.assertEqual(summarize(self.roster, rows, 90)["D"]["missing"], 1)

    def test_roster_fraud(self):
        self.assertEqual(audit(self.roster, self.rows + self.rows[:1], self.good), "FAIL")
        rows = [replace(self.rows[0], id=99999)] + self.rows[1:]
        self.assertEqual(audit(self.roster, rows, self.good), "FAIL")
        wrong = "B" if self.rows[0].arm == "A" else "A"
        rows = [replace(self.rows[0], arm=wrong)] + self.rows[1:]
        self.assertEqual(audit(self.roster, rows, self.good), "FAIL")

    def test_unviable_route_and_chosen_stay(self):
        r = replace(self.rows[0], viable=False, use90=True)
        self.assertEqual(audit(self.roster, [r]+self.rows[1:], self.good), "FAIL")
        stayed = next(r for r in self.rows if r.arm == "C" and r.accepted and not r.choice90)
        self.assertEqual(audit({stayed.id: "C"}, [stayed], self.good), "PASS")

    def test_unmet_preference_is_not_unsafe_use(self):
        r = replace(self.rows[0], viable=False, use30=False, use90=False,
                    accepted=False, choice30=True, choice90=True)
        self.assertEqual(audit({r.id: r.arm}, [r], self.good), "PASS")

    def test_selective_deletion_bounds(self):
        rows = [r for r in self.rows if not (r.arm == "C" and r.choice90 is False)]
        self.assertEqual(audit(self.roster, rows, self.good), "OPEN")
        low, high = contrast(summarize(self.roster, rows, 90))
        self.assertLessEqual(low, .223 + 1e-9)
        self.assertGreaterEqual(high, .223 - 1e-9)
