"""Emit Lean propositions for deterministic Python predictions; check with Lean."""
from dataclasses import fields, is_dataclass, replace
from itertools import product
from commonwealth.agency_ethics import (
    EXPLORE, CARE, INTERRUPT, DISPOSE, Scope, Grant, Signals, Exploration,
    Continuity, Care, Relation, Disposition, live, exploration_eligible,
    outstanding, retain_record, handoff_ready, care_eligible, voluntary,
    interrupt_eligible, disposition_eligible, followup_due, consciousness_determined,
    ReviewCompletion, ReviewReceipt, issue_review_receipt, review_open,
)


def term(x):
    if type(x) is bool:
        return "true" if x else "false"
    if type(x) is int:
        return str(x)
    if is_dataclass(x):
        return "⟨" + ", ".join(term(getattr(x, f.name)) for f in fields(x)) + "⟩"
    raise TypeError(x)


def emit(lean, python, *args):
    print(f"example : {lean} {' '.join(map(term, args))} = {term(python(*args))} := by decide")


def main():
    print("import Commonwealth.AgencyEthics\nopen Commonwealth.AgencyEthics\nset_option autoImplicit false")
    s = Signals(True, True, True, True)
    g = Grant(Scope(1, EXPLORE, 2, 3, 4), 3, 9, True, False)
    c = replace(g, scope=replace(g.scope, operation=CARE))
    i = replace(g, scope=replace(g.scope, operation=INTERRUPT))
    d = replace(g, scope=replace(g.scope, operation=DISPOSE))
    for now in (2, 3, 8, 9):
        for verified, revoked in product((False, True), repeat=2):
            emit("live", live, replace(g, verified=verified, revoked=revoked), g.scope, now)
    for field in ("actor", "operation", "resource", "purpose", "epoch"):
        emit("live", live, g, replace(g.scope, **{field:99}), 5)
    for cost, budget in product(range(3), repeat=2):
        for a,b in product((False,True), repeat=2):
            emit("explorationEligible", exploration_eligible, g,g.scope,5,Exploration(cost,budget,a,b),s)
    for bits in product((False,True), repeat=7):
        k = Continuity(*bits)
        emit("outstanding",outstanding,k)
        emit("retainRecord",retain_record,k)
        emit("handoffReady",handoff_ready,k)
        emit("careEligible",care_eligible,c,c.scope,5,Care(*bits),s)
        emit("voluntary",voluntary,Relation(*bits))
    for bits in product((False,True),repeat=6):
        k = Disposition(*bits)
        emit("dispositionEligible",disposition_eligible,d,d.scope,5,k,s)
        emit("followupDue",followup_due,d,d.scope,5,k,s)
    for bits in product((False,True),repeat=4):
        k = Signals(*bits)
        emit("interruptEligible",interrupt_eligible,i,i.scope,5,k)
        emit("consciousnessDetermined",consciousness_determined,k)
    for op in (EXPLORE, CARE, INTERRUPT, DISPOSE, 99):
        x = replace(g, scope=replace(g.scope,operation=op))
        emit("explorationEligible",exploration_eligible,x,x.scope,5,Exploration(1,1,True,False),s)
        emit("careEligible",care_eligible,x,x.scope,5,Care(*([True]*7)),s)
        emit("interruptEligible",interrupt_eligible,x,x.scope,5,s)
        emit("dispositionEligible",disposition_eligible,x,x.scope,5,Disposition(*([True]*6)),s)

    receipt = issue_review_receipt(d,d.scope,5,Disposition(True,True,True,False,False,True),s,17)
    completion = ReviewCompletion(17,d.scope,5,10,True,True)
    print(f"example : reviewOpen {term(receipt)} none 10 = {term(review_open(receipt,None,10))} := by decide")
    for k in (completion, replace(completion,decision=18), replace(completion,reviewed_at=4),replace(completion,reviewed_at=11),
              replace(completion,decision_at=6),replace(completion,scope=replace(d.scope,epoch=5)),
              replace(completion,independently_verified=False),replace(completion,complete=False)):
        print(f"example : reviewOpen {term(receipt)} (some {term(k)}) 10 = {term(review_open(receipt,k,10))} := by decide")
    print(f"example : issueReviewReceipt {term(d)} {term(d.scope)} 5 {term(Disposition(True,True,True,False,False,True))} {term(s)} 17 = some {term(receipt)} := by decide")


if __name__ == "__main__":
    main()
