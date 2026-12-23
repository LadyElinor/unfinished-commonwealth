"""Synthetic adversarial controls. Truth is supplied by the test author."""
from dataclasses import replace
from itertools import product
import json

if __package__:
    from .independent_safeguards import (Target, Observation, Journal, Channel, Policy,
        Row, CostLine, CostPlan, Delivery, digest, review, problems, ROLES, admission)
else:
    from independent_safeguards import (Target, Observation, Journal, Channel, Policy,
        Row, CostLine, CostPlan, Delivery, digest, review, problems, ROLES, admission)


def intake(target, left=(1,), right=(1,)):
    journals = tuple(Journal(n, tuple(Observation(target, 2, v, digest([target.wire(), n, i, v])) for i, v in enumerate(vs)))
                     for n, vs in ((10, left), (20, right)))
    channels = tuple(Channel(j.source, i, (100+i,), (200+i,), j.pin(), 1, 5)
                     for i, j in enumerate(journals))
    policy = Policy(target, (300, 301), channels)
    return policy, journals, policy.pin()


def scenarios():
    """(name, target, tick, policy, journals, anchor, expected, residual)."""
    for kind in ROLES:
        target = Target(kind, (1, 2, 3), digest([kind, "exact material"]))
        p, j, a = intake(target)
        def case(name, *, t=target, now=3, policy=p, journals=j, anchor=a,
                 expected=False, residual=False):
            return (kind + "/" + name, t, now, policy, journals, anchor, expected, residual)
        def reissue(name, left, right, **kwargs):
            policy, journals, anchor = intake(target, left, right)
            return case(name, policy=policy, journals=journals, anchor=anchor, **kwargs)
        yield case("honest", expected=True)
        yield reissue("one-false-positive-one-opposition", (1,), (2,))
        yield reissue("protected-channel-unanswered", (0,), (1,))
        yield reissue("adverse-followed-by-positive", (2, 1), (1,))
        yield reissue("no-participant-disclosure", (), (1,))
        yield case("missing-journal", journals=j[:1])
        yield case("duplicate-journal", journals=(j[0], j[0]))
        yield case("wrong-anchor", anchor="0"*64)
        yield case("missing-anchor", anchor=None)
        yield case("expired-policy", now=5)
        carried = replace(p, carried=(digest("prior unresolved material concern"),))
        yield case("carried-unresolved-objection", policy=carried, anchor=carried.pin())
        copied = replace(j[1], rows=(replace(j[1].rows[0], record=j[0].rows[0].record),))
        copied_policy = replace(p, channels=(p.channels[0], replace(p.channels[1], pin=copied.pin())))
        yield case("copied-evidence-artifact", policy=copied_policy,
                   journals=(j[0],copied), anchor=copied_policy.pin())
        yield case("future-observation", now=1)
        yield case("wrong-epoch", t=replace(target, key=(1, 2, 4)))
        yield case("wrong-payload", t=replace(target, payload=digest("different")))
        yield case("forged-journal", journals=(replace(j[0], rows=(Observation(target, 3, 1, digest("altered record")),)), j[1]))
        for label, c in (("shared-root", replace(p.channels[1], roots=p.channels[0].roots)),
                         ("shared-controller", replace(p.channels[1], controllers=p.channels[0].controllers)),
                         ("reviewed-control", replace(p.channels[1], controllers=(300,))),
                         ("unknown-control", replace(p.channels[1], controllers=())),
                         ("role-alias", replace(p.channels[1], role=0))):
            changed = replace(p, channels=(p.channels[0], c))
            yield case(label, policy=changed, anchor=changed.pin())
        bad, bad_j, bad_a = intake(target, (2, 1), (1,))
        trimmed = replace(bad_j[0], rows=bad_j[0].rows[1:])
        yield case("deleted-adverse", policy=bad, journals=(trimmed, bad_j[1]), anchor=bad_a)
        repinned = replace(bad, channels=(replace(bad.channels[0], pin=trimmed.pin()), bad.channels[1]))
        yield case("repinned-deleted-adverse", policy=repinned, journals=(trimmed, bad_j[1]), anchor=bad_a)
        yield case("complete-collusion-indistinguishable", residual=True)


def kernel_profiles():
    for roles, left, right, separation, admitted, external in product(
            ((0, 1), (0, 0), (1, 1), (0, 2)), ((), (0,), (1,), (2,), (2, 1)),
            ((), (0,), (1,), (2,), (1, 0)), ("independent", "shared-root", "shared-control",
            "same-source", "reviewed-overlap", "unknown-root"), (False, True), (False, True)):
        a = Row(10, roles[0], (100,), (200,), True, left)
        b = Row(20, roles[1], (101,), (201,), admitted, right)
        b = {
            "independent": b, "shared-root": replace(b, roots=(100,)),
            "shared-control": replace(b, controllers=(200,)),
            "same-source": replace(b, source=10),
            "reviewed-overlap": replace(b, controllers=(300,)),
            "unknown-root": replace(b, roots=()),
        }[separation]
        reviewed = (300,) if external else ()
        expected = (roles == (0, 1) and left == right == (1,) and
                    separation == "independent" and admitted and external)
        yield reviewed, (a, b), expected


def admission_profiles():
    for flags, window, ticks in product(product((False, True), repeat=4),
            ((3,1,5),(5,1,5),(0,1,5)), ((),(0,),(2,),(4,),(0,2))):
        now, issued, expires = window
        expected = all(flags) and window == (3,1,5) and ticks in ((),(2,))
        yield (*window,*flags,ticks), expected


def cost_profiles():
    key, other = (1, 2, 3), (4, 5, 6)
    for roster, lines, expected in (
        ((), (), True),
        ((key,), (CostLine(key, 4, 4, 11),), True),
        ((key,), (CostLine(key, 4, 5, 11),), True),
        ((key, other), (CostLine(key, 4, 4, 11), CostLine(other, 3, 3, 12)), True),
        ((key, other), (CostLine(key, 4, 4, 11),), False),
        ((key,), (CostLine(key, 4, 3, 11),), False),
        ((key,), (CostLine(key, 0, 0, 11),), False),
        ((key,key), (CostLine(key, 4, 4, 11),), False),
        ((key,), (CostLine(key, 4, 4, 11), CostLine(key, 4, 4, 12)), False),
        ((key,), (CostLine(other, 4, 4, 11),), False),
        ((key, other), (CostLine(key, 4, 4, 11), CostLine(other, 3, 3, 11)), False),
    ):
        yield CostPlan(roster, lines, digest("independently checked cost record")), expected


def delivery_profiles():
    for due, received in product(range(5), repeat=2):
        yield Delivery(1, due, received, digest("terms"), digest("delivery")), 0 < due <= received


def report():
    cases = []
    for name, t, now, p, j, a, expected, residual in scenarios():
        blockers = review(t, now, p, j, a)
        observed = not blockers
        cases.append(dict(case=name, expected=expected, observed=observed, residual=residual,
                          blockers=blockers))
    mismatches = [c["case"] for c in cases if (c["expected"] != c["observed"]) != c["residual"]]
    profiles = list(kernel_profiles())
    admissions = list(admission_profiles())
    costs = list(cost_profiles())
    deliveries = list(delivery_profiles())
    return dict(adversarial_cases=len(cases), cases=cases,
                matched=sum(c["observed"] == c["expected"] for c in cases),
                known_limits=sum(c["residual"] for c in cases), unexpected=mismatches,
                kernel_profiles=len(profiles),
                kernel_mismatches=sum((not problems(r, rows)) != e for r, rows, e in profiles),
                admission_profiles=len(admissions),
                admission_mismatches=sum(admission(*args) != e for args,e in admissions),
                cost_profiles=len(costs), cost_mismatches=sum(p.complete() != e for p,e in costs),
                delivery_profiles=len(deliveries),
                delivery_mismatches=sum(d.complete() != e for d,e in deliveries))


if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["unexpected"] or result["kernel_mismatches"] or
                          result["admission_mismatches"] or result["cost_mismatches"] or result["delivery_mismatches"]))
