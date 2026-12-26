"""Synthetic review of one established debt, a hearing pair and optional use of time."""
from dataclasses import dataclass, fields
from .incidence import audit, Lot


@dataclass(frozen=True)
class Plan:
    claimant: str
    due: int
    lots: tuple[Lot, ...]
    reviewer: str
    interested: tuple[str, ...]
    roots: tuple[str, ...]  # verified underlying sources supporting receipt
    conflict: bool
    first: tuple[bool, bool]
    second: tuple[bool, bool]
    before: int
    after: int
    relief: int
    incumbent: bool
    accepted: bool
    ready: bool
    live: bool
    grant: str
    purpose: str
    assent: bool
    permit: bool
    stock: int
    floor: int
    loss: int


def review(p: Plan):
    for f in fields(p):
        v = getattr(p, f.name)
        if f.type in (bool, int, str) and type(v) is not f.type:
            raise ValueError(f.name)
        if f.type is int and v < 0:
            raise ValueError(f.name)
    if p.due == 0:
        raise ValueError("an established positive debt is required")
    for pair in (p.first, p.second):
        if type(pair) is not tuple or len(pair) != 2 or any(type(i) is not bool for i in pair):
            raise ValueError("two usable hours required per person")
    for seq in (p.roots, p.interested, (p.claimant, p.reviewer, p.grant, p.purpose)):
        if type(seq) is not tuple or any(type(x) is not str or not x or x.strip() != x for x in seq):
            raise ValueError("canonical IDs required")
    ledger = audit(p.due, p.claimant, p.lots, 0, 0, 0, True, p.reviewer, p.interested)
    closed = (ledger["delivered"] and ledger["independent"] and not p.conflict
              and len(set(p.roots)) >= 2)
    hours = next(((i, j) for i in range(2) for j in range(2)
                  if i != j and p.first[i] and p.second[j]), None)
    if p.after > p.before or p.after >= p.relief:
        hours = None
    owner = ("successor" if p.accepted and p.ready else
             "incumbent" if p.incumbent else "escalate")
    optional = (p.live and p.grant == p.purpose and p.assent and p.permit
                and p.stock - p.loss >= p.floor)
    return dict(closed=closed, hours=hours, owner=owner, optional=optional)
