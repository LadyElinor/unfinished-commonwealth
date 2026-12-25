"""Advisory comparison of prevalidated options for one act and one instant."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Option:
    rights: frozenset[str]
    adequate: bool  # same outcome, timely, no added burden or safety loss
    authorized: bool  # current and independently scoped to this act


@dataclass(frozen=True)
class Review:
    now: int
    expiry: int  # exclusive
    surrendered: bool
    complete: bool  # independently checked inventory of alternatives
    options: tuple[Option, ...]
    outstanding: frozenset[str]  # independently established obligations

    def permits(self, choice: Option) -> bool:
        """Single-account comparison only. For renewal use necessity.blockers."""
        if self.surrendered or not self.complete or not 0 <= self.now < self.expiry:
            return False
        return (choice in self.options and choice.adequate and choice.authorized
                and not any(o.adequate and o.authorized and o.rights < choice.rights
                            for o in self.options))

    def hand_back(self, successors_claimed: frozenset[str]) -> 'Review':
        """A claim of succession confers no rights or discharge under this grant."""
        from dataclasses import replace
        return replace(self, surrendered=True)


def experiment() -> dict[str, int]:
    """Independent finite oracle using bit masks for sets of three permissions."""
    from itertools import product
    counts = dict(cases=0, permitted=0, excess=0, tied=0, incomparable=0)
    for x, y, flags, time in product(range(8), range(8), range(64), (4, 5, 6)):
        def option(mask, shift):
            return Option(frozenset(str(i) for i in range(3) if mask & (1 << i)),
                          bool(flags & (1 << shift)), bool(flags & (2 << shift)))
        a, b = option(x, 0), option(y, 2)
        r = Review(time, 5, bool(flags & 16), bool(flags & 32), (a, b),
                   frozenset({'repair', 'appeal'}))
        live = flags & 51 == 35 and time == 4
        both = live and flags & 12 == 12
        excessive = both and x != y and x & y == y
        expected = live and not excessive
        after = r.hand_back(frozenset({'repair'}))
        if (r.permits(a) != expected or after.permits(a) or
                after.outstanding != r.outstanding or after.hand_back(frozenset()) != after):
            raise AssertionError((x, y, flags, time))
        counts['cases'] += 1
        counts['permitted'] += int(expected)
        counts['excess'] += int(excessive)
        counts['tied'] += int(both and x == y)
        counts['incomparable'] += int(both and x & y not in (x, y))
    return counts


if __name__ == '__main__':
    print(experiment())
