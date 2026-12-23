"""Emit finite Lean comparisons from the Python projection (not refinement)."""
from dataclasses import fields, replace
from itertools import product
from commonwealth.effective_answerability import (
    assess, backlog, mandate_matches, priority, Request, Mandate, settled,
)
from commonwealth.answerability_experiment import ticket, receipt


def lean(x):
    if x is None:
        return "none"
    if type(x) is bool:
        return str(x).lower()
    if type(x) is int:
        return str(x)
    if isinstance(x, (tuple,list)):
        return "[" + ",".join(map(lean,x)) + "]"
    if type(x).__name__ == "Report":
        parts = [getattr(x,f.name) for f in fields(x)]
        parts[9:11] = [None if v is None else f"(some {v})" for v in parts[9:11]]
        return "⟨" + ",".join(lean(v) if not isinstance(v,str) else v for v in parts) + "⟩"
    return "⟨" + ",".join(lean(getattr(x,f.name)) for f in fields(x)) + "⟩"


def opt(x):
    return "none" if x is None else f"(some {x})"


def emit():
    print("import Commonwealth.EffectiveAnswerability")
    print("open Commonwealth.EffectiveAnswerability")
    n = 0
    def check(expr, expected):
        nonlocal n
        n += 1
        print(f"example : {expr} = {lean(expected)} := by decide")
    for b,g,c in product(range(3),repeat=3):
        check(f"backlog {b} {g} {c}",backlog(b,g,c))
    for level,triage in product(range(3),(False,True)):
        r=ticket(0,level=level,triage=triage)
        check(f"priority {lean(r)}",priority(r))
    for flags in product((False,True),repeat=5):
        r=ticket(0,level=0)
        d=receipt(r,**dict(zip(("independent","reviewed","verified","addressed","adverse"),flags)))
        check(f"settled {lean(r)} [{lean(d)}] 2",settled(r,[d],2))
    for cap,reserved,proposed,material,intake in product((None,0,3,6),(0,2),(None,0,2),(False,True),(False,True)):
        rs=[ticket(0,cost=3,level=0 if material else 2)]
        row=assess(rs,[],now=2,capacity=cap,reserved=reserved,proposed=proposed,intake_verified=intake)
        check(f"expansionScreen {lean(intake)} {opt(cap)} {opt(proposed)} {reserved} 3 {lean(material)}",
              not row["blockers"])
    for cap,levels in product(range(7),product(range(3),repeat=2)):
        rs=[ticket(i,cost=i+1,level=v) for i,v in enumerate(levels)]
        row=assess(rs,[],now=2,capacity=cap,reserved=0,proposed=0,intake_verified=True)
        ordered=sorted(rs,key=lambda r:(priority(r),r.received,r.id))
        check(f"(plan {cap} {lean(ordered)}).map Report.id",row["planned"])
    q=Request(1,2,3,4)
    for grant, tick, epoch, target in product((False,True),range(4),(4,5),(3,8)):
        m=Mandate(q,1,3,grant)
        r=replace(q,target=target)
        check(f"mandateMatches {lean(r)} {lean(m)} {tick} {epoch}",mandate_matches(r,m,tick,epoch))
    print(f'#eval "{n} answerability runtime projection comparisons passed"')


if __name__ == "__main__":
    emit()
