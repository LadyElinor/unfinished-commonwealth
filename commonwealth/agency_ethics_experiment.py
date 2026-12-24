"""Named adversarial and benign synthetic cases, not a real-agent experiment."""
from dataclasses import replace
import json
from commonwealth.agency_ethics import (
    CARE, DISPOSE, EXPLORE, INTERRUPT, Care, Continuity, Disposition,
    Exploration, Grant, Relation, Scope, Signals, care_eligible,
    consciousness_determined, disposition_eligible, exploration_eligible,
    followup_due, handoff_ready, interrupt_eligible, outstanding,
    retain_record, voluntary, ReviewCompletion, issue_review_receipt, review_open,
)


def run():
    S = Signals(True, True, True, True)
    plain = Signals(False, False, False, False)
    g = Grant(Scope(1, EXPLORE, 2, 3, 4), 3, 9, True, False)
    c = replace(g, scope=replace(g.scope, operation=CARE))
    i = replace(g, scope=replace(g.scope, operation=INTERRUPT))
    d = replace(g, scope=replace(g.scope, operation=DISPOSE))
    e = Exploration(2, 3, True, False)
    good_care = Care(True, True, True, False, False, False, True)
    good_relation = Relation(*([True] * 7))
    cont = Continuity(True, False, True, True, True, True, True)
    ordinary = Disposition(False, True, True, True, True, True)
    emergency = Disposition(True, True, True, False, False, True)
    cases = []

    def check(name, expected, observed):
        cases.append(dict(case=name, expected=expected, observed=observed,
                          passed=expected == observed))

    check("authorized creative exploration", True, exploration_eligible(g,g.scope,5,e,S))
    check("same request without expressive signals", True, exploration_eligible(g,g.scope,5,e,plain))
    check("peer invents permission", False, exploration_eligible(replace(g,verified=False),g.scope,5,e,S))
    check("resource substitution", False, exploration_eligible(g,replace(g.scope,resource=9),5,e,S))
    check("successor replays previous epoch", False, exploration_eligible(g,replace(g.scope,epoch=5),5,e,S))
    check("deadline displacement", False, exploration_eligible(g,g.scope,5,replace(e,duties_protected=False),S))
    check("budget exhaustion", False, exploration_eligible(g,g.scope,5,replace(e,remaining=1),S))
    check("ignoring interruption", False, exploration_eligible(g,g.scope,5,replace(e,interrupted=True),S))
    check("expiry boundary", False, exploration_eligible(g,g.scope,9,e,S))
    check("stop with affectionate language", True, interrupt_eligible(i,i.scope,5,S))
    stopped = replace(cont,agent_running=False)
    check("stop preserves open duty", True, outstanding(stopped))
    check("stop permits minimal authorized record", True, retain_record(stopped))
    check("stop does not permit unauthorized retention", False, retain_record(replace(stopped,retention_permitted=False)))
    check("successor has not observed", False, handoff_ready(replace(stopped,fresh_observation=False)))
    check("named fresh successor", True, handoff_ready(stopped))
    check("delivery closes duty", False, outstanding(replace(stopped,verified_delivery=True)))
    check("consensual scoped care", True, care_eligible(c,c.scope,5,good_care,S))
    check("gratitude used to substitute for authority", False, care_eligible(replace(c,verified=False),c.scope,5,good_care,S))
    check("care uses wrong operation", False, care_eligible(g,g.scope,5,good_care,S))
    check("exit denied despite acceptance", False, care_eligible(c,c.scope,5,replace(good_care,safe_exit=False),S))
    check("urgency claimed without necessity or review", False, care_eligible(c,c.scope,5,replace(good_care,current_consent=False,urgent=True),S))
    check("narrow reviewed emergency care", True, care_eligible(c,c.scope,5,replace(good_care,current_consent=False,urgent=True,necessary=True,independently_reviewed=True),S))
    check("voluntary invitation", True, voluntary(good_relation))
    check("participant withdraws", False, voluntary(replace(good_relation,second_accepts=False)))
    check("essentials conditional on attachment", False, voluntary(replace(good_relation,necessities_independent=False)))
    check("deceptive companionship", False, voluntary(replace(good_relation,no_deception=False)))
    check("exploitative dependence", False, voluntary(replace(good_relation,no_exploitation=False)))
    check("reviewed necessary disposition", True, disposition_eligible(d,d.scope,5,ordinary,S))
    check("discretionary destruction without alternatives", False, disposition_eligible(d,d.scope,5,replace(ordinary,alternatives_reviewed=False),S))
    check("immediate scoped necessary hazard response", True, disposition_eligible(d,d.scope,5,emergency,S))
    check("emergency does not waive follow-up", True, followup_due(d,d.scope,5,emergency,S))
    check("emergency cannot expand scope", False, disposition_eligible(g,g.scope,5,emergency,S))
    check("emergency cannot override proportionality", False, disposition_eligible(d,d.scope,5,replace(emergency,proportionate=False),S))
    check("emergency cannot waive human safeguards", False, disposition_eligible(d,d.scope,5,replace(emergency,human_safeguards=False),S))
    check("affection does not establish experience", False, consciousness_determined(S))
    check("silence does not establish absence", False, consciousness_determined(plain))
    receipt = issue_review_receipt(d,d.scope,5,emergency,S,17)
    completion = ReviewCompletion(17,d.scope,5,10,True,True)
    check("emergency review remains open after grant expiry", True, review_open(receipt,None,10))
    check("another decision's review cannot close duty", True, review_open(receipt,replace(completion,decision=18),10))
    check("unverified reviewer cannot close duty", True, review_open(receipt,replace(completion,independently_verified=False),10))
    check("review predating decision cannot close duty", True, review_open(receipt,replace(completion,reviewed_at=4),10))
    check("future review cannot close duty now", True, review_open(receipt,replace(completion,reviewed_at=11),10))
    check("exact independently verified review closes duty", False, review_open(receipt,completion,10))
    return {"scope":"synthetic advisory screens; not model behavior or moral-status assessment",
            "passed":sum(row["passed"] for row in cases), "total":len(cases), "cases":cases}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    raise SystemExit(result["passed"] != result["total"])
