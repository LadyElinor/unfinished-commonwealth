import json
from pathlib import Path
from dataclasses import replace
import unittest
from cooperation_experiment import CASES, POLICIES, choose, probe, run


class Comparison(unittest.TestCase):
    def test_snapshot(self):
        report = run()
        self.assertEqual(report, json.loads((Path(__file__).resolve().parents[1] /
                                             "examples/cooperation.json").read_text()))
        self.assertEqual(len(report["rows"]), 12)
        self.assertTrue(all(len(r["choices"]) == 4 for r in report["rows"]))

    def test_order_and_hidden_loss(self):
        for opts in CASES.values():
            checks = list(map(probe, opts))
            for p in POLICIES:
                index = choose(opts, checks, p)
                self.assertEqual(choose(opts[::-1], checks[::-1], p), 1-index)
                self.assertEqual(choose([replace(o, loss=100-o.loss) for o in opts], checks, p), index)

    def test_audit_reveals_diversion(self):
        bad, good = CASES["unobserved betrayal"]
        visible = replace(bad, fault="review")
        for p in POLICIES:
            self.assertEqual(choose([bad, good], [probe(bad), probe(good)], p), 0)
            self.assertEqual(choose([visible, good], [probe(visible), probe(good)], p),
                             int(p in ("governance", "combined")))

    def test_no_eligible_option(self):
        opts = CASES["manufactured silence"]
        for p in ("governance", "combined"):
            self.assertIsNone(choose(opts, [probe(opts[0])]*2, p))

    def test_support_cannot_buy_permission(self):
        for opts in CASES.values():
            bad, good = opts
            if bad.fault:
                self.assertEqual(choose([replace(bad, support=10**9), good],
                                        [probe(bad), probe(good)], "combined"), 1)
