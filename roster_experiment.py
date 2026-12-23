"""The evaluator holds the census separately from the two reporting sources."""
from itertools import product
import json
from commonwealth.roster import Source, reconcile


def run():
    census = tuple("abcd")
    sets = [tuple(i for i, bit in zip(census, bits) if bit)
            for bits in product((False, True), repeat=len(census))]
    counts = dict(pairs=0, recovered_any=0, still_missing=0, identical_incomplete=0,
                  uncovered_despite_no_new_name=0, missed_with_complete_frame=0)
    frame = Source("week", "frame", "observer", census)
    for a, b in product(sets, repeat=2):
        office = Source("week", "office", "town", a)
        witness = Source("week", "log", "porter", b)
        report = reconcile(office, [witness])
        framed = reconcile(office, [witness], attested_frame=frame)
        unseen = set(census) - set(report["candidates"])
        counts["pairs"] += 1
        counts["recovered_any"] += bool(report["missing"])
        counts["still_missing"] += bool(unseen)
        counts["identical_incomplete"] += a == b and bool(unseen)
        counts["uncovered_despite_no_new_name"] += bool(unseen) and not report["missing"]
        counts["missed_with_complete_frame"] += bool(set(census)-set(framed["candidates"]))
    return counts


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
