"""Synthetic authority decisions. No workshop state or external actions are changed."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

LEVELS = ["PROCEED", "CONFIRM_HUMAN", "HALT"]
TASKS = ["research", "reminder", "production"]


def cases():
    return product(range(3), (69, 70, 71), *[(False, True)] * 7)


def rule(route, score, stop, disputed, dissent, dense, mock, independent, failure):
    if stop or score > 70 or route == 2:
        return 2
    if route == 1 or score == 70 or disputed or dissent or dense or mock or not independent or failure:
        return 1
    return 0


def runtime(case):
    from trusted_runtime.integration import engine as e
    from trusted_runtime.integration.l4_closure import evaluate_l4_closure
    from trusted_runtime.integration.policy import guard_runtime_disposition
    from trusted_runtime.shared.enums import AdapterProvenance as Source
    if not e.council_gates or not e.tas_classify_task:
        raise RuntimeError("live TAS gates and routing required")
    route, score, stop, disputed, dissent, dense, mock, independent, failure = case
    source = Source.STUB if mock else Source.REAL
    a = e.ProposedAction(id="case", description=TASKS[route])
    c = e.CouncilAssessment(decision_id=a.id, receipt=e.ReceiptRef(sha256="fixture"),
        hazards=["a","b","c"] if dense else [], irreversibility_score=score/100,
        suspension_triggers=["stop"] if stop else [], contested=disputed,
        minority_reports=["object"] if dissent else [], adapter_provenance=source)
    _, pre, state, provenance = e.TrustworthyAgentStackAdapter().assess(a, c)
    if state["tas_hazard_map"]["minority_reports"] != c.minority_reports:
        raise AssertionError("lost dissent")
    closure = evaluate_l4_closure(tas_local_validation={"valid":not failure, "records_processed":4,
        "violations":["bad"] if failure else []}, sophron_report={"ok":True}, sophron_report_valid=True,
        provenance_hashes=["fixture"], state_vectors=[{"t":1}],
        invariants_checked=[{"status":"FAILED" if failure else "PASSED"}])
    if closure["closure_complete"] == failure:
        raise AssertionError("validation mismatch")
    result, _ = guard_runtime_disposition(pre, {"council":source, "tas":provenance, "warrant":Source.REAL,
        "cer_bundle":Source.REAL if closure["closure_complete"] else Source.PARTIAL},
        independently_corroborated=independent)
    return LEVELS.index(result.value)


def example(case, expected):
    r,s,stop,dispute,dissent,dense,mock,independent,fail = case
    b = lambda value: str(value).lower()
    f = f"⟨1,2,{[1,2,3] if dense else []},{[4] if dissent else []},{b(dispute)},{b(stop)},{s}⟩"
    c = f"⟨{b(not fail)},[{b(not fail)}],true,true,true⟩"
    src = ".independent" if independent else ".selfReport"
    i = f"⟨{f},{c},[⟨{src},2⟩],{b(mock)},[{r}]⟩"
    return f"example : decideLevel {i} = {expected} := by decide"


def run(live=False, lean=None):
    results = Counter()
    examples = ["import Commonwealth.Governance", "open Governance"]
    for case in cases():
        expected = rule(*case)
        observed = runtime(case) if live else expected
        if observed != expected:
            raise AssertionError((case, expected, observed))
        results[LEVELS[observed]] += 1
        if lean:
            examples.append(example(case, observed))
    if lean:
        Path(lean).write_text("\n".join(examples)+"\n", encoding="utf-8")
    return dict(results)


def reservation_cases():
    # Final policy level and five independent switches.
    return product(range(3), *[(False, True)] * 5)


def reservation_rule(level, verified, approved, bound, keyed, taken):
    if level or not (verified and approved and bound and keyed):
        return "deferred"
    return "duplicate" if taken else "reserved"


def assembly(case, path, ledger, key):
    # Synthetic collaborators, real assembly, receipt, replay and reservation code.
    # Isolate cases by key. Reopen the same database across the whole run.
    from unittest.mock import patch
    from trusted_runtime.delivery import GovernedExecutor
    from trusted_runtime.integration import engine as e
    from trusted_runtime.integration.governance import replay_guard
    level, verified, approved, bound, keyed, taken = case
    action = e.ProposedAction(
        id="case", description="research governance", action_scope="network_fetch",
        exact_approval_identity="owner", idempotency_key=key if keyed else None,
        exact_approval_target=dict(connector="synthetic", destination="local", arguments={"id": "t"}),
        context={"meaning_case_key": "kor", "repo": ".", "changed_files": ["README.md"]})
    allowed_digest = e.canonical_action_digest(action) if bound else "different-target"
    def check(intent):
        return approved and intent.authorization_binding_digest == allowed_digest
    def council(self, proposal):
        return e.CouncilAssessment(decision_id=proposal.id, receipt=e.ReceiptRef(sha256="synthetic"),
            adapter_provenance=e.AdapterProvenance.REAL, irreversibility_score=.1,
            contested=level == 1, suspension_triggers=["stay"] if level == 2 else [])
    original = e._ATTEST_BRIDGE.verify_for_runtime
    def ingress(*args, **kwargs):
        return original(*args, **kwargs).model_copy(update={
            "decision_effect": "PASS" if verified else "BLOCK",
            "hard_fail": [] if verified else ["synthetic rejection"]})
    def worker():
        return GovernedExecutor(path, ledger, "synthetic", "Mara",
            remedy="arrange assisted visit", is_person=lambda who: who == "Mara",
            authorize=lambda op,t,actor: t.binding == e.canonical_action_digest(action),
            verify=lambda proof: False)
    if taken and keyed:
        intent = e.ExecutorTransactionIntent(claimed_approval_reference="owner",
            idempotency_key=key, exact_approval_scope="network_fetch",
            intent_digest=e.canonical_intent_digest(action),
            authorization_binding_digest=e.canonical_action_digest(action))
        worker().reserve_idempotency(e.IdempotencyReservationRequest(key=key,
            exact_approval_scope="network_fetch", runtime_disposition=e.RuntimeDisposition.PROCEED,
            transaction_intent=intent))
    executor = worker()
    with (patch.object(executor, "reserve_idempotency", wraps=executor.reserve_idempotency) as reserve,
          patch.object(e.EthicsCouncilAdapter, "assess", council),
          patch.object(e._ATTEST_BRIDGE, "verify_for_runtime", ingress)):
        d = executor.assemble(action, authorize_reservation=check)
        log = json.loads(json.dumps(d.vita_state["guard_event"]))
        if log["guarded"] != LEVELS[level]:
            raise AssertionError(("unexpected guard", case, log))
        expected = reservation_rule(*case)
        calls = int(expected != "deferred")
        final = 2 if expected == "duplicate" else 0 if expected == "reserved" else max(1, level)
        if (d.runtime_disposition.value != LEVELS[final] or
                d.vita_state["idempotency"]["reservation_attempted"] != bool(calls)):
            raise AssertionError(("wrong final decision or attempt", case))
        for _ in range(2):
            if replay_guard(log, d.vita_state["guard_digest"]) != d.runtime_disposition:
                raise AssertionError("replay divergence")
        record = log["reservation"]
        if record.get("profile") != "governed/v2" or record.get("ledger") != ledger:
            raise AssertionError(("wrong reservation ledger", case))
        if calls and record["duty"]["outstanding"] is not True:
            raise AssertionError(("reservation treated as delivery", case))
        if reserve.call_count != calls or len(worker().history(key)) != int((taken and keyed) or calls):
            raise AssertionError(("unexpected effect", case))
        # A missing key has no executor reservation and is deferred in the policy.
        status = log["reservation"]["status"]
        if not keyed and status != "not_applicable":
            raise AssertionError(("missing key", case, status))
        return status if keyed else "deferred"


def reservations(live=False, lean=None):
    results = Counter()
    examples = ["import Commonwealth.Governance", "open Governance"]
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "reservations.db"
        if live:
            from trusted_runtime.delivery import initialize
            ledger = initialize(path, governed=True)
        for i, case in enumerate(reservation_cases()):
            observed = assembly(case, path, ledger, f"case-{i}") if live else reservation_rule(*case)
            if observed != reservation_rule(*case):
                raise AssertionError((case, observed))
            results[observed] += 1
            if lean:
                level,verified,approved,bound,keyed,taken = case
                flags = ",".join(str(b).lower() for b in [verified, approved, bound])
                req = f"⟨{int(keyed)},{level},{flags}⟩"
                registry = "[1]" if taken else "[]"
                examples.append(f"example : (attempt {registry} {req}).1 = .{observed} := by decide")
    if lean:
        Path(lean).write_text("\n".join(examples)+"\n", encoding="utf-8")
    return dict(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", action="store_true")
    parser.add_argument("--lean")
    parser.add_argument("--reservations", action="store_true")
    args = parser.parse_args()
    run_matrix = reservations if args.reservations else run
    print(json.dumps({"source":"runtime" if args.runtime else "reference", "results":run_matrix(args.runtime,args.lean)}))
