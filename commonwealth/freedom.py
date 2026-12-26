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


def comparisons():
    """Emit Lean reductions with expected outputs computed by the Python review."""
    from dataclasses import replace
    from itertools import product

    plan = Plan("worker", 42, (Lot("w", 42, ("desk", "worker"), "receipt", "ack"),),
                "examiner", ("manager",), ("bank", "worker"), False,
                (True, False), (False, True), 3, 2, 3, True, True, True,
                True, "tea", "tea", True, True, 5, 4, 1)
    bits = (False, True)
    print("import Commonwealth.Freedom\nopen Freedom")

    def emit(name, inputs, expected):
        args = " ".join(str(i).lower() for i in inputs)
        print(f"example : {name} {args} = {str(expected).lower()} := by decide")

    for a,b,c in product(bits,repeat=3):
        out = review(replace(plan, accepted=a,ready=b,incumbent=c))
        emit("transfer", (a,b,c), ("incumbent","successor","escalate").index(out["owner"]))
    for a,b,c,d in product(bits,repeat=4):
        for x,y,r in ((2,2,3),(1,2,3),(3,2,2),(0,0,1),(2,1,3)):
            out = review(replace(plan,first=(a,b),second=(c,d),before=x,after=y,relief=r))
            emit("schedule",(a,b,c,d,x,y,r),out["hours"] is not None)
        for s,f,l in ((5,4,1),(5,4,2),(0,0,0),(1,2,0),(1,0,3)):
            out = review(replace(plan,live=a,purpose="tea" if b else "list",
                                 assent=c,permit=d,stock=s,floor=f,loss=l))
            emit("invite",(a,b,c,d,s,f,l),out["optional"])
    for paid,ind,conflict in product(bits,repeat=3):
        for roots in ((),("a",),("a","a"),("a","b")):
            out = review(replace(plan,lots=plan.lots if paid else (),
                                 reviewer="examiner" if ind else "manager",
                                 conflict=conflict,roots=roots))
            emit("close",(paid,ind,conflict,len(set(roots))),out["closed"])


if __name__ == "__main__":
    comparisons()
