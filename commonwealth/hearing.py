"""Protected outside intake for a single proposed use of assent. Advisory only."""
from dataclasses import dataclass, replace
from itertools import product
import sys

from .desires import check


@dataclass(frozen=True)
class Receipt:
    ref: str
    topic: str  # pressure, control, access, other
    evidence: str  # private artifact reference
    filed: int
    challenged: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Reply:
    receipt: Receipt
    auditor: str
    result: str  # explained, pressure, control, open
    reason: str
    delivered: int  # reasons available to the filer
    event: int = 0


@dataclass(frozen=True)
class Record:
    scope: str  # grant, purpose and epoch
    affected: frozenset[str]
    usable: frozenset[str]
    open_intake: bool  # roster-free, protected, in time, with independent help
    # Each lineage includes the actor, origin and indirect control.
    holder: frozenset[str]
    reviewers: tuple[frozenset[str], ...]
    intake: frozenset[str]
    auditor: str
    audit: frozenset[str]
    appeal_officer: str
    appeal: frozenset[str]
    receipts: tuple[Receipt, ...]
    replies: tuple[Reply, ...]
    observations: tuple[int, ...]  # separately observed interventions
    now: int
    deadline: int
    wait: int
    reply_window: int

    def file(self, ticket):
        # Receipt does not require membership, agreement or a statement of desire.
        if (not isinstance(ticket, Receipt) or not ticket.ref.strip() or
                not ticket.evidence.strip() or ticket.topic not in ('control', 'pressure', 'access', 'other') or
                type(ticket.filed) is not int or not 0 < ticket.filed <= self.now or
                any(x.ref == ticket.ref for x in self.receipts)):
            raise ValueError('invalid or duplicate receipt')
        return replace(self, receipts=self.receipts + (ticket,))


@dataclass(frozen=True)
class Application:
    scope: str
    seen: tuple[Receipt, ...]
    yes: bool
    prior: bool
    disclosed: bool
    alternatives: bool
    safe_exit: bool
    reported: int
    confirmed: int


def kernel(yes, prior, routes, outside, matched, answered, timely, disclosed,
           alternatives, safe_exit, last, confirmed, wait):
    return (yes and routes and outside and matched and answered and timely and
            check('assent', prior, last > 0, disclosed, alternatives, safe_exit,
                  last, confirmed, wait))


def examine(r: Record, a: Application):
    """Trusted r is fetched afresh from outside the applicant's control.
    Zero means no reported event. Event and receipt ticks start at one."""
    if a.yes is False:
        return ('declined',)
    if any(type(v) is not bool for v in (a.yes, a.prior, a.disclosed, a.alternatives,
                                         a.safe_exit, r.open_intake)):
        return ('unknown',)
    if any(type(v) is not int or v < 0 for v in
           (a.reported, a.confirmed, r.now, r.deadline, r.wait, r.reply_window,
            *r.observations, *(x.filed for x in r.receipts),
            *(x.delivered for x in r.replies), *(x.event for x in r.replies))):
        return ('invalid_clock',)
    groups = (r.holder, *r.reviewers, r.intake, r.audit, r.appeal)
    outside = (len(r.reviewers) >= 2 and r.auditor in r.audit
               and r.appeal_officer in r.appeal and
               all(g and all(i.strip() for i in g) for g in groups)
               and sum(map(len, groups)) == len(frozenset().union(*groups)))
    routes = bool(r.affected and r.affected <= r.usable and r.open_intake)
    matched = bool(r.scope.strip() and a.scope == r.scope and a.seen == r.receipts)
    answered = (len({x.ref for x in r.receipts}) == len(r.receipts) == len(r.replies)
                and all(x.ref.strip() and x.evidence.strip() and x.topic in ('control', 'pressure', 'access', 'other')
                        for x in r.receipts))
    timely = (0 < a.confirmed <= r.now < r.deadline and
              all(0 < x <= r.now for x in r.observations) and a.reported <= r.now)
    last = max((a.reported, *r.observations))
    for ticket in r.receipts:
        responses = [x for x in r.replies if x.receipt == ticket]
        if len(responses) != 1:
            answered = False
            continue
        x = responses[0]
        reviewer = r.appeal_officer if ticket.topic == "control" or ticket.challenged else r.auditor
        if ticket.challenged & r.appeal:
            outside = False
        if (x.auditor != reviewer or not x.reason.strip() or
                x.result not in ('explained', 'pressure')):
            answered = False
        if not (0 < ticket.filed <= x.delivered <= r.now
                and x.delivered + r.reply_window < r.now):
            timely = False
        if x.result == 'pressure':
            if not 0 < x.event <= ticket.filed or x.delivered >= a.confirmed:
                timely = False
            last = max(last, x.event)
        elif x.event != 0:
            answered = False
    if kernel(a.yes, a.prior, routes, outside, matched, answered, timely,
              a.disclosed, a.alternatives, a.safe_exit, last, a.confirmed, r.wait):
        return ()
    return tuple(name for name, flag in (
        ('access', routes), ('independence', outside), ('reconcile', matched),
        ('open_evidence', answered), ('time', timely),
        ('assent', check('assent', a.prior, last > 0, a.disclosed, a.alternatives,
                         a.safe_exit, last, a.confirmed, r.wait))) if not flag)


def matrix():
    for flags in product((False, True), repeat=10):
        yield (*flags, 5, 8, 2)
    for times in product(range(1, 6), range(1, 10), range(4)):
        yield (*((True,) * 10), *times)
    yield (*((True,) * 10), 0, 1, 3)


if __name__ == '__main__':
    if '--lean' in sys.argv:
        print('import Commonwealth.Desires\nopen Desires')
        for row in matrix():
            print('example : reliance', ' '.join(str(x).lower() for x in row),
                  '=', str(kernel(*row)).lower(), ':= by decide')
    else:
        print('Rows:', sum(1 for _ in matrix()), 'passes:', sum(kernel(*r) for r in matrix()))
