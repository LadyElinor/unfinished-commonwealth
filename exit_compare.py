"""Emit Lean decidable checks from the Python reference (valid typed projection)."""
import itertools
from dataclasses import replace
from commonwealth.effective_exit import *

def b(v): return str(v).lower()
def opt(v): return "none" if v is None else f"(some {b(v)})"
def f(v): return f"⟨{v.tick}, {v.available}, {v.essential}, {v.transition}, {v.obligations}⟩"
def ls(xs): return "[" + ", ".join(map(str,xs)) + "]"
def s(v):
    return f"⟨{v.id}, {v.opening}, {ls(map(f,v.rows))}, {ls(map(opt,v.rights))}, {opt(v.reachable)}, {opt(v.nonretaliation)}, {opt(v.independently_checked)}⟩"
def d(v): return f"⟨{v.challenged}, {v.reviewer}, {v.received}, {v.last_useful}, {opt(v.independently_checked)}, {opt(v.protected)}, {opt(v.evidence_retained)}⟩"
def r(v): return f"⟨{v.actor}, {v.resource}, {v.purpose}, {v.epoch}, {v.now}, .{v.kind}, {opt(v.public_purpose)}, {opt(v.lawful_terms)}, {opt(v.conflicts_addressed)}⟩"
def g(v): return "none" if v is None else f"(some ⟨{v.actor}, {v.resource}, {v.purpose}, {v.epoch}, {v.expires}, {opt(v.verified)}, {opt(v.live)}⟩)"
def emit(expr, result): print(f"example : {expr} = {b(result)} := by decide")

print("import Commonwealth.EffectiveExit\nopen Commonwealth.EffectiveExit\nset_option maxRecDepth 2048")
for opening,i,j,n,m in itertools.product(range(3),repeat=5):
    rows = (Flow(0,i,n,0,0), Flow(1,j,m,0,0))
    emit(f"prefixCovered {opening} {ls(map(f,rows))}",prefix_covered(opening,rows))
a=Scenario(0,2,(Flow(0,0,1,0,0),Flow(1,0,1,0,0)),(True,),True,True,True)
for kind,rights,ret,checked in itertools.product(range(4),(True,False,None),(True,False,None),(True,False,None)):
    x=replace(a,id=1,rights=(rights,),nonretaliation=ret,independently_checked=checked)
    ss=((a,x),(a,),(a,a),(x,a))[kind]
    emit(f"robustExit [0, 1] [0, 1] 1 {ls(map(s,ss))}",robust_exit((0,1),(0,1),1,ss))
for reviewer,received,checked,protected,retained in itertools.product((1,2),(3,4,5),(True,False,None),(True,False,None),(True,False,None)):
    x=Dissent(1,reviewer,received,4,checked,protected,retained)
    emit(f"dissentRoute {d(x)}",dissent_route(x))
grant=Grant(1,2,3,4,5,True,True)
for kind,pub,conf,gr in itertools.product(("ordinary","entrusted","unknown"),(True,False,None),(True,False,None),(None,grant,replace(grant,expires=4),replace(grant,epoch=3),replace(grant,live=False))):
    x=Request(1,2,3,4,5,kind,pub,True,conf)
    emit(f"useScreen {r(x)} {g(gr)}",use_screen(x,gr))
for e,d0,u in itertools.product((True,False),repeat=3):
    emit(f"ethicalScreen {b(e)} {b(d0)} {b(u)} 100",ethical_screen(e,d0,u,100))
