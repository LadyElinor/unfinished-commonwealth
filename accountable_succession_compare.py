"""Finite Python/Lean comparisons plus small adverse-control experiments."""
import argparse
from dataclasses import fields, is_dataclass, replace
from enum import Enum
from itertools import product
import json

from commonwealth.accountable_succession import (
    Scope, Objection, State, Grant, Acceptance, Evidence, Phase, Report,
    Transfer, Start, Retire, Witness, AuditCommitment, audit_ok, audit_example,
    dispatch, handoff, record, revoke, overdue, replay, replay_key, obligations,
    spent,
)

BASE = State(Scope(1, 7, 1), 3, 73, 1, 0, 7, 20, 10,
             tuple(Objection(i, 10+i, 0) for i in range(41, 45)), Phase.RESERVED, 0)


def grant(s):
    return Grant(s.scope, s.intent, s.owner, s.tenure, s.generation, s.policy, 1, 10)


def acceptance(s, successor=2):
    return Acceptance(s.scope, s.owner, s.tenure, successor, s.objections,
                      s.intent, s.remedy, s.due, True)


def evidence(s, report):
    return Evidence(s.scope, s.intent, 1, report, s.remedy, True, True)


def lean(value):
    if type(value) is bool:
        return str(value).lower()
    if type(value) is int:
        return str(value)
    if isinstance(value, Enum):
        return "." + value.value
    if type(value) is tuple or type(value) is list:
        return "[" + ", ".join(lean(v) for v in value) + "]"
    names = {Transfer: "transfer", Start: "start", Retire: "retire", Witness: "witness"}
    if type(value) in names:
        return "(.%s %s)" % (names[type(value)], " ".join(lean(getattr(value, f.name)) for f in fields(value)))
    if is_dataclass(value):
        return "⟨" + ", ".join(lean(getattr(value, f.name)) for f in fields(value)) + "⟩"
    raise TypeError(value)


def cases():
    s = BASE
    for phase, fresh, current, same_policy, gate, good_scope, now in product(
            Phase, (False, True), (False, True), (False, True), (False, True),
            (False, True), (0, 2, 10)):
        phase_state = replace(s, phase=phase, tick=1)
        g = replace(grant(s), tenure=s.tenure if current else 99,
                    policy=s.policy if same_policy else 21,
                    scope=s.scope if good_scope else Scope(1, 8, 1))
        yield "dispatch", (phase_state, g, s.generation if fresh else 6, now, gate), dispatch
    for phase, complete, same_sender, current, qualified, binding, now in product(
            Phase, (False, True), (False, True), (False, True), (False, True),
            (False, True), (0, 2)):
        st = replace(s, phase=phase, tick=1)
        a = replace(acceptance(st), objections=s.objections if complete else s.objections[:1],
                    sender=s.owner if same_sender else 3, tenure=s.tenure if current else 99,
                    qualified=qualified, intent=s.intent if binding else 4)
        yield "handoff", (st, a, now), handoff
    for phase, report, independent, verified, current, exact, right_remedy in product(
            Phase, Report, (False, True), (False, True), (False, True), (False, True), (False, True)):
        st = replace(s, phase=phase, tick=1)
        e = replace(evidence(st, report), independent=independent, verified=verified,
                    attempt=1 if current else 2, scope=s.scope if exact else Scope(2, 7, 1),
                    remedy=s.remedy if right_remedy else 999)
        yield "record", (st, e, 2), record
    for now, p in product((0, 1, 2, 10), (20, 21)):
        yield "revoke", (replace(s, tick=1), p, now), revoke
    c = AuditCommitment(s.scope, s.policy, (1, 2, 3, 4), 2)
    for scope, policy, content, tick, sampled, trusted in product(
            (s.scope, Scope(2, 7, 1)), (20, 21), (c.manifest, (2, 1, 3, 4)),
            (1, 2, 3), (2, 3), (False, True)):
        yield "auditOK", (c, AuditCommitment(scope, policy, content, tick), sampled, trusted), audit_ok
    for missing in (replace(s, owner=0), replace(s, remedy=0)):
        yield "dispatch", (missing, grant(missing), 7, 2, True), dispatch
        yield "record", (replace(missing, phase=Phase.UNKNOWN), evidence(missing, Report.DELIVERY), 3), record
    first = Transfer(acceptance(s), 2)
    b = replay(s, [first])
    back = Transfer(acceptance(b, 1), 3)
    next_s = replay(b, [back])
    for events in ([], [first], [first, back], [first, back, Start(grant(s), 7, 4, True)],
                   [first, back, Start(grant(next_s), 7, 4, True), Retire(21, 5)],
                   [Start(grant(s), 7, 2, True), first, Witness(evidence(s, Report.REPAIR), 3)],
                   [Start(grant(s), 7, 2, True), Witness(evidence(s, Report.FENCE), 3),
                    Witness(evidence(s, Report.REPAIR), 4), Witness(evidence(s, Report.DELIVERY), 5)]):
        yield "replay", (s, events), replay


def comparison(module=None):
    counts = {}
    lines = [f"import {module}", "open AccountableSuccession", "set_option maxHeartbeats 1000000"] if module else []
    for symbol, args, fn in cases():
        result = fn(*args)
        counts[symbol] = counts.get(symbol, 0) + 1
        if module:
            lines.append(f"example : {symbol} {' '.join(lean(v) for v in args)} = {lean(result)} := by decide")
    return "\n".join(lines) + "\n" if module else counts


def control_matrix():
    """Four read-only ablations. Each column measures a specific failure.
    Optimistic, process-local, or stale-state controls are deliberately unsafe;
    they are not options in the strict model.
    """
    s = BASE
    g = grant(s)
    started = dispatch(s, g, 7, 2, True)
    duplicate_if_isolated = dispatch(s, g, 7, 2, True) != s
    duplicate_if_shared = dispatch(started, g, 7, 2, True) != started
    lost_ack = record(started, replace(evidence(s, Report.DELIVERY), verified=False), 3)
    changed = revoke(s, 21, 2)
    fresh = grant(changed)
    partial = replace(acceptance(s), objections=s.objections[:1])
    # A positive control uses a real qualified handoff and current grant.
    next_s = handoff(s, acceptance(s), 2)
    full_progress = dispatch(next_s, grant(next_s), 7, 3, True).phase is Phase.UNKNOWN
    # Independent late delivery after a false fence/repair reopens a dispute.
    repaired = record(record(started, evidence(s, Report.FENCE), 3), evidence(s, Report.REPAIR), 4)
    # A compressed key omits tenure; after A-B-A it falsely merges these states.
    back = handoff(next_s, acceptance(next_s, 1), 3)
    compressed_alias = (s.owner, obligations(s)) == (back.owner, obligations(back))
    strict_distinct = replay_key(s) != replay_key(back)
    c = AuditCommitment(s.scope, s.policy, (1,2,3,4), 1)
    late = replace(c, manifest=(2,3,4,1), tick=2)
    rows = {}
    for label, shared, independent, exact in (
        ("process_local", False, False, False),
        ("shared_ledger", True, False, False),
        ("shared_and_verified", True, True, False),
        ("complete_contract", True, True, True),
    ):
        observed = lost_ack if independent else replace(started, phase=Phase.DELIVERED)
        # The weak handoff accepts an incomplete manifest after checking only
        # that the notice reports objections, plus the existing qualification.
        weak_handoff = (partial.qualified and bool(partial.objections)
                        == bool(s.objections) and partial.sender == s.owner
                        and partial.tenure == s.tenure)
        weak_audit = (late.scope, late.policy) == (c.scope, c.policy)
        resolved = (record(repaired, evidence(s, Report.DELIVERY), 5)
                    if independent else observed)
        rows[label] = dict(
            duplicate_start=duplicate_if_shared if shared else duplicate_if_isolated,
            premature_closure=observed.phase is Phase.DELIVERED,
            truncated_handoff=(handoff(s, partial, 2) != s) if exact else weak_handoff,
            stale_dispatch=(dispatch(changed, fresh, 7, 3, True) != changed) if exact else
                           (dispatch(changed, fresh, changed.generation, 3, True) != changed),
            audit_substitution=audit_ok(c, late, 2, True) if exact else weak_audit,
            replay_alias=not strict_distinct if exact else compressed_alias,
            overdue_open=overdue(observed, 10),
            late_contradiction_reopens=resolved.phase is Phase.DISPUTED,
            feasible_start=full_progress,
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", metavar="MODULE")
    args = parser.parse_args()
    if args.lean:
        print(comparison(args.lean), end="")
    else:
        print(json.dumps({"finite_comparisons": comparison(), "profiles": control_matrix(),
                          "audit_counts": audit_example()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
