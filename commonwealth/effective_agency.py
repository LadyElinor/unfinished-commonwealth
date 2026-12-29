"""Advisory evidence screens; no diagnosis, transfer, benefit or execution decision."""
from itertools import product
from typing import Literal

Status = Literal["FAIL", "OPEN", "PASS"]
OPPORTUNITY = ("independent_review", "outside_correction", "reachable",
               "affordable", "safe", "timely", "effective_response",
               "continuity", "protected_refusal")
COMPARISON = ("matched_intervention", "enlarged_control",
              "material_nonworsening", "cohort_reconciled")
CHOICES = ("stay", "try_alternative", "decline", "want_unavailable", "unknown")


def gate(values) -> Status:
    values = tuple(values)
    if any(v is not None and type(v) is not bool for v in values):
        raise ValueError("evidence must be true, false or unknown")
    if any(v is False for v in values):
        return "FAIL"
    if any(v is None for v in values):
        return "OPEN"
    return "PASS"


def review(evidence, *, choice="unknown", confidence_gain=None, material_gain=None):
    if set(evidence) != set(OPPORTUNITY + COMPARISON):
        raise ValueError("missing or unexpected evidence fields")
    if choice not in CHOICES:
        raise ValueError("invalid choice")
    for value in (confidence_gain, material_gain):
        if value is not None and type(value) is not bool:
            raise ValueError("invalid separately reported outcome")
    o = tuple(evidence[k] for k in OPPORTUNITY)
    c = tuple(evidence[k] for k in COMPARISON)
    return {"opportunity": gate(o), "enlarged_agency": gate(o+c),
            "choice": choice, "confidence_gain": confidence_gain,
            "material_gain": material_gain}


def cases():
    good = dict.fromkeys(OPPORTUNITY + COMPARISON, True)
    # Stipulated results, not real or estimated program effects.
    for label, evidence, context in (
        ("ordinary support/no demonstrated enlargement", {"enlarged_control": False}, {}),
        ("coaching alone/confidence improves/task blocked", {"effective_response": False}, {"confidence_gain": True}),
        ("barrier removed/continuing help and control", {}, {"choice": "stay", "confidence_gain": False}),
        ("both/control improves but hardship increases", {"material_nonworsening": False}, {"confidence_gain": True, "material_gain": False}),
        ("outside evidence absent", {"outside_correction": None}, {}),
        ("controller examines itself", {"independent_review": False}, {}),
        ("selective disappearance", {"cohort_reconciled": None}, {}),
        ("nominal appeal after useful deadline", {"timely": False}, {}),
        ("unaffordable route", {"affordable": False}, {"choice": "want_unavailable"}),
        ("refuses trial while real option persists", {}, {"choice": "decline"}),
        ("unsafe route", {"safe": False}, {"choice": "want_unavailable"}),
        ("withdrawal of support", {"continuity": False}, {}),
        ("common scarcity/unmatched comparator", {"matched_intervention": None}, {}),
        ("retaliation", {"protected_refusal": False}, {}),
    ):
        yield label, review(good | evidence, **context)


def lean_cases():
    # Exhaust all length-four combinations plus the empty gate.
    print("import Commonwealth.EffectiveAgency\nopen EffectiveAgency")
    opts = {True: "(some true)", False: "(some false)", None: "none"}
    outcomes = {"FAIL": "failed", "OPEN": "openEvidence", "PASS": "supported"}
    for vals in [(), *product((True, False, None), repeat=4)]:
        args = ", ".join(opts[x] for x in vals)
        print(f"example : gate [{args}] = .{outcomes[gate(vals)]} := by decide")


if __name__ == "__main__":
    import sys
    if "--lean" in sys.argv:
        lean_cases()
    else:
        for label, result in cases():
            print(label, result)
