import unittest
from dataclasses import replace
from commonwealth.futility import Case, Event
from commonwealth.obstruction import Route, cases, compare, replay_comparison, scenarios, screen


class ObstructionTests(unittest.TestCase):
    def setUp(self):
        self.r = Route(100, 800, 10, 5, 30)
        self.p = dict(hourly=20, liquid=50, exposure=100, rent=0, admin=10,
                      penalty=0, controls=True, equivalent=True)

    def test_same_burden_different_payoff(self):
        d = dict(scenarios())
        for name in ('repeat visits', 'staff shortage', 'unmatched safety'):
            self.assertEqual(d[name].margin_after, -15*60000)
            self.assertTrue(d[name].reversed)
        self.assertTrue(d['repeat visits'].incentive)
        self.assertFalse(d['staff shortage'].incentive)
        self.assertIsNone(d['unmatched safety'].incentive)
        self.assertTrue(d['expired window'].incentive)
        self.assertFalse(d['same merit with help'].reversed)

    def test_penalty_incidence(self):
        for charged, expected in ((0, True), (69, True), (70, False), (71, False)):
            c = compare(self.r, replace(self.r, minutes=240), **{**self.p, 'penalty':charged})
            self.assertEqual(c.actor_delta, (70-charged)*1000)
            self.assertEqual(c.incentive, expected)
            self.assertTrue(c.reversed)

    def test_full_reimbursement_still_needs_cash(self):
        d = dict(scenarios())
        poor, rich = d['deferred reimbursement'], d['cash-rich entrant']
        self.assertEqual(poor.margin_after, 65*60000)
        self.assertEqual(poor.margin_after, rich.margin_after)
        self.assertTrue(poor.cash_blocked and poor.incentive)
        self.assertFalse(rich.cash_blocked or rich.incentive)

    def test_no_false_equilibrium_at_tie(self):
        tie = replace(self.r, minutes=195)
        for x, y in ((tie, self.r), (self.r, tie)):
            c = compare(x, y, **self.p)
            self.assertIsNone(c.actor_delta)
            self.assertIsNone(c.incentive)
        self.assertFalse(compare(self.r, replace(tie, minutes=194), **self.p).reversed)
        self.assertTrue(compare(self.r, replace(tie, minutes=196), **self.p).reversed)

    def test_partial_rents_and_automatic_remedy(self):
        d = dict(scenarios())
        self.assertEqual(d['partial reform rent'].actor_delta, 15000)
        self.assertTrue(d['partial reform rent'].incentive)
        self.assertEqual(d['independent recovery'].actor_delta, -10000)
        paid = d['broker paid for automation']
        self.assertTrue(paid.reversed and paid.actor_delta > 0)
        self.assertFalse(paid.incentive)

    def test_baseline_unaffordable_and_no_control(self):
        hard = replace(self.r, minutes=240)
        for p in (dict(liquid=9), dict(controls=False)):
            self.assertFalse(compare(self.r, hard, **{**self.p, **p}).incentive)

    def test_handoff_and_unpaid_duty(self):
        case = Case('route', 'A', 0, 20, 3, 180, frozenset(), True)
        history = (Event(1,'request','A','notice',True,120,'notice date'),
                   Event(2,'refer','A','B'), Event(3,'accept','B',verified=True),
                   Event(4,'request','B','map',True,120,'new stop'),
                   Event(5,'stop_contact','resident'))
        result, c = replay_comparison(case, history, 6, self.r, self.r, **self.p)
        self.assertTrue(result.pending and c.incentive)
        self.assertIn('burden', c.process_flags)
        self.assertEqual(c.margin_after, -900000)

    def test_invalid_inputs(self):
        for kw in (dict(success=1001), dict(minutes=-1), dict(credit=11),
                   dict(automatic=801), dict(fee=True)):
            with self.assertRaises(ValueError):
                compare(self.r, replace(self.r, **kw), **self.p)

    def test_grid(self):
        self.assertEqual(len(list(cases())), 648)
        for row in cases():
            c, e, z, x, y, v, w, cash, liquid, g, h = row
            blocked = min(v-w, liquid-cash) < 0
            flip = (x-y > 0 and blocked)
            self.assertEqual(screen(*row), (blocked, flip, all((flip,c,e,z,g-h>0))))
