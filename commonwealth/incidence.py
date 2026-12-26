"""Trace principal separately from operating economies. One case and cutoff per audit."""
from dataclasses import dataclass
from itertools import product
import sys


@dataclass(frozen=True)
class Lot:
    key: str                     # stable unit of principal, not a transfer ID
    amount: int
    path: tuple[str, ...]        # chronological, ending at current account
    kind: str                    # receipt, custody or other
    evidence: str                # receipt or account reconciliation reference


def assess(verified, equivalent, independent, due, paid, held, diverted, baseline, actual, shifted):
    traced = verified and paid + held + diverted == due
    delivered = traced and paid == due
    return traced, delivered, delivered and equivalent and independent and actual + shifted < baseline


def audit(due, claimant, lots, baseline, actual, shifted, equivalent, reviewer, interested):
    """Missing evidence blocks credit. Account IDs denote control groups.
    Interested includes process owners and recipients of derivative rewards."""
    lots = tuple(lots)
    numbers = (due, baseline, actual, shifted, *(x.amount for x in lots))
    if any(type(n) is not int or n < 0 for n in numbers) or type(equivalent) is not bool:
        raise ValueError("expected nonnegative integer amounts and Boolean equivalence")
    if len({x.key for x in lots}) != len(lots):
        raise ValueError("repeated principal")
    totals = dict(receipt=0, custody=0, other=0)
    accounts = {}
    blocked = set(interested) | {claimant}
    verified = bool(claimant)
    for x in lots:
        if x.kind not in totals or not x.key or not x.path or not all(x.path) or not x.amount:
            raise ValueError("invalid lot")
        end = x.path[-1]
        if (x.kind == "receipt") != (end == claimant):
            raise ValueError("destination inconsistent with claimant")
        verified = verified and bool(x.evidence.strip())
        blocked.update(x.path)
        totals[x.kind] += x.amount
        pair = (x.kind, end)
        accounts[pair] = accounts.get(pair, 0) + x.amount
    paid, held, other = totals.values()
    independent = bool(reviewer) and reviewer not in blocked
    traced, delivered, credit = assess(verified, equivalent, independent, due, paid,
                                       held, other, baseline, actual, shifted)
    return dict(destinations=accounts, discrepancy=due-paid-held-other,
                undelivered=due-paid if traced else None, traced=traced,
                delivered=delivered, independent=independent,
                saving=baseline-actual-shifted if credit else None)


def comparisons():
    print("import Commonwealth.Incidence\nopen Incidence")
    for flags in product((True, False), repeat=3):
        for p, h, r, s in product(range(3), repeat=4):
            args = (*flags, 2, p, h, r, 4, 3, s)
            inputs = " ".join(map(str, args)).lower()
            print(f"example : assess {inputs} = {str(assess(*args)).lower()} := by decide")


def experiments():
    for label, path, kind, shift, judge, ref in (
        ("custody", ("office",), "custody", 0, "audit", "deposit"),
        ("sweep", ("office", "treasury"), "other", 0, "audit", "transfer"),
        ("missing receipt", ("driver",), "receipt", 0, "audit", ""),
        ("bonus conflict", ("driver",), "receipt", 0, "manager", "receipt"),
        ("shift to household", ("driver",), "receipt", 12, "audit", "receipt"),
        ("verified economy", ("driver",), "receipt", 2, "audit", "receipt"),
    ):
        print(label, audit(48, "driver", [Lot("A", 48, path, kind, ref)],
                           20, 10, shift, True, judge, {"manager"}))


if __name__ == "__main__":
    comparisons() if "--lean" in sys.argv else experiments()
