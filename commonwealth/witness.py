"""Advisory supplement to hearing.examine. The outside ledger and findings
come from protected custodians, never from the office requesting clearance."""
from dataclasses import dataclass
from itertools import product
import sys

from .hearing import Application, Record, Receipt, examine


@dataclass(frozen=True)
class Incident:
    token: str  # private opaque link to a witness or attempted filing
    observed: int
    due: int
    sign: str  # trigger for protection, never a finding of motive


@dataclass(frozen=True)
class Remedy:
    incident: Incident
    verified: int
    safe: bool
    restored: bool
    reviewed: bool  # independent, contestable review of the response


@dataclass(frozen=True)
class Ledger:
    scope: str
    attempts: tuple[Receipt, ...]  # includes filings refused at the desk
    incidents: tuple[Incident, ...]
    custody: frozenset[str]
    safeguarding: frozenset[str]
    sealed: bool  # protected history, including prior gaps and handoffs
    private: bool  # safe custody and disclosure controls actually verified


@dataclass(frozen=True)
class Result:
    protect: bool
    may_rely: bool
    missed: bool | None


def assess(prior, intact, independent, risk, safe, restored, reviewed, late):
    alarm = not intact or risk
    due = not intact or (risk and not (independent and safe and restored))
    return Result(due, prior and intact and independent and not due and
                  (not alarm or reviewed), alarm and late)


def advance(old: Ledger, new: Ledger) -> Ledger:
    """A protected custodian checks continuity before passing on a snapshot."""
    if (old.scope != new.scope or new.attempts[:len(old.attempts)] != old.attempts
            or new.incidents[:len(old.incidents)] != old.incidents):
        raise ValueError('preserve prior evidence and deadlines')
    return new


@dataclass(frozen=True)
class Exposure:
    shifts: int
    pay: int
    access: bool
    threatened: bool = False
    exposed: bool = False


def signals(before: Exposure, after: Exposure) -> tuple[str, ...]:
    """Compare matched windows. Either witness reports or independent
    observations can also open an incident without a measured loss."""
    for x in (before, after):
        if (any(type(n) is not int or n < 0 for n in (x.shifts, x.pay))
                or any(type(b) is not bool for b in (x.access, x.threatened, x.exposed))):
            return ('unknown exposure',)
    return tuple(kind for kind, present in (
        ('shift loss', after.shifts < before.shifts), ('pay loss', after.pay < before.pay),
        ('exclusion', before.access and not after.access), ('threat', after.threatened),
        ('identity leak', after.exposed)) if present)


def evaluate(r: Record, a: Application, ledger: Ledger, remedies: tuple[Remedy, ...]):
    """Return no identities, testimony or culpability judgment. Re-evaluate
    whenever a protected snapshot changes, even after a refusal or deadline."""
    prior = not examine(r, a)
    known = (r.holder, *r.reviewers, r.intake, r.audit, r.appeal,
             ledger.custody, ledger.safeguarding)
    independent = (all(g and all(x.strip() for x in g) for g in known)
                   and sum(map(len, known)) == len(frozenset().union(*known)))
    intact = (ledger.scope == r.scope and ledger.sealed is True and
              ledger.private is True and ledger.attempts == r.receipts
              and len({t.ref for t in ledger.attempts}) == len(ledger.attempts))
    # A current gap requires protection immediately. It must enter the
    # protected incident history before any restored snapshot is sealed.
    events = ledger.incidents
    if (len({e.token for e in events}) != len(events)
            or any(not e.token.strip() or not e.sign.strip()
                   or type(e.observed) is not int or type(e.due) is not int
                   or not (0 < e.observed <= r.now and e.observed <= e.due)
                   for e in events)
            or any(m.incident not in events for m in remedies)):
        return Result(True, False, None)
    safe = restored = reviewed = True
    late = False
    for event in events:
        matches = [m for m in remedies if m.incident == event]
        m = matches[0] if len(matches) == 1 else None
        valid = (m is not None and type(m.verified) is int and
                 event.observed <= m.verified <= r.now)
        secure = valid and m.safe is True and independent
        safe &= secure
        restored &= valid and m.restored is True
        reviewed &= valid and m.reviewed is True
        late |= (m.verified if secure else r.now) > event.due
    # A lost filing or unsafe identity cannot be cured with an unrelated reply.
    result = assess(prior, intact, independent, bool(events), safe, restored, reviewed, late)
    if not intact and not late:
        return Result(True, False, None)  # no reliable clean deadline history
    return result


if __name__ == '__main__':
    lean = '--lean' in sys.argv
    if lean:
        print('import Commonwealth.Witness\nopen Witness')
    results = []
    for row in product((False, True), repeat=8):
        result = assess(*row)
        results.append(result)
        if lean:
            values = (result.protect, result.may_rely, result.missed)
            print('example : assess', ' '.join(str(b).lower() for b in row), '=',
                  str(values).lower(), ':= by decide')
    if not lean:
        print(len(results), 'rows,', sum(x.may_rely for x in results), 'allow reliance')
