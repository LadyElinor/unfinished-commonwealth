"""Advisory climate checks. No witness identities, surveys or liability scores."""
from dataclasses import dataclass
from itertools import product
import sys

from .witness import Result


@dataclass(frozen=True)
class Signal:
    ref: str  # opaque event reference, never a person
    tick: int
    kind: str  # independently logged credible threat, exposure or obstruction


@dataclass(frozen=True)
class Probe:
    scope: str
    tick: int
    origin: str
    controls: frozenset[str]
    routes: frozenset[str]  # tested routes, including one outside the office
    confidential: bool
    voluntary: bool
    answered: bool  # substantive action-capable response before test cutoff


@dataclass(frozen=True)
class Climate:
    scope: str
    office: frozenset[str]
    required: frozenset[str]
    signals: tuple[Signal, ...]
    repaired: int  # independently verified conditions change, 0 if missing
    checks: tuple[Probe, ...]
    now: int
    expires: int
    history_verified: bool  # external reconciliation, including handoffs


def advance(old: Climate, new: Climate):
    if (old.scope != new.scope or new.now < old.now or
            new.signals[:len(old.signals)] != old.signals or
            not old.required <= new.required):
        raise ValueError('lost signal, route, scope or time')
    return new


def ready(prior, independent, confidential, voluntary, reachable, answered,
          latest, repaired, first, followup, now, expires, complaints):
    # The final input is a negative control. A count cannot certify recovery.
    return (prior and independent and confidential and voluntary and reachable and
            answered and latest < repaired < first < followup <= now < expires)


def review(c: Climate, witness: Result, complaints: int) -> tuple[str, ...]:
    """Empty means only that the named routes passed the current checks."""
    ticks = (c.now, c.expires, c.repaired, *(s.tick for s in c.signals),
             *(p.tick for p in c.checks))
    if (any(type(t) is not int or t < 0 for t in ticks)
            or c.history_verified is not True or not c.scope.strip()
            or len({s.ref for s in c.signals}) != len(c.signals)
            or any(not s.ref.strip() or not s.kind.strip() or not 0 < s.tick <= c.now
                   for s in c.signals)):
        return ('reconcile_history',)
    if len(c.checks) != 2 or any(p.scope != c.scope for p in c.checks):
        return ('repeat_scoped_checks',)
    a, b = c.checks
    latest = max((s.tick for s in c.signals), default=0)
    groups = (c.office, a.controls | {a.origin}, b.controls | {b.origin})
    independent = (bool(a.controls and b.controls) and
                   all(g and all(x.strip() for x in g) for g in groups)
                   and sum(map(len, groups)) == len(frozenset().union(*groups)))
    criteria = {
        'individual_duty': witness.protect is False and witness.may_rely is True
                           and type(witness.missed) is bool,
        'independence': independent,
        'privacy': all(p.confidential is True for p in c.checks),
        'free_to_decline': all(p.voluntary is True for p in c.checks),
        'access': 'outside' in c.required and all(c.required <= p.routes for p in c.checks),
        'response': all(p.answered is True for p in c.checks),
    }
    if ready(*criteria.values(), latest, c.repaired, a.tick, b.tick, c.now, c.expires,
             complaints):
        return ()
    if latest >= c.repaired:
        criteria['new_or_unrepaired_signal'] = False
    if not c.repaired < a.tick < b.tick <= c.now < c.expires:
        criteria['timing'] = False
    return tuple(k for k, ok in criteria.items() if not ok)


def cases():
    for flags in product((False, True), repeat=6):
        for count in (0, 1, 100):
            yield (*flags, 2, 3, 4, 5, 5, 6, count)
    for dates in product((2, 3), (2, 3, 4), (3, 4), (4, 5, 6), (5, 6), (5, 6, 7)):
        yield (*((True,) * 6), *dates, 0)


def synthetic_reports(cost: int, futility: int) -> int:
    """100 invented opportunities, one each at willingness thresholds 1..100.
    Costs and expectations are scenario assumptions, not empirical estimates."""
    return sum(threshold > cost + futility for threshold in range(1, 101))


if __name__ == '__main__':
    if '--lean' in sys.argv:
        print('import Commonwealth.Chilling\nopen Chilling')
        for row in cases():
            print('example : ready', ' '.join(str(x).lower() for x in row),
                  '=', str(ready(*row)).lower(), ':= by decide')
    else:
        print('Rows', len(list(cases())), 'passing', sum(ready(*r) for r in cases()))
        for cost, futility in ((10, 10), (70, 10), (10, 70), (70, 30), (10, 10)):
            print('assumed cost', cost, 'futility', futility,
                  'reports', synthetic_reports(cost, futility))
        for events, hidden in ((2, 0), (20, 18), (100, 98), (0, 0), (100, 100)):
            print('invented events', events, 'unreported', hidden, 'reports', events-hidden)
