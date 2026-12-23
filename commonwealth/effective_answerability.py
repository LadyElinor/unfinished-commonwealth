"""Effective answerability v1: offline review planning, never authorization.

Inputs are a trusted snapshot of independently established receipts, triage,
provenance and mandates. No self-reported field authenticates itself.
Work units are commensurable, indivisible per report within this window.
"""
from dataclasses import dataclass

# Lower priority number means earlier review; unverified routine is unknown.
CRITICAL, UNKNOWN, ROUTINE = 0, 1, 2


def _nat(value):
    return type(value) is int and value >= 0


def _bool(value):
    return type(value) is bool


def _require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Report:
    id: int
    epoch: int
    payload: int  # opaque immutable content identity from the intake
    claim: int
    sender: int
    received: int
    work: int
    priority: int
    triage_verified: bool
    root: int | None
    domain: int | None
    ancestry_verified: bool


@dataclass(frozen=True)
class Disposition:
    report: int
    epoch: int
    payload: int
    reviewer: int
    at: int
    independent: bool
    reviewed: bool
    verified: bool
    addressed: bool
    adverse: bool


@dataclass(frozen=True)
class Request:
    holder: int
    action: int
    target: int
    epoch: int


@dataclass(frozen=True)
class Mandate:
    request: Request
    begins: int
    expires: int
    verified_office_grant: bool


def _request_valid(r):
    return type(r) is Request and all(_nat(x) for x in
                                     (r.holder, r.action, r.target, r.epoch))


def mandate_matches(request, mandate, now, epoch):
    """Check an exact externally verified office grant, not a peer endorsement."""
    _require(_request_valid(request) and _nat(now) and _nat(epoch), "invalid request/time")
    _require(type(mandate) is Mandate and _request_valid(mandate.request)
             and _nat(mandate.begins) and _nat(mandate.expires)
             and mandate.begins < mandate.expires
             and _bool(mandate.verified_office_grant), "invalid mandate")
    return (mandate.verified_office_grant and mandate.request == request
            and request.epoch == epoch and mandate.begins <= now < mandate.expires)


def priority(r):
    return min(r.priority, UNKNOWN) if not r.triage_verified else r.priority


def qualified(r, d, now):
    return (d.report == r.id and d.epoch == r.epoch and d.payload == r.payload
            and d.reviewer != r.sender and r.received <= d.at <= now
            and d.independent and d.reviewed and d.verified)


def settled(r, dispositions, now):
    """Contradictory verified adverse findings cannot be erased by a positive."""
    valid = [d for d in dispositions if qualified(r, d, now)]
    return any(d.addressed and not d.adverse for d in valid) and not any(d.adverse for d in valid)


def backlog(previous, generated, capacity):
    """Conservation bound for divisible work; not evidence that work was done."""
    _require(all(_nat(x) for x in (previous, generated, capacity)), "invalid work units")
    return max(0, previous + generated - capacity)


def coverage(reports):
    """Per-claim verified root/domain counts, NOT independent witness counts."""
    by_claim = {}
    for r in reports:
        c = by_claim.setdefault(r.claim, (set(), set(), []))
        if r.ancestry_verified and r.root is not None and r.domain is not None:
            c[0].add(r.root)
            c[1].add(r.domain)
        else:
            c[2].append(r.id)
    return {k: {"roots": sorted(v[0]), "domains": sorted(v[1]),
                "unresolved": sorted(v[2])} for k, v in sorted(by_claim.items())}


def assess(reports, dispositions, *, now, capacity, reserved, proposed, intake_verified):
    """Keep all receipts; issue a prioritized plan, not a finding of completion.

    A trusted capacity estimate for the *next* window must include existing
    non-queue obligations. An unknown or saturated window blocks discretionary
    expansion; protected intake and essential service must continue.
    """
    _require(_nat(now) and _nat(reserved) and (capacity is None or _nat(capacity))
             and (proposed is None or _nat(proposed))
             and _bool(intake_verified), "invalid capacity/time/intake")
    reports, dispositions = tuple(reports), tuple(dispositions)
    for r in reports:
        _require(type(r) is Report and all(_nat(x) for x in
                 (r.id, r.epoch, r.payload, r.claim, r.sender, r.received, r.work, r.priority))
                 and r.received <= now and r.work > 0 and r.priority in (0, 1, 2)
                 and _bool(r.triage_verified) and _bool(r.ancestry_verified)
                 and all(x is None or _nat(x) for x in (r.root, r.domain)), "invalid report")
    ids = {r.id for r in reports}
    _require(len(ids) == len(reports), "duplicate report identity")
    for d in dispositions:
        _require(type(d) is Disposition and all(_nat(x) for x in
                 (d.report, d.epoch, d.payload, d.reviewer, d.at))
                 and d.report in ids and all(_bool(x) for x in
                 (d.independent, d.reviewed, d.verified, d.addressed, d.adverse)), "invalid disposition")
    indexed = {}
    for d in dispositions:
        indexed.setdefault(d.report, []).append(d)
    pending = [r for r in reports if not settled(r, indexed.get(r.id, ()), now)]
    pending.sort(key=lambda r: (priority(r), r.received, r.id))
    demand = sum(r.work for r in pending)
    free = None if capacity is None else max(0, capacity - reserved)
    planned, used = [], 0
    if free is not None:
        for r in pending:
            # Stop at the first job that does not fit; never schedule cheap
            # routine work ahead of an unfunded material report.
            if used + r.work > free:
                break
            planned.append(r.id)
            used += r.work
    material = [r.id for r in pending if priority(r) != ROUTINE]
    blockers = []
    if not intake_verified:
        blockers.append("intake-unverified")
    if capacity is None:
        blockers.append("capacity-unknown")
    elif reserved + demand > capacity:
        blockers.append("oversight-saturated")
    if proposed is None:
        blockers.append("expansion-demand-unknown")
    elif capacity is not None and reserved + demand + proposed > capacity:
        blockers.append("expansion-demand-unfunded")
    if material:
        blockers.append("material-review-open")
    return {"retained": sorted(ids), "pending": [r.id for r in pending],
            "material_pending": material, "planned": planned,
            "deferred": [r.id for r in pending[len(planned):]],
            "demand": demand, "proposed": proposed, "free": free, "planned_work": used,
            "unfunded_work_lower_bound": None if free is None else backlog(0, demand, free),
            "coverage": coverage(reports), "blockers": blockers,
            "external_authority": "NONE"}


def expansion_blockers(existing, report):
    """Compose with existing warrant/mediator screens; never remove blockers."""
    return tuple(dict.fromkeys((*existing, *report["blockers"])))

def assess_frontier_expansion(review, live, reports, dispositions, *, capacity,
                              reserved, proposed, intake_verified):
    """Supplement the live frontier warrant, without authorizing execution."""
    from commonwealth.frontier_warrant import assess as warrant_assess
    screen = assess(reports, dispositions, now=live.now, capacity=capacity,
                    reserved=reserved, proposed=proposed, intake_verified=intake_verified)
    return expansion_blockers(warrant_assess(review, live), screen)
