"""Advisory safeguards for reliance on a claim, assent and continued power.

No output identifies anyone's authentic desires or authorizes action.
Unknown inputs must remain unassessed; do not convert them into verified flags.
"""
from itertools import product


def _flags(*values):
    if any(type(v) is not bool for v in values):
        raise ValueError("expected independently assessed, explicit Boolean inputs")


def claim_ready(prior, provenance, examined, symmetry, discernment, correction, unresolved):
    """Hold reliance if a material objection remains or a safeguard is missing."""
    _flags(prior, provenance, examined, symmetry, discernment, correction, unresolved)
    return all((prior, provenance, examined, symmetry, discernment, correction)) and not unresolved


def reliance(claim, assent, necessity):
    """Return limited reliance-on-assent and continuing-power review flags.

    Assent is the existing protected, current affirmative review result; necessity
    is the separate continuing necessity review. A false flag cannot invalidate
    an ordinary refusal, cut off support, or block independent protective action.
    """
    _flags(claim, assent, necessity)
    return claim and assent, claim and assent and necessity


def cases():
    for flags in product((False, True), repeat=7):
        yield "claimReady", flags, claim_ready(*flags)
    for flags in product((False, True), repeat=3):
        yield "reliance", flags, reliance(*flags)


if __name__ == "__main__":
    import sys
    if "--lean" in sys.argv:
        print("import Commonwealth.Desires\nopen EpistemicReview")
        for name, flags, expected in cases():
            args = " ".join(str(x).lower() for x in flags)
            value = str(expected).lower()
            print(f"example : {name} {args} = {value} := by decide")
    else:
        rows = list(cases())
        print(f"{len(rows)} Boolean cases; 128 claim review, 8 reliance.")
