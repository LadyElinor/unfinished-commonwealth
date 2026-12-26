"""Evaluate one person's option to replace a provider without losing needed support."""
from dataclasses import dataclass, replace
from itertools import product
import sys


@dataclass(frozen=True)
class Route:
    group: str                   # ultimate control group of willing successor
    upfront: int
    starts: int                  # first confirmed day, original end inclusive
    accepts: bool = True
    complete: bool = True        # all required support, including accessibility
    restored: bool = True        # essential records usable at destination
    veto: bool = False           # discretionary incumbent permission required


def usable(works, cost, budget, start, last):
    return works and cost <= budget and start <= last + 1


def screen(reviewed, controls, current, alternative, requested):
    return (reviewed and controls and not current and alternative,
            reviewed and current and requested)


def review(current, alternative, *, incumbent, examiner, interested, budget, last,
           matched, controls, requested, protected):
    """A comparison needs matched evidence. A transfer needs a fresh protected request.
    Missing route evidence must not be encoded as a demonstrated failure."""
    routes = (current, alternative)
    flags = (matched, controls, requested, protected) + tuple(
        x for r in routes for x in (r.accepts, r.complete, r.restored, r.veto))
    if any(type(x) is not bool for x in flags):
        raise ValueError("unknown assurance")
    if any(type(x) is not int or x < 0 for x in
           (budget, last, *(v for r in routes for v in (r.upfront, r.starts)))):
        raise ValueError("unknown or invalid amount or day")
    groups = {incumbent, *(r.group for r in routes), *interested}
    independent = bool(examiner and all(groups) and examiner not in groups)

    def test(r):
        works = bool(r.group and r.group != incumbent and r.accepts and
                     r.complete and r.restored and not r.veto)
        return usable(works, r.upfront, budget, r.starts, last)

    now, other = map(test, routes)
    barrier, ready = screen(independent, controls, now, matched and other,
                            requested and protected)
    return dict(usable=now, barrier=barrier if independent and matched else None,
                ready=ready, bridge_days=max(0, current.starts-last-1),
                shortfall=max(0, current.upfront-budget))


def example(route=Route("new", 5, 11), **changes):
    settings = dict(alternative=Route("new", 5, 11), incumbent="old",
                    examiner="outside", interested=("payer",), budget=5, last=10,
                    matched=True, controls=True, requested=True, protected=True)
    return review(route, **(settings | changes))


def comparisons():
    print("import Commonwealth.Agency\nopen Agency")
    for flags in product((True, False), repeat=5):
        args = " ".join(map(str, flags)).lower()
        print(f"example : screen {args} = {str(screen(*flags)).lower()} := by decide")
    for w in (True, False):
        for nums in product(range(4), repeat=4):
            args = " ".join(map(str, (w, *nums))).lower()
            print(f"example : usable {args} = {str(usable(w, *nums)).lower()} := by decide")


if __name__ == "__main__":
    if "--lean" in sys.argv:
        comparisons()
    else:
        base = Route("new", 5, 11)
        for label, change, context in (
            ("continuous support", {}, {}), ("chosen stay", {}, dict(requested=False)),
            ("affiliate", dict(group="old"), {}), ("veto", dict(veto=True), {}),
            ("unreadable export", dict(restored=False), {}),
            ("service lost", dict(complete=False), {}), ("fee", dict(upfront=6), {}),
            ("gap", dict(starts=13), {}), ("no acceptance", dict(accepts=False), {}),
            ("shared shortage", dict(starts=13), dict(alternative=replace(base, starts=13))),
            ("conflicted examiner", {}, dict(examiner="payer")),
            ("retaliation risk", {}, dict(protected=False)),
            ("unmatched", dict(veto=True), dict(matched=False)),
            ("outside control", dict(starts=13), dict(controls=False))):
            print(label, example(replace(base, **change), **context))
