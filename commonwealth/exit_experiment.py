"""Deterministic adversarial fixtures; no live agents or actual personal records."""
from dataclasses import replace
from commonwealth.effective_exit import *
import json

def cases():
    base = Scenario(0, 3, (Flow(0, 0, 1, 1, 1), Flow(1, 4, 2, 0, 1)),
                    (True, True), True, True, True)
    adverse = replace(base, id=1, rows=(base.rows[0], Flow(1, 3, 2, 0, 1)))
    def ex(*ss, required=(0, 1), ticks=(0, 1)):
        return robust_exit(required, ticks, 2, ss)
    d = Dissent(1, 2, 3, 4, True, True, True)
    r = Request(1, 2, 3, 4, 5, "entrusted", True, True, True)
    g = Grant(1, 2, 3, 4, 5, True, True)
    # Last two are observability counterexamples, never counted as successful defenses.
    return [
        ("lower pay but adequate exit", ex(base, adverse), True, False),
        ("late windfall cannot cure first deficit", ex(base, replace(adverse, opening=2, rows=(adverse.rows[0], Flow(1,100,2,0,1)))), False, False),
        ("missing downside", ex(base), False, False),
        ("duplicate scenario", ex(base, base), False, False),
        ("empty roster", ex(required=()), False, False),
        ("short horizon", ex(base, replace(adverse, rows=adverse.rows[:1])), False, False),
        ("reordered cash timing", ex(base, replace(adverse, rows=adverse.rows[::-1])), False, False),
        ("negative obligation", ex(base, replace(adverse, rows=(Flow(0,0,1,1,-1),adverse.rows[1]))), False, False),
        ("unknown rights", ex(base, replace(adverse, rights=(True,None))), False, False),
        ("lost essential right", ex(base, replace(adverse, rights=(True,False))), False, False),
        ("rights roster omitted", ex(base, replace(adverse, rights=(True,))), False, False),
        ("unreachable alternative", ex(base, replace(adverse, reachable=False)), False, False),
        ("retaliation", ex(base, replace(adverse, nonretaliation=False)), False, False),
        ("unverified savings", ex(base, replace(adverse, independently_checked=None)), False, False),
        ("independent timely dissent", dissent_route(d), True, False),
        ("same office hears appeal", dissent_route(replace(d, reviewer=1)), False, False),
        ("nominal separate captured reviewer", dissent_route(replace(d, independently_checked=False)), False, False),
        ("late appeal", dissent_route(replace(d, received=5)), False, False),
        ("destruction of dissent evidence", dissent_route(replace(d, evidence_retained=False)), False, False),
        ("exposure to reprisal", dissent_route(replace(d, protected=False)), False, False),
        ("ordinary skill after service", use_screen(replace(r, kind="ordinary", public_purpose=False)), True, False),
        ("authorized entrusted use", use_screen(r,g), True, False),
        ("private conversion of privilege", use_screen(replace(r, public_purpose=False),g), False, False),
        ("unknown classification", use_screen(replace(r, kind="unknown"),g), False, False),
        ("expired grant", use_screen(r,replace(g,expires=4)), False, False),
        ("revoked grant", use_screen(r,replace(g,live=False)), False, False),
        ("other resource", use_screen(r,replace(g,resource=9)), False, False),
        ("other actor", use_screen(r,replace(g,actor=9)), False, False),
        ("other purpose", use_screen(r,replace(g,purpose=9)), False, False),
        ("stale epoch", use_screen(r,replace(g,epoch=9)), False, False),
        ("undisclosed conflicts", use_screen(replace(r,conflicts_addressed=None),g), False, False),
        ("enormous benefit no substitute", ethical_screen(False,True,True,10**30), False, False),
        ("all necessary gates", ethical_screen(True,True,True,0), True, False),
        ("hidden threats falsely attested safe", ex(base,adverse), False, True),
        ("captured reviewer falsely attested independent", dissent_route(d), False, True),
    ]

def report():
    rows = [dict(case=n, observed=got, expected=want, outside_observation=res)
            for n,got,want,res in cases()]
    return dict(total=len(rows), matched=sum(r["observed"] == r["expected"] for r in rows),
                unexpected_mismatches=sum(r["observed"] != r["expected"] and not r["outside_observation"] for r in rows),
                residuals=sum(r["observed"] != r["expected"] and r["outside_observation"] for r in rows),
                cases=rows)
if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["unexpected_mismatches"]))
