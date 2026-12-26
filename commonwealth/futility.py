"""One externally scoped issue per history. Advisory, no operational commands."""
from dataclasses import dataclass, replace
from itertools import product
import sys

from .chilling import Probe


@dataclass(frozen=True)
class Case:
    scope: str
    owner: str
    filed: int
    cutoff: int
    reserve: int  # protected time for challenge and implementation
    budget: int  # cumulative minutes of requested participant effort
    documents: frozenset[str]
    owed: bool = False


@dataclass(frozen=True)
class Event:
    at: int
    kind: str
    actor: str
    ref: str = ''
    verified: bool = False
    minutes: int = 0
    reason: str = ''


@dataclass(frozen=True)
class Outcome:
    owner: str
    minutes: int
    answer_at: int | None
    useful: bool
    intervene: bool
    pending: bool
    delivery_at: int | None
    flags: tuple[str, ...]


def assess(substantive, contested, obstruction, owed, delivered,
           reply, reserve, cutoff, now, acknowledgments):
    useful = substantive and reply <= now and reply + reserve <= cutoff
    pending = owed and not delivered
    intervene = (obstruction or contested or (not useful and cutoff <= now + reserve)
                 or (pending and cutoff <= now))
    return useful, intervene, pending


def advance(old, events, new, updated):
    if old != new or updated[:len(events)] != events:
        raise ValueError('changed case or erased earlier history')
    return updated


def replay(c: Case, events: tuple[Event, ...], now: int) -> Outcome:
    if (not c.scope.strip() or not c.owner.strip() or type(c.owed) is not bool or
            any(type(x) is not int or x < 0 for x in
                (c.filed, c.cutoff, c.reserve, c.budget, now)) or
            c.filed > min(now, c.cutoff)):
        raise ValueError('invalid clock or case')
    owner, last = c.owner, c.filed
    visited, asked = {owner}, set(c.documents)
    burden = acknowledgments = 0
    flags = set()
    offer = answer = delivered = None
    owed, contested = c.owed, False
    contact_stopped = False
    for e in events:
        if (type(e.at) is not int or not last <= e.at <= now or
                type(e.minutes) is not int or e.minutes < 0 or
                type(e.verified) is not bool or not e.actor.strip()):
            raise ValueError('invalid event')
        last = e.at
        if e.kind == 'challenge':
            contested = True
            continue
        if e.kind == 'accept':
            # verified means separate confirmation of capability, acceptance
            # and complete custody including the original clock and evidence.
            if offer != e.actor or not e.verified:
                flags.add('failed_handoff')
            elif e.actor in visited:
                flags.add('cycle')
            else:
                visited.add(e.actor)
                owner = e.actor
            offer = None
            continue
        if e.kind == 'delivery':
            if owed and e.verified and e.ref == c.scope and delivered is None:
                delivered = e.at
            continue
        if e.kind == 'stop_contact':
            contact_stopped = True
            continue
        if e.kind == 'silence':
            continue
        if e.actor != owner:
            flags.add('wrong_owner')
            continue
        if e.kind == 'refer':
            if offer is not None or not e.ref.strip():
                flags.add('referral_churn')
            offer = e.ref
        elif e.kind == 'request':
            if contact_stopped:
                flags.add('unwanted_request')
            if not e.minutes:
                flags.add('unpriced_request')
            burden += e.minutes
            if not e.ref.strip() or not e.reason.strip() or not e.verified:
                flags.add('unsupported_request')
            if e.ref in asked:
                flags.add('repeat')
            asked.add(e.ref)
            if burden > c.budget:
                flags.add('burden')
        elif e.kind == 'promise':
            if e.ref == c.scope:
                owed = True
        elif e.kind == 'answer':
            # Independent evidence of authority, actual accessible delivery,
            # reasons addressing this issue and a workable challenge route.
            if e.verified and e.reason.strip() and e.ref == c.scope:
                if answer is not None:
                    contested = True
                else:
                    answer = e.at
        elif e.kind == 'ack':
            acknowledgments += 1
        else:
            raise ValueError('unknown event')
    if delivered is not None and delivered > c.cutoff:
        flags.add('late_delivery')
    useful, intervene, pending = assess(answer is not None, contested, bool(flags), owed,
        delivered is not None, (answer if answer is not None else c.filed) - c.filed,
        c.reserve, c.cutoff - c.filed, now - c.filed, acknowledgments)
    if contested:
        flags.add('contested')
    if not useful and now + c.reserve >= c.cutoff:
        flags.add('last_useful_time')
    if pending and now >= c.cutoff:
        flags.add('undelivered')
    return Outcome(owner, burden, answer, useful, intervene, pending, delivered, tuple(sorted(flags)))


def checked_probe(probe: Probe, c: Case, events: tuple[Event, ...]) -> Probe:
    out = replay(c, events, probe.tick)
    return replace(probe, answered=(probe.answered is True and c.scope == probe.scope
                   and out.useful and not out.intervene and not out.pending))


def cases():
    for flags in product((False, True), repeat=5):
        for reply, now, count in product((6, 7, 8), (6, 7, 10), (0, 100)):
            yield (*flags, reply, 3, 10, now, count)


if __name__ == '__main__':
    if '--lean' in sys.argv:
        print('import Commonwealth.Futility\nopen Futility')
        for row in cases():
            print('example : assess', ' '.join(str(x).lower() for x in row), '=',
                  str(assess(*row)).lower(), ':= by decide')
    else:
        rows = list(cases())
        print(len(rows), 'rows. Useful, intervene, pending:',
              tuple(map(sum, zip(*(assess(*row) for row in rows)))))
