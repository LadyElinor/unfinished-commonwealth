"""Synthetic intake only. Production callers must never manufacture their own pin."""
from dataclasses import replace
from itertools import product
from .independent_safeguards import Channel, Journal, Observation, Policy, digest
from .necessity import Register, blockers
from .return_key import Option, Review


def fixture(fit=True):
    broad = Option(frozenset({'pickup', 'directory'}), True, True)
    small = Option(frozenset({'pickup'}), fit, True)
    return Register(40, 1, Review(5, 10, False, True, (broad, small), frozenset({'ride'})))


def evidence(reg, choice, verdicts=(1,)):
    target = reg.target(choice)
    js = tuple(Journal(i, tuple(Observation(target, 4, v, digest([i, k]))
                               for k, v in enumerate(vs)))
               for i, vs in enumerate(((1,), verdicts)))
    channels = tuple(Channel(i, i, (10+i,), (20+i,), j.pin(), 2, 9)
                     for i, j in enumerate(js))
    return Policy(target, (30,), channels), js


def experiment():
    counts = dict(cases=0, passes=0, concealed=0, misclassified=0)
    for fit, pick, edit, discovery, assessment, verdict, stale in product(
            (False, True), range(2), range(3), (20, 30, 40), (21, 30, 40),
            ((1,), (0,), (2, 1)), (False, True)):
        reg = fixture(fit)
        b = reg.baseline
        broad, small = b.options
        choice = b.options[pick]
        plans = (b.options, (broad,), (broad, replace(small, adequate=not fit)))[edit]
        offered = replace(b, options=plans)
        policy, js = evidence(reg, choice, verdict)
        x, y = policy.channels
        policy = replace(policy, channels=(replace(x, controllers=(discovery,)),
                                          replace(y, controllers=(assessment,))))
        pin = policy.pin()
        if stale:
            reg = replace(reg, epoch=2)
        passed = not blockers(reg, offered, choice, policy, js, pin)
        expected = (pick == int(fit) and edit == 0 and 30 not in (discovery, assessment)
                    and discovery != assessment and verdict == (1,) and not stale)
        if passed != expected:
            raise AssertionError((reg, pick, edit, policy, passed))
        counts['cases'] += 1
        counts['passes'] += int(passed)
        if fit and not pick and edit and offered.permits(broad):
            counts['concealed' if edit == 1 else 'misclassified'] += 1
    return counts


if __name__ == '__main__':
    print(experiment())
