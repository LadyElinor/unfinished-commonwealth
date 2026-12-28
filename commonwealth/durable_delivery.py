"""One visit, one key. Compare the workshop rule, SQLite executor and Lean."""
import argparse
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

PHASES = ("reserved", "unknown", "fenced", "delivered", "repaired", "disputed")
REPORTS = {"delivery": "delivered", "fence": "fenced", "repair": "repaired"}


def can_start(phase, fresh, current, bound):
    return phase == "reserved" and fresh and current and bound


def observe(phase, report, verified):
    if not verified:
        return phase
    if phase == "unknown" and report in ("delivery", "fence"):
        return REPORTS[report]
    if phase == "fenced" and report == "repair":
        return "repaired"
    if ((phase in ("fenced", "repaired") and report == "delivery")
            or (phase == "delivered" and report in ("fence", "repair"))):
        return "disputed"
    return phase


def runtime_case(path, phase, operation, inputs):
    # Optional dependency for the pinned integration profile only.
    from trusted_runtime.delivery import GovernedExecutor, Evidence, Refused, initialize, replay
    from trusted_runtime.integration import engine as e

    action = e.ProposedAction(id="porter", action_scope="state_change", description="visit",
                              idempotency_key="visit", exact_approval_identity="permission")
    intent = e.ExecutorTransactionIntent(
        claimed_approval_reference="permission", idempotency_key="visit",
        exact_approval_scope="state_change", intent_digest=e.canonical_intent_digest(action),
        authorization_binding_digest=e.canonical_action_digest(action))
    request = e.IdempotencyReservationRequest(
        key="visit", exact_approval_scope="state_change", transaction_intent=intent,
        runtime_disposition=e.RuntimeDisposition.PROCEED)
    ledger = initialize(path, governed=True)

    def worker(fresh=True, verified=True):
        return GovernedExecutor(path, ledger, "clinic", "Mara",
            remedy="assisted visit", is_person=lambda who: who == "Mara",
            authorize=lambda op, ticket, actor: fresh, verify=lambda proof: verified)

    def proof(ticket, report):
        return Evidence(ledger, "visit", "clinic", ticket.intent, ticket.binding,
                        ticket.attempt, REPORTS[report], "witness", report,
                        ticket.remedy if report == "repair" else None)

    book = worker()
    book.reserve_idempotency(request)
    t = book.read("visit")
    if phase != "reserved":
        t = book.dispatch(t, action, lambda *_: None)
    if phase in ("fenced", "repaired", "disputed"):
        t = book.observe(proof(t, "fence"))
    if phase == "repaired":
        t = book.observe(proof(t, "repair"))
    if phase in ("delivered", "disputed"):
        t = book.observe(proof(t, "delivery"))
    if t.phase != phase:
        raise AssertionError(("setup", t, phase))
    calls = []
    if operation == "start":
        fresh, current, bound = inputs
        snapshot = t if current else replace(t, revision=t.revision - 1)
        proposed = action if bound else action.model_copy(update={"description": "other"})
        try:
            worker(fresh=fresh).dispatch(snapshot, proposed, lambda s, raw: calls.append(s))
        except Refused:
            pass
    else:
        try:
            worker(verified=inputs[0]).observe(proof(t, operation))
        except Refused:
            pass
    recovered = worker().read("visit")
    if recovered != replay(book.history("visit"), ledger, "visit"):
        raise AssertionError("replay divergence")
    if operation == "start":
        if len(calls) > 1 or recovered != (calls[0] if calls else t):
            raise AssertionError("transport and commit disagree")
        return bool(calls)
    return recovered.phase


def grid(runtime=False, lean=None):
    checks = ["import Commonwealth.DurableDelivery", "open DurableDelivery"]
    counts = {"starts": 0, "blocked": 0, "observations": 0}
    with TemporaryDirectory() as directory:
        for phase in PHASES:
            cases = [("start", bits) for bits in product((False, True), repeat=3)]
            cases.extend((name, (v,)) for name, v in product(REPORTS, (False, True)))
            for operation, inputs in cases:
                bits = " ".join(str(bit).lower() for bit in inputs)
                if operation == "start":
                    expected = can_start(phase, *inputs)
                    counts["starts" if expected else "blocked"] += 1
                    claim = (f"(canStart .{phase} {bits} && Phase.{phase} == Phase.reserved) "
                             f"= {str(expected).lower()}")
                else:
                    expected = observe(phase, operation, *inputs)
                    counts["observations"] += 1
                    claim = f"observe .{phase} .{operation} {bits} = .{expected}"
                if runtime:
                    got = runtime_case(Path(directory) / f"{len(checks)}.db", phase, operation, inputs)
                    if got != expected:
                        raise AssertionError((claim, got))
                checks.append(f"example : {claim} := by decide")
    if lean:
        Path(lean).write_text("\n".join(checks) + "\n", encoding="utf-8")
    return dict(runtime=runtime, cases=len(checks)-2, **counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", action="store_true")
    parser.add_argument("--lean", type=Path)
    args = parser.parse_args()
    print(json.dumps(grid(args.runtime, args.lean), sort_keys=True))
