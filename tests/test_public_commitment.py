import itertools
import unittest
from dataclasses import replace

from commonwealth.public_commitment import (
    Concern, Flow, Payoff, Receipt, Resolution, Scenario, Stage,
    cash_schedule, exercise, incentive_reversal, outstanding, review, stage_findings,
)


class PublicCommitmentTests(unittest.TestCase):
    def setUp(self):
        self.stage = Stage("A", "v1", 2, ("land", "utility", "agreement"), True)
        self.receipts = tuple(Receipt("A", "v1", name, 1, 5, True, True)
                              for name in self.stage.required)
        self.scenario = Scenario("normal", (Flow(3, 8, 5, 0, 3),
                                            Flow(4, 8, 5, 0, 3)))
        self.safe = Payoff(8, 8, 0, 0, 0)
        self.risky = Payoff(20, -10, 0, 10, 0)
        self.flags = dict(scenario_roster_complete=True, concern_roster_complete=True,
                          safer=self.safe, riskier=self.risky, comparable=True,
                          independent_terms_reviewed=True)

    def screen(self, **kwargs):
        data = dict(stage=self.stage, receipts=self.receipts, opening=0,
                    scenarios=(self.scenario,), concerns=(), resolutions=(), **self.flags)
        return review(**(data | kwargs))

    def test_exercise_does_not_authorize(self):
        fixture = exercise()
        self.assertTrue(fixture["bounded_baseline"]["review_clear"])
        self.assertEqual(fixture["joint_stress"]["blockers"], ["joint-funding-shortfall"])
        self.assertEqual(fixture["replacement"]["blockers"],
                         ["stage-readiness-unestablished", "material-objection-open"])
        self.assertTrue(all(x["execution"] is False for x in fixture.values()))

    def test_matched_scope_and_other_front(self):
        for changed in (replace(self.stage, workfront="B"),
                        replace(self.stage, revision="v2")):
            self.assertIn("stage-readiness-unestablished", self.screen(stage=changed)["blockers"])
        self.assertTrue(self.screen()["review_clear"])

    def test_time_boundary_and_unverified(self):
        for changed in (replace(self.receipts[0], available_at=3),
                        replace(self.receipts[0], expires=2),
                        replace(self.receipts[0], independent_verified=False)):
            report = self.screen(receipts=(changed, *self.receipts[1:]))
            self.assertEqual(report["conditions"]["land"], "unknown")
        current = replace(self.receipts[0], available_at=2)
        self.assertEqual(stage_findings(self.stage, (current,))["land"], "ready")

    def test_conflicts_remain_visible(self):
        conflict = replace(self.receipts[0], finding=False)
        for ordering in ((conflict, *self.receipts), (*self.receipts, conflict)):
            report = self.screen(receipts=ordering)
            self.assertEqual(report["conditions"]["land"], "conflict")
            self.assertFalse(report["review_clear"])

    def test_all_conditions_and_roster(self):
        for statuses in itertools.product((True, False, None), repeat=3):
            for completeness in (True, False):
                receipts = tuple(replace(r, finding=s) for r, s in zip(self.receipts, statuses))
                result = self.screen(stage=replace(self.stage, roster_complete=completeness),
                                     receipts=receipts)
                self.assertEqual(result["review_clear"], completeness and statuses == (True,)*3)

    def test_shared_funding_and_prefix(self):
        stress = Scenario("call", (Flow(3, 8, 5, 4, 3), Flow(4, 12, 5, 0, 3)))
        funded = Scenario("call", (Flow(3, 12, 5, 4, 3), Flow(4, 8, 5, 0, 3)))
        self.assertEqual([r["balance"] for r in cash_schedule(0, stress)], [-4, 0])
        self.assertEqual([r["balance"] for r in cash_schedule(0, funded)], [0, 0])
        self.assertFalse(self.screen(scenarios=(self.scenario, stress))["review_clear"])
        self.assertTrue(self.screen(scenarios=(self.scenario, funded))["review_clear"])

    def test_missing_cash_not_zero_and_shortfall_retained(self):
        missing = Scenario("unknown", (Flow(3, 0, 5, 0, 3), Flow(4, None, 0, 0, 0)))
        result = self.screen(scenarios=(missing,))
        self.assertEqual([r["status"] for r in result["cash"]["unknown"]], ["shortfall", "unknown"])
        self.assertIn("joint-funding-shortfall", result["blockers"])
        self.assertIn("joint-funding-unresolved", result["blockers"])
        self.assertFalse(self.screen(opening=None)["review_clear"])

    def test_exhaustive_small_joint_prefix(self):
        for a, b in itertools.product(itertools.product(range(2), repeat=4), repeat=2):
            rows = cash_schedule(0, Scenario("s", (Flow(3, *a), Flow(4, *b))))
            balances = (a[0] - sum(a[1:]), a[0] + b[0] - sum(a[1:]) - sum(b[1:]))
            self.assertEqual([r["balance"] for r in rows], list(balances))
            self.assertEqual(all(r["status"] == "covered" for r in rows),
                             all(v >= 0 for v in balances))

    def test_continuity_after_new_contract_and_deadline(self):
        c = Concern("C", 2, "office", 1, 2)
        for rev in ("v1", "v2"):
            stage = replace(self.stage, revision=rev)
            receipts = tuple(replace(r, revision=rev) for r in self.receipts)
            result = self.screen(stage=stage, receipts=receipts, concerns=(c,))
            self.assertEqual(result["blockers"], ["material-objection-open"])
            self.assertTrue(result["outstanding"][0]["late"])
            self.assertEqual(result["outstanding"][0]["owner"], "office")
        for r in (Resolution("C", 1, 2, True, True),
                  Resolution("C", 2, 3, True, True),
                  Resolution("C", 2, 0, True, True),
                  Resolution("C", 2, 2, False, True),
                  Resolution("C", 2, 2, True, None)):
            self.assertTrue(outstanding((c,), (r,), 2))
        exact = Resolution("C", 2, 2, True, True)
        self.assertEqual(outstanding((c,), (exact,), 2), [])
        self.assertTrue(outstanding((replace(c, epoch=3),), (exact,), 2))
        self.assertEqual(outstanding((c,), (exact, replace(exact, disposition_verified=False)),
                                     2)[0]["status"], "conflict")

    def test_disposition_roster_conflict_is_order_and_duplicate_invariant(self):
        c = Concern("C", 2, "office", 1, 2)
        positive = Resolution("C", 2, 2, True, True)
        negative = replace(positive, disposition_verified=False)
        missing = replace(positive, disposition_verified=None)
        for order in itertools.permutations((positive, negative, missing)):
            for rows in (order, order + (positive,), order + (negative,)):
                with self.subTest(rows=rows):
                    report = self.screen(concerns=(c,), resolutions=rows)
                    self.assertEqual(report["blockers"], ["material-objection-open"])
                    self.assertEqual(report["outstanding"], [
                        {"issue": "C", "epoch": 2, "owner": "office",
                         "useful_by": 2, "late": True, "status": "conflict"}
                    ])
                    self.assertFalse(report["review_clear"])
                    self.assertFalse(report["execution"])
        for rows, expected in (((positive, positive, missing), []),
                               ((negative, negative, missing), ["unresolved"]),
                               ((missing,), ["unresolved"]), ((), ["unresolved"])):
            self.assertEqual([r["status"] for r in outstanding((c,), rows, 2)], expected)

    def test_dispositions_recheck_cutoff_and_epoch_without_rewriting_history(self):
        c = Concern("C", 2, "office", 1, 2)
        positive = Resolution("C", 2, 2, True, True)
        negative = replace(positive, disposition_verified=False, available_at=3)
        rows = (positive, negative)
        self.assertEqual(outstanding((c,), rows, 2), [])
        self.assertEqual(outstanding((c,), rows, 3)[0]["status"], "conflict")
        self.assertEqual(outstanding((c,), rows, 2), [])  # same historical cutoff
        for polarity in (True, False):
            no_effect = tuple(replace(positive, disposition_verified=polarity, **changes)
                              for changes in ({"issue": "other"}, {"epoch": 1},
                                              {"available_at": 0}, {"available_at": 4},
                                              {"independent_verified": False}))
            self.assertEqual(outstanding((c,), (positive, *no_effect), 3), [])
        fresh = replace(c, epoch=3, opened_at=3, useful_by=4)
        self.assertEqual(outstanding((fresh,), rows, 3)[0]["status"], "unresolved")
        disposition = replace(positive, epoch=3, available_at=3)
        self.assertEqual(outstanding((fresh,), (*rows, disposition), 3), [])
        self.assertEqual(outstanding((fresh,), (*rows, disposition,
                         replace(disposition, disposition_verified=False)), 3)[0]["status"], "conflict")
        # Contract replacement does not select a favorable record or erase the issue.
        for revision in ("v1", "v2"):
            report = self.screen(stage=replace(self.stage, now=3, revision=revision),
                                 receipts=tuple(replace(r, revision=revision) for r in self.receipts),
                                 concerns=(c,), resolutions=rows)
            self.assertEqual(report["outstanding"][0]["status"], "conflict")
            self.assertFalse(report["review_clear"])
            self.assertFalse(report["execution"])

    def test_incentive_change_and_terms_review(self):
        self.assertIs(incentive_reversal(self.safe, self.risky, True), True)
        self.assertIs(incentive_reversal(self.safe, replace(self.risky, bad_support=0), True), False)
        self.assertIs(incentive_reversal(self.safe, replace(self.risky, fee=2), True), False)
        self.assertIs(incentive_reversal(self.safe, replace(self.risky, fee=5), True), False)
        self.assertIsNone(incentive_reversal(self.safe, self.risky, None))
        self.assertIn("incentive-comparison-unresolved", self.screen(comparable=None)["blockers"])
        self.assertIn("independent-terms-review-unestablished",
                      self.screen(independent_terms_reviewed=False)["blockers"])
        self.assertTrue(self.screen()["strict_incentive_reversal"])

    def test_incomplete_rosters_never_clear(self):
        for opts in (dict(scenarios=()), dict(scenario_roster_complete=False),
                     dict(concern_roster_complete=False)):
            self.assertFalse(self.screen(**opts)["review_clear"])

    def test_malformed_packet(self):
        for action in (lambda: Flow(3, 1, 0, -1, 0),
                       lambda: Payoff(True, 0, 0, 0, 0),
                       lambda: replace(self.stage, required=("land", "land")),
                       lambda: replace(self.receipts[0], expires=1),
                       lambda: self.screen(scenarios=(self.scenario, self.scenario)),
                       lambda: self.screen(scenarios=(Scenario("s", (Flow(2, 0, 0, 0, 0),)),
                                                      self.scenario)),
                       lambda: self.screen(concern_roster_complete=1),
                       lambda: self.screen(concerns=(Concern("C", 1, "office", 3, 4),))):
            with self.assertRaises(ValueError):
                action()
