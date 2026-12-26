"""Two feasible policy choices, followed by a constrained challenge decision.
All probabilities are per thousand. No finding of capture, intent or entitlement."""
from dataclasses import dataclass, replace
from itertools import product
import sys

from .futility import Case, Event, replay

SCALE = 1000


@dataclass(frozen=True)
class Route:
    value: int               # present value, conditional on timely success
    success: int             # probability conditional on pursuing
    fee: int                 # cash due now
    other: int               # additional burdens valued in the same units
    minutes: int
    credit: int = 0          # certain later credit in present value
    automatic: int = 0       # probability of correction without a challenge

    def terms(self, hourly):
        # Expected incremental value relative to not filing. Cross-multiply
        # to retain fractional minutes and per-thousand probabilities.
        return (60 * self.value * (self.success - self.automatic) + 60000 * self.credit,
                1000 * (60 * (self.fee + self.other) + self.minutes * hourly))


@dataclass(frozen=True)
class Comparison:
    margin_before: int       # divide by 60,000 for ordinary units
    margin_after: int
    actor_delta: int | None  # divide by 1,000. Unknown at an affordable tie.
    cash_blocked: bool
    reversed: bool
    incentive: bool | None   # None means indeterminate, never exoneration
    process_flags: tuple[str, ...] = ()


def screen(controls, equivalent, worse, x, y, v, w, cash, liquid, gain, loss):
    burden = v < w or liquid < cash
    reversal = y < x and burden
    return burden, reversal, reversal and controls and equivalent and worse and loss < gain


def compare(base: Route, proposal: Route, *, hourly: int, liquid: int,
            exposure: int, rent: int, admin: int, penalty: int,
            controls: bool, equivalent: bool) -> Comparison:
    for r in (base, proposal):
        if (any(type(x) is not int or x < 0 for x in
                (r.value, r.success, r.fee, r.other, r.minutes, r.credit, r.automatic,
                 hourly, liquid, exposure, rent, admin, penalty))
                or not r.automatic <= r.success <= SCALE or r.credit > r.fee
                or type(controls) is not bool or type(equivalent) is not bool):
            raise ValueError('invalid scale, probabilities, costs or evidence flags')
    x, y = base.terms(hourly)
    v, w = proposal.terms(hourly)
    blocked = proposal.fee > liquid
    feasible = base.fee <= liquid
    flip = feasible and x > y and (v < w or blocked)
    if (feasible and x == y) or (not blocked and v == w):
        return Comparison(x-y, v-w, None, blocked, flip, None)
    p0 = base.success if feasible and x > y else base.automatic
    p1 = proposal.success if not blocked and v > w else proposal.automatic
    # Compare the actor's expected losses under the two paths without
    # truncating a negative change in exposure.
    gain = SCALE * rent + exposure * p0
    loss = SCALE * (admin + penalty) + exposure * p1
    _, _, incentive = screen(controls, equivalent, base.value*p0 > proposal.value*p1,
                             x if feasible else 0, y, v, w,
                             proposal.fee, liquid, gain, loss)
    return Comparison(x-y, v-w, gain-loss, blocked, flip,
                      incentive if equivalent else None)


def replay_comparison(case: Case, events: tuple[Event, ...], now: int,
                      base: Route, proposal: Route, **params):
    """Total requested time comes from the original case across all offices.
    A missed opportunity need not destroy all value. Supply the residual
    conditional value explicitly. Existing duties are never changed."""
    out = replay(case, events, now)
    result = compare(base, replace(proposal, minutes=out.minutes), **params)
    return out, replace(result, process_flags=out.flags)


def cases():
    for flags in product((False, True), repeat=3):
        for y, w, cash, loss in product((9, 10, 11), repeat=4):
            yield (*flags, 10, y, 10, w, cash, 10, 10, loss)


def scenarios():
    base = Route(100, 800, 10, 5, 30)
    hard = replace(base, minutes=240)
    params = dict(hourly=20, liquid=50, exposure=100, rent=0, admin=10,
                  penalty=0, controls=True, equivalent=True)
    for label, path, change in (
        ('ordinary', base, dict(admin=0)), ('repeat visits', hard, {}),
        ('expired window', replace(base, value=20), {}),
        ('staff shortage', hard, dict(controls=False, exposure=0)),
        ('unmatched safety', hard, dict(equivalent=False)),
        ('penalty at parity', hard, dict(penalty=70)),
        ('deferred reimbursement', replace(base, fee=60, credit=60), {}),
        ('cash-rich entrant', replace(base, fee=60, credit=60), dict(liquid=60)),
        ('independent recovery', replace(hard, automatic=800), {}),
        ('partial reform rent', hard, dict(exposure=0, rent=25)),
        ('broker paid for automation', replace(hard, automatic=800), dict(rent=25)),
        ('same merit with help', replace(hard, minutes=60), {}),
    ):
        yield label, compare(base, path, **{**params, **change})


if __name__ == '__main__':
    if '--lean' in sys.argv:
        print('import Commonwealth.Obstruction\nopen Obstruction')
        for row in cases():
            print('example : screen', ' '.join(str(x).lower() for x in row),
                  '=', str(screen(*row)).lower(), ':= by decide')
    else:
        for label, r in scenarios():
            print(label, r.margin_before/60000, r.margin_after/60000,
                  None if r.actor_delta is None else r.actor_delta/1000,
                  r.cash_blocked, r.reversed, r.incentive)
