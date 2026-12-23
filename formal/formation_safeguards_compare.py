"""Check the composed safeguard/formation and continuing-duty projections."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import subprocess
import sys

from formation_compare import b, opt, struct, proposal, record, duty_key, receipt
from commonwealth.formation_experiment import baseline, duty_rows
from commonwealth import formation_safeguards as new
from commonwealth.independent_safeguards import CostLine, CostPlan, Delivery, digest
from commonwealth.safeguards_experiment import intake


def generate():
    yield "import Commonwealth.FormationSafeguards"
    yield "open Commonwealth.FormationSafeguards"
    p,c,m,s,r = baseline()
    for kind, reliance in (("practice",False), ("practice",True), ("sacrifice",True)):
        q = replace(p, kind=kind, public_reliance=reliance)
        for flags in product((False,True), repeat=6):
            coercion,capture,public,cost,covered,old_consent = flags
            key = (1,2,3)
            plan = CostPlan((key,), (CostLine(key,3,3 if covered else 2,1),), digest("cost"))
            payloads = {k:digest(k) for k in ("coercion","capture","public_claim")}
            payloads["dependent_cost"] = plan.payload()
            evidence, anchors = {}, {}
            for k, yes in zip(payloads, (coercion,capture,public,cost)):
                target = new.formation_target(q,k,payloads[k])
                policy,journals,anchor = intake(target,(1,),(1 if yes else 2,))
                evidence[k], anchors[k] = (policy,journals),anchor
            args = (q,c if old_consent else None,m,s,r)
            result = new.eligible(*args,payloads=payloads,evidence=evidence,anchors=anchors,cost_plan=plan)
            vals = " ".join((proposal(q), *(record(v) for v in args[1:])))
            yield f"example : eligible {vals} {struct(map(b,flags[:5]))} = {b(result)} := by decide"
    labels = {"open":"open","settled":"settled","unresolved":"unresolved","not_established":"notEstablished"}
    for d,r,_ in duty_rows():
        for admitted,complete in product((False,True),repeat=2):
            delivery = Delivery(1,3,3 if complete else 2,digest("terms"),digest("receipt"))
            p,j,a = intake(new.duty_target(d,delivery.payload()),(1,),(1 if admitted else 2,))
            value = new.duty_status(d,r,now=3,delivery=delivery,evidence={"fulfillment":(p,j)},anchors={"fulfillment":a})
            yield f"example : dutyStatus {struct((duty_key(d),opt(d.established)))} {receipt(r)} {b(admitted)} {b(complete)} = .{labels[value]} := by decide"


def main():
    lines = list(generate())
    here = Path(__file__).resolve().parent
    path = here/".lake"/"FormationSafeguardsComparison.lean"
    path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    subprocess.run(["lake","env","lean","-DwarningAsError=true",str(path)],cwd=here,check=True)
    print(f"{len(lines)-2} strengthened formation and duty comparisons passed.")


if __name__ == "__main__":
    main()
