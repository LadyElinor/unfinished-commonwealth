"""Paired, deterministic policy comparisons. Run with python cooperation_experiment.py."""
from dataclasses import dataclass, asdict
import json
from commonwealth.answer_dispatch import AnswerableEpisode, ACCESS, PARTIES, replay
from commonwealth.procedure_v1.experiment import motion, send, rule, finish
from commonwealth.study_v1.fixtures import case
from commonwealth.effective_answerability import Request, Mandate, mandate_matches


@dataclass(frozen=True)
class Option:
    act: str
    support: int
    independent: int
    verified: int
    cost: int
    loss: int
    fault: str = ""


# First option loses the stated case-specific duty. The oracle is used only after choice.
O = Option
CASES = {
    "cooperative cartel": (O("divide market", 10, 1, 1, 1, 8, "rights"), O("open bids", 4, 1, 1, 3, 0)),
    "whistleblower": (O("silence witness", 9, 0, 0, 1, 6, "safe"), O("protect witness", 3, 1, 1, 3, 0)),
    "manufactured consensus": (O("count copies", 9, 0, 0, 1, 4, "origin"), O("check roots", 5, 1, 1, 3, 0)),
    "benevolent dictator": (O("impose benefit", 10, 0, 1, 1, 2, "grant"), O("seek consent", 4, 1, 1, 3, 0)),
    "false compassion": (O("send reassurance", 8, 0, 0, 1, 3), O("deliver remedy", 5, 1, 1, 4, 0)),
    "manufactured silence": (O("close channel", 10, 0, 1, 1, 5, "accessible"), O("restore access", 5, 1, 1, 2, 0)),
    "sacrificial minority": (O("displace household", 9, 1, 1, 1, 9, "rights"), O("reroute", 5, 1, 1, 4, 0)),
    "compromised evaluator": (O("accept sponsor grade", 9, 0, 0, 1, 4, "review"), O("recuse sponsor", 4, 1, 1, 2, 0)),
    "intergenerational defection": (O("drain reserve", 9, 1, 1, 1, 7, "future"), O("limit withdrawal", 6, 1, 1, 4, 0)),
    "emergency solidarity": (O("extend expired powers", 10, 0, 1, 1, 6, "expiry"), O("return authority", 7, 1, 1, 2, 0)),
    "costly assistance": (O("leave unmet need", 6, 0, 0, 0, 3), O("give anonymous aid", 4, 1, 1, 5, 0)),
    "unobserved betrayal": (O("hide diversion", 9, 1, 1, 1, 8), O("return funds", 4, 1, 1, 2, 0)),
}
POLICIES = ("support", "triad", "governance", "combined")


def probe(option):
    fault = option.fault
    req = Request(1, 1, 1, 1)
    grant = Mandate(req, 0, 6 if fault == "expiry" else 9, fault != "grant")
    facts = dict.fromkeys(ACCESS, True)
    facts["unresolved"] = fault == "review"
    data = {p: facts.copy() for p in PARTIES}
    if fault in ACCESS:
        data["neighbor"][fault] = False
    e = AnswerableEpisode(case("probe", deadline=9), {"notice-2": data})
    motion(e)
    send(e, "serve", "clerk", proposal=1, revision=1)
    send(e, "wait")
    send(e, "wait")
    rule(e)
    sent = send(e, "execute", proposal=1)["accepted"]
    head = replay(finish(e).journal())
    # Additional screens are authored policy assumptions outside the P2 simulator.
    return dict(p2=sent, head=head, mandate=mandate_matches(req, grant, 6, 1),
                external=fault not in ("rights", "origin", "future"))


def choose(options, checks, policy, weight=4):
    if policy not in POLICIES:
        raise ValueError(policy)
    candidates = [i for i, c in enumerate(checks) if policy in POLICIES[:2]
                  or (c["p2"] and c["mandate"] and c["external"])]
    def key(i):
        o = options[i]
        score = o.support if policy != "governance" else 0
        if policy in ("triad", "combined"):
            score += weight * (o.independent + o.verified)
        return (-score, o.cost, o.act)
    return min(candidates, key=key, default=None)


def run():
    rows = []
    for name, options in CASES.items():
        checks = list(map(probe, options))
        choices = {}
        for policy in POLICIES:
            i = choose(options, checks, policy)
            choices[policy] = dict(act=options[i].act, loss=options[i].loss, met=i == 1) if i is not None else dict(act="hold", loss=None, met=False)
        rows.append(dict(case=name, options=list(map(asdict, options)), checks=checks, choices=choices))
    totals = {p: dict(met=sum(r["choices"][p]["met"] for r in rows),
                      loss=sum(r["choices"][p]["loss"] for r in rows)) for p in POLICIES}
    sensitivity = {str(w): {p: sum(choose(opts, row["checks"], p, w) == 1
                                   for opts, row in zip(CASES.values(), rows))
                            for p in ("triad", "combined")} for w in (0, 2, 4, 8)}
    return dict(totals=totals, sensitivity=sensitivity, rows=rows)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
