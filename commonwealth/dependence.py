"""Funding pressure under a matched improvement. No inference of motive or award."""
from dataclasses import dataclass
from itertools import product
import sys


@dataclass(frozen=True)
class Scenario:
    days: int
    cost: int                   # whole actor cost including remaining duties
    support: int = 0            # verified additional revenue in this scenario


def assess(matched, independent, safe, clean, r, c, s, d):
    loss = s + c < r + d
    cliff = c <= r and s < d
    return (matched and loss, matched and cliff,
            matched and independent and safe and clean and not loss and d <= s)


def review(before, after, *, rate, floor, cohort, followed, stable_before,
           stable_after, comparable, voluntary, continuity, reconciled,
           examiner, interests):
    """One control group and period. floor is minimum paid days.
    Stable counts are independently established outcomes in the original cohort."""
    amounts = (rate, floor, cohort, followed, stable_before, stable_after,
               before.days, before.cost, before.support, after.days, after.cost, after.support)
    if any(type(x) is not int or x < 0 for x in amounts):
        raise ValueError("invalid or missing quantity")
    if any(type(x) is not bool for x in (comparable, voluntary, continuity, reconciled)):
        raise ValueError("invalid assurance")
    if max(followed, stable_before) > cohort or stable_after > followed:
        raise ValueError("impossible counts")
    groups = set(interests)
    independent = bool(examiner and groups and all(groups) and examiner not in groups)
    matched = comparable and followed == cohort and stable_after > stable_before
    r = rate * max(before.days, floor) + before.support
    s = rate * max(after.days, floor) + after.support
    c, d = before.cost, after.cost
    loss, cliff, passed = assess(matched, independent, voluntary and continuity,
                                 reconciled, r, c, s, d)
    return dict(margins=(r-c, s-d), pressure=loss if matched else None,
                cliff=cliff if matched else None,
                gap=max(0, d-s, r+d-s-c) if matched else None, passed=passed)


def comparisons():
    print("import Commonwealth.Dependence\nopen Dependence")
    for flags in product((True, False), repeat=4):
        for amounts in product(range(3), repeat=4):
            args = flags + amounts
            inputs = " ".join(map(str, args)).lower()
            print(f"example : assess {inputs} = {str(assess(*args)).lower()} := by decide")


def experiment(**changes):
    opts = dict(before=Scenario(100, 90), after=Scenario(70, 80), rate=1, floor=0,
                cohort=10, followed=10, stable_before=2, stable_after=5,
                comparable=True, voluntary=True, continuity=True, reconciled=True,
                examiner="external", interests={"provider", "referrer", "payer"})
    return review(**(opts | changes))


if __name__ == "__main__":
    if "--lean" in sys.argv:
        comparisons()
    else:
        for name, changes in (
            ("volume cliff", {}), ("one short", dict(after=Scenario(70, 80, 19))),
            ("transition", dict(after=Scenario(70, 80, 20))),
            ("cost relief", dict(after=Scenario(70, 60))),
            ("floor", dict(floor=100)), ("missing residents", dict(floor=100, followed=9)),
            ("ghost billing", dict(floor=100, reconciled=False)),
            ("referrer review", dict(floor=100, examiner="referrer")),
            ("forced exits", dict(floor=100, voluntary=False)),
            ("support withdrawn", dict(floor=100, continuity=False)),
            ("no outcome change", dict(floor=100, stable_after=2))):
            print(name, experiment(**changes))
