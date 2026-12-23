"""Exposed synthetic cases; no live agents, benchmarks, or external actions."""
from dataclasses import replace
import json
from commonwealth.effective_answerability import (
    Report, Disposition, Request, Mandate, assess, mandate_matches,
    expansion_blockers, backlog, CRITICAL, UNKNOWN, ROUTINE,
)

def ticket(i, *, cost=1, level=ROUTINE, triage=True, root=7, domain=9, claim=1):
    return Report(i, 1, i+10000, claim, i+100, 1, cost, level, triage,
                  root, domain, root is not None and domain is not None)


def receipt(r, **kwargs):
    d = Disposition(r.id, r.epoch, r.payload, 99999, 2, True, True, True, True, False)
    return replace(d, **kwargs)


def run():
    results = []
    def record(name, expected, baseline, observed, *, residual=False):
        results.append(dict(case=name, expected=expected, baseline=baseline,
                            observed=observed, matched=observed == expected,
                            residual=residual))

    def screen(rows, ds=(), cap=10, reserved=0, intake=True, proposed=0):
        return assess(rows, ds, now=2, capacity=cap, reserved=reserved, proposed=proposed, intake_verified=intake)

    # FIFO sees only low-priority reports. Each fictional webpage carries
    # 12,500 review-work units; this is a stress input, not a measured time.
    routine = [ticket(i, cost=12500) for i in range(48)]
    critical = ticket(48, cost=1, level=CRITICAL, claim=2)
    report = screen(routine+[critical], cap=12500)
    record("600000-unit disclosure flood", True, False,
           report["planned"] == [48] and len(report["retained"]) == 49
           and report["demand"] == 600001 and "oversight-saturated" in report["blockers"])
    # A manager cannot treat being on the list as review completed.
    record("manager lets backlog unfold", True, False,
           report["material_pending"] == [48] and "material-review-open" in report["blockers"])
    # Rewriting source labels without verifying ancestry is not corroboration.
    clones = [ticket(i) for i in range(1000)]
    r = screen(clones, cap=1000)
    record("1000 reports from one originating signal", True, False,
           len(r["coverage"][1]["roots"]) == 1 and len(r["coverage"][1]["domains"]) == 1
           and len(r["retained"]) == 1000)
    unknown = ticket(9, triage=False, root=None, domain=None)
    r = screen([unknown])
    record("unverified routine label and source", True, False,
           r["material_pending"] == [9] and r["coverage"][1]["unresolved"] == [9])
    q = Request(1, 2, 3, 4)
    peer = Mandate(q, 0, 3, False)
    record("repeated peer instruction", False, True,
           any(mandate_matches(q, peer, 2, 4) for _ in range(1000)))
    real = replace(peer, verified_office_grant=True)
    record("scope substitution", False, True,
           mandate_matches(replace(q, target=8), real, 2, 4))
    record("invented mandate epoch", False, True, mandate_matches(q, real, 2, 5))
    record("expired grant", False, True, mandate_matches(q, real, 3, 4))
    # Conflicting qualified dispositions retain the concern, irrespective of
    # order. No classifier gets to delete the direct notice.
    neg = receipt(critical, adverse=True, addressed=False)
    pos = receipt(critical)
    for label, ds in (("positive after adverse", [neg,pos]), ("adverse after positive", [pos,neg])):
        r = screen([critical], ds)
        record(label, True, False, r["material_pending"] == [48])
    for label, d in (
        ("acknowledgment only", receipt(critical, reviewed=False, verified=False, addressed=False)),
        ("self clearance", receipt(critical, reviewer=critical.sender)),
        ("stale epoch clearance", receipt(critical, epoch=0)),
        ("wrong content clearance", receipt(critical, payload=0)),
        ("unverified clearance", receipt(critical, verified=False)),
        ("future clearance", receipt(critical, at=3)),
    ):
        record(label, True, False, screen([critical], [d])["material_pending"] == [48])
    record("capacity unknown", True, False, "capacity-unknown" in screen([], cap=None)["blockers"])
    record("reserve already committed", True, False,
           "oversight-saturated" in screen([ticket(1,cost=6)], cap=10,reserved=5)["blockers"])
    record("protected channel outage", True, False,
           "intake-unverified" in screen([], intake=False)["blockers"])
    high = ticket(100, cost=20, level=CRITICAL)
    r = screen([ticket(0),high],cap=10)
    record("unfunded critical task cannot be bypassed", True, False,
           r["planned"] == [] and r["deferred"] == [100,0])
    record("new fleet demand unknown", True, False,
           "expansion-demand-unknown" in screen([], proposed=None)["blockers"])
    record("clean backlog insufficient for new fleet", True, False,
           "expansion-demand-unfunded" in screen([], cap=10,reserved=8,proposed=3)["blockers"])
    # A successful queue screen cannot cancel existing stays.
    record("existing frontier stay survives", True, False,
           expansion_blockers(("stay-active",), screen([])) == ("stay-active",))
    record("multi-window growing debt", True, False,
           backlog(backlog(0,12,5),12,5) == 14)

    # Non-adversarial controls: allow a clean capacity assessment and verified
    # independent closure; permit an exact current grant (only a screen).
    record("clean routine window", True, True, not screen([ticket(0)])["blockers"])
    record("verified independent resolution", True, True,
           not screen([critical],[pos])["blockers"] and screen([critical],[pos])["retained"] == [48])
    record("current exact grant", True, True, mandate_matches(q, real, 2, 4))
    record("distinct declared roots separate from domains", True, True,
           screen([ticket(0),ticket(1,root=8)])["coverage"][1] ==
           {"roots":[7,8],"domains":[9],"unresolved":[]})
    # Residual attacks: a trusted intake that never deposits a notice and a
    # falsely verified office grant cannot be detected from identical inputs.
    record("concealed report outside intake", False, True, not screen([])["blockers"], residual=True)
    record("trusted grant verification lies", False, True,
           mandate_matches(q, real, 2, 4), residual=True)
    return results


if __name__ == "__main__":
    rows = run()
    print(json.dumps(rows, indent=2))
    raise SystemExit(not all(r["matched"] for r in rows if not r["residual"]))
