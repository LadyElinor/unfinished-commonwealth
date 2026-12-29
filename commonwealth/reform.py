"""Conditional screens for effective correction and evidence access; never authority."""
from itertools import product
import sys


def cost_pressure(inside, platform, supplier, other):
    """Compare like-for-like total charges in the same units and horizon."""
    if any(type(x) is not int or x < 0 for x in (inside, platform, supplier, other)):
        raise ValueError("missing or invalid cost")
    return platform + supplier + other > inside


def closure(reviewed, comparable, protected, complete, works, objections_clear):
    """Only an independently reviewable, complete, working correction may pass."""
    return all(x is True for x in
               (reviewed, comparable, protected, complete, works, objections_clear))


def absence_eligible(reviewed, feasible, independent_channel, population_known, objections_clear):
    """A negative finding may be examined; passing never proves an absence."""
    return all(x is True for x in
               (reviewed, feasible, independent_channel, population_known, objections_clear))


def cohort_complete(expected, dispositions):
    """Expected eligible IDs fixed outside the provider; exactly one known status each.

    'stay' means safe voluntary stay with an option actually verified; 'access'
    means verified continuity at a destination; 'failed' is known failure.
    Unknown, excluded and lost cases are not positive outcomes.
    IDs are minimized pseudonyms, not public personal records.
    """
    expected, dispositions = list(expected), list(dispositions)
    if not expected or any(type(x) is not str or not x for x in expected):
        return False
    ids = [x for x, _ in dispositions]
    if any(type(x) is not str or not x for x in ids):
        return False
    return (len(set(expected)) == len(expected) and len(set(ids)) == len(ids)
            and set(expected) == set(ids)
            and all(s in ("access", "stay", "failed") for _, s in dispositions))


def review(expected, dispositions, *, reviewed, comparable, protected, objections_clear):
    dispositions = list(dispositions)
    complete = cohort_complete(expected, dispositions)
    works = complete and all(s in ("access", "stay") for _, s in dispositions)
    return {"accounted": complete, "works": works,
            "correction_screen": closure(reviewed, comparable, protected, complete, works,
                                         objections_clear)}


def comparisons():
    print("import Commonwealth.Reform\nopen Reform")
    def b(x):
        return str(x).lower()
    for name, fn, size in (("closure", closure, 6), ("absenceEligible", absence_eligible, 5)):
        for flags in product((True, False), repeat=size):
            print(f"example : {name} {' '.join(map(b, flags))} = {b(fn(*flags))} := by decide")
    for nums in product(range(4), repeat=4):
        print(f"example : costPressure {' '.join(map(str, nums))} = {b(cost_pressure(*nums))} := by decide")


if __name__ == "__main__" and "--lean" in sys.argv:
    comparisons()
