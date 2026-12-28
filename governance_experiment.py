"""Synthetic authority decisions. No workshop state or external actions are changed."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", action="store_true")
    parser.add_argument("--lean")
    args = parser.parse_args()
    print(json.dumps({"source":"runtime" if args.runtime else "reference", "results":run(args.runtime,args.lean)}))
