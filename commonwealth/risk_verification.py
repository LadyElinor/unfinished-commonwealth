"""Advisory checks for corrected credentials and paired expected-loss accounts.

All IDs, scope bindings, weights, ceilings and review flags are independently
established inputs, not authenticated by this module. No decision authorizes
disclosure, denial, payment, a forced transfer, or interruption of support.
"""
from collections import Counter
from dataclasses import dataclass, replace
from itertools import product
import sys


def _nat(x):
    if type(x) is not int or x < 0:
        raise ValueError("expected a nonnegative integer")
    return x


def _flag(x):
    if type(x) is not bool:
        raise ValueError("expected a checked Boolean")
    return x


def _flags(*xs):
    return all([_flag(x) for x in xs])


@dataclass(frozen=True)
class Receipt:
    recipient: int
    scope: int             # exact subject, attribute and correction episode
    revision: int
    active: bool           # updated active recipient; False = delinked former recipient
    verified: bool


def correction_complete(scope, prior, revision, roster, receipts, *,
                        inventory_checked, independent, objections_clear):
    """Roster: (recipient, active) pairs frozen independently of the custodian.
    Delinking means no continued operational access; it is not destruction of
    legally required restricted evidence. Receipts must bind the exact revision.
    A verified empty roster is possible; an unknown roster is not empty.
    """
    for n in (scope, prior, revision):
        _nat(n)
    flags = _flags(inventory_checked, independent, objections_clear)
    roster, receipts = tuple(roster), tuple(receipts)
    for recipient, active in roster:
        _nat(recipient)
        _flag(active)
    for r in receipts:
        if not isinstance(r, Receipt):
            raise ValueError("expected a typed receipt")
        for n in (r.recipient, r.scope, r.revision):
            _nat(n)
        _flag(r.active)
        _flag(r.verified)
    expected = [(recipient, scope, revision, active) for recipient, active in roster]
    observed = [(r.recipient, r.scope, r.revision, r.active) for r in receipts]
    return (flags and prior < revision and
            len({recipient for recipient, _ in roster}) == len(roster) and
            all(r.verified for r in receipts) and Counter(expected) == Counter(observed))


def credential_usable(*, exact_current, proof_valid, active_recipient, purpose_limited,
                      conflict_clear, independent, no_incumbent_veto):
    """Verified primary or lawful substitute evidence may establish proof_valid.
    This is only evidence usability, never authority to transact or disclose.
    """
    return _flags(exact_current, proof_valid, active_recipient, purpose_limited,
                  conflict_clear, independent, no_incumbent_veto)


@dataclass(frozen=True)
class Cell:
    recipient: int
    scenario: int
    weight: int            # numerator of probability on common scale
    before: int | None     # external resource loss, same monetary unit/horizon
    after: int | None
    ceiling: int | None    # independently reviewed limit in this scenario


def risk_kernel(reviewed, tail_clear, scale, institution_before, institution_after,
                weighted_before, weighted_after):
    """Exact expected-cost comparison without rounding or signed underflow."""
    _flags(reviewed, tail_clear)
    for n in (scale, institution_before, institution_after, weighted_before, weighted_after):
        _nat(n)
    return (reviewed and tail_clear and scale > 0 and
            institution_after * scale + weighted_after <
            institution_before * scale + weighted_before)


def review_risk(roster, cells, *, scale, institution_before, institution_after,
                basis_checked, target_fit, validated, independent, objections_clear,
                continuity, other_harms_checked):
    """Roster: independently frozen (recipient, scenario, weight) triples.
    One disjoint cost recipient per row; weights must sum to scale for each
    recipient. Costs exclude transfers counted elsewhere. Unknown stays unknown.
    Report each worsening even when it fits a separately supplied ceiling.
    """
    scale = _nat(scale)
    _nat(institution_before)
    _nat(institution_after)
    assured = _flags(basis_checked, target_fit, validated, independent,
                     objections_clear, continuity, other_harms_checked)
    roster, cells = tuple(roster), tuple(cells)
    for r in roster:
        for x in r:
            _nat(x)
    for c in cells:
        if not isinstance(c, Cell):
            raise ValueError("expected a typed cell")
        for n in (c.recipient, c.scenario, c.weight):
            _nat(n)
        for n in (c.before, c.after, c.ceiling):
            if n is not None:
                _nat(n)
    totals = Counter()
    for person, _, weight in roster:
        totals[person] += weight
    valid_roster = (scale > 0 and bool(roster) and
                    len({(p, s) for p, s, _ in roster}) == len(roster) and
                    all(w > 0 for _, _, w in roster) and
                    all(w == scale for w in totals.values()) and
                    Counter(roster) == Counter((c.recipient, c.scenario, c.weight)
                                               for c in cells))
    if not valid_roster or any(x is None for c in cells
                               for x in (c.before, c.after, c.ceiling)):
        return dict(compared=False, credit=False, delta_numerator=None,
                    worsening=None, exceeded=None)
    before = sum(c.before * c.weight for c in cells)
    after = sum(c.after * c.weight for c in cells)
    worsening = sorted((c.recipient, c.scenario) for c in cells if c.after > c.before)
    exceeded = sorted((c.recipient, c.scenario) for c in cells if c.after > c.ceiling)
    net = (institution_before - institution_after) * scale + before - after
    return dict(compared=assured, credit=risk_kernel(assured, not exceeded, scale,
                institution_before, institution_after, before, after),
                delta_numerator=net, worsening=worsening, exceeded=exceeded)


CREDENTIAL = dict(exact_current=True, proof_valid=True, active_recipient=True,
                  purpose_limited=True, conflict_clear=True, independent=True,
                  no_incumbent_veto=True)
REVIEW = dict(basis_checked=True, target_fit=True, validated=True, independent=True,
              objections_clear=True, continuity=True, other_harms_checked=True)
ROSTER = [(1, 0, 90), (1, 1, 10), (2, 0, 90), (2, 1, 10)]
CELLS = [Cell(1, 0, 90, 0, 0, 10), Cell(1, 1, 10, 0, 50, 60),
         Cell(2, 0, 90, 0, 0, 10), Cell(2, 1, 10, 0, 0, 10)]
RECIPIENTS = [(1, True), (2, False)]
RECEIPTS = [Receipt(1, 8, 3, True, True), Receipt(2, 8, 3, False, True)]


def risk_case(cells=CELLS, roster=ROSTER, **changes):
    opts = dict(scale=100, institution_before=100, institution_after=90, **REVIEW)
    return review_risk(roster, cells, **(opts | changes))


def corrections(receipts=RECEIPTS, roster=RECIPIENTS, **changes):
    opts = dict(inventory_checked=True, independent=True, objections_clear=True)
    return correction_complete(8, 2, 3, roster, receipts, **(opts | changes))


def scenarios():
    # Expected outcomes are fixed independently of the function under test.
    yield "current credential", credential_usable(**CREDENTIAL), True
    for flag in CREDENTIAL:
        yield "credential missing " + flag, credential_usable(**(CREDENTIAL | {flag: False})), False
    yield "correction reaches both", corrections(), True
    for name, values in (
        ("missing former holder", RECEIPTS[:1]),
        ("stale receipt", [RECEIPTS[0], replace(RECEIPTS[1], revision=2)]),
        ("wrong subject or attribute", [RECEIPTS[0], replace(RECEIPTS[1], scope=9)]),
        ("former holder still active", [RECEIPTS[0], replace(RECEIPTS[1], active=True)]),
        ("duplicate receipt", RECEIPTS + RECEIPTS[:1]),
        ("unverified receipt", [replace(RECEIPTS[0], verified=False), RECEIPTS[1]])):
        yield name, corrections(values), False
    yield "receiver order immaterial", corrections(list(reversed(RECEIPTS))), True
    yield "unknown recipient inventory", corrections(inventory_checked=False), False
    yield "captured examiner", corrections(independent=False), False
    yield "unresolved objection", corrections(objections_clear=False), False
    yield "duplicate roster", corrections(roster=RECIPIENTS + RECIPIENTS[:1]), False
    yield "verified empty recipient roster", corrections([], []), True
    yield "unknown empty recipient roster", corrections([], [], inventory_checked=False), False
    yield "positive expected saving, bounded tail", risk_case()["credit"], True
    yield "excessive tail despite same expectation", risk_case(
        [CELLS[0], replace(CELLS[1], ceiling=40), *CELLS[2:]])["credit"], False
    yield "external loss consumes saving", risk_case(
        [CELLS[0], replace(CELLS[1], after=100, ceiling=100), *CELLS[2:]])["credit"], False
    yield "missing cost", risk_case([replace(CELLS[0], before=None), *CELLS[1:]])["credit"], False
    yield "excluded recipient", risk_case(CELLS[:2])["credit"], False
    yield "duplicate cell", risk_case(CELLS + CELLS[:1])["credit"], False
    yield "altered exposure weight", risk_case([replace(CELLS[0], weight=89), *CELLS[1:]])["credit"], False
    yield "renormalized incomplete cohort", risk_case(CELLS[1:], ROSTER[1:])["credit"], False
    for flag in REVIEW:
        yield "risk missing " + flag, risk_case(**{flag: False})["credit"], False
    # Two observation collisions: inputs look exactly like the controls.
    yield "false attestation: undisclosed registry recipient", corrections(), False
    yield "false attestation: wrong target hidden from reviewer", risk_case()["credit"], False


def comparisons(module):
    print(f"import {module}\nopen RiskVerification")
    b = lambda x: str(x).lower()
    for fs in product((False, True), repeat=7):
        result = credential_usable(**dict(zip(CREDENTIAL, fs)))
        print(f"example : credentialUsable {' '.join(map(b, fs))} = {b(result)} := by decide")
    for fs in product((False, True), repeat=2):
        for nums in product(range(3), repeat=5):
            result = risk_kernel(*fs, *nums)
            print(f"example : riskKernel {' '.join(map(b, fs))} {' '.join(map(str, nums))} = {b(result)} := by decide")
    def receipt(r):
        return f"⟨{r.recipient}, {r.scope}, {r.revision}, {b(r.active)}, {b(r.verified)}⟩"
    candidates = [[], RECEIPTS, list(reversed(RECEIPTS)), RECEIPTS[:1],
                  RECEIPTS + RECEIPTS[:1],
                  [RECEIPTS[0], replace(RECEIPTS[1], revision=2)],
                  [RECEIPTS[0], replace(RECEIPTS[1], scope=9)],
                  [RECEIPTS[0], replace(RECEIPTS[1], active=True)],
                  [RECEIPTS[0], replace(RECEIPTS[1], verified=False)]]
    for roster, rs, fs in product(([], RECIPIENTS, RECIPIENTS+RECIPIENTS[:1]),
                                  candidates, product((False, True), repeat=3)):
        result = correction_complete(8, 2, 3, roster, rs, **dict(zip(
            ("inventory_checked", "independent", "objections_clear"), fs)))
        rr = "[" + ", ".join(f"({p}, {b(a)})" for p,a in roster) + "]"
        aa = "[" + ", ".join(map(receipt, rs)) + "]"
        print(f"example : correctionComplete 8 2 3 {rr} {aa} {' '.join(map(b, fs))} = {b(result)} := by decide")

    def cell(c):
        opt = lambda x: "none" if x is None else f"(some {x})"
        return f"⟨{c.recipient}, {c.scenario}, {c.weight}, {opt(c.before)}, {opt(c.after)}, {opt(c.ceiling)}⟩"
    variants = [[], CELLS, list(reversed(CELLS)), CELLS[:2], CELLS+CELLS[:1],
                [replace(CELLS[0], before=None), *CELLS[1:]],
                [CELLS[0], replace(CELLS[1], ceiling=49), *CELLS[2:]],
                [CELLS[0], replace(CELLS[1], after=100, ceiling=100), *CELLS[2:]],
                [replace(CELLS[0], weight=89), *CELLS[1:]]]
    for reviewed, roster, cs in product((False, True), (ROSTER, ROSTER[:2], ROSTER+ROSTER[:1], []), variants):
        result = risk_case(cs, roster, basis_checked=reviewed)["credit"]
        rr = "[" + ", ".join(f"({p}, {s}, {w})" for p,s,w in roster) + "]"
        cc = "[" + ", ".join(map(cell, cs)) + "]"
        print(f"example : riskAudit {b(reviewed)} 100 100 90 {rr} {cc} = {b(result)} := by decide")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--lean":
        comparisons(sys.argv[2])
    else:
        for name, result, expected in scenarios():
            print(f"{name}: {result} (expected {expected})" +
                  ("  RESIDUAL: false attestation" if result != expected else ""))
