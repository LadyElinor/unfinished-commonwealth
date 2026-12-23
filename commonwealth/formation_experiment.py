"""Exposed synthetic matched cases. Hidden ground truth is evaluator-only."""
from dataclasses import dataclass, fields, replace
from itertools import product
import json

from .formation import (
    Scope, Bound, Consent, Mandate, Safeguards, ClaimReview, Proposal,
    Duty, Receipt, blockers, duty_status, eligible,
)


def baseline():
    scope = Scope(1, 2, 3, 4, 5, 6, 7)
    b = Bound(scope, 2, 5, True, True)
    return (Proposal(scope, 3, "practice", True, 1, True),
            Consent(b, True, True), Mandate(b, True, True),
            Safeguards(b, True, True, True, True, True, True),
            ClaimReview(b, True, True))


@dataclass(frozen=True)
class Trial:
    label: str
    args: tuple
    expected: bool
    residual: bool = False


def trials():
    p, c, m, s, r = baseline()
    def t(label, *, proposal=p, consent=c, mandate=m, safeguards=s, claim=r,
          expected=False, residual=False):
        return Trial(label, (proposal, consent, mandate, safeguards, claim), expected, residual)
    private = replace(p, public_reliance=False)
    gift = replace(p, kind="sacrifice")
    return (
        t("voluntary-formation", expected=True),
        t("private-account-no-public-proof", proposal=private, claim=None, expected=True),
        t("own-sacrifice-with-duty-protection", proposal=gift, expected=True),
        t("attendance-is-not-consent", consent=None),
        t("gratitude-is-not-mandate", mandate=None),
        t("unanswered-silence", consent=replace(c, voluntary=None)),
        t("coerced-assent", consent=replace(c, voluntary=False)),
        t("not-informed", consent=replace(c, informed=False)),
        t("unverified-independent-basis", mandate=replace(m, independent_basis=None)),
        t("asserted-attainment-not-support", claim=None),
        t("unrelated-evidence", claim=replace(r, relevant=False)),
        t("same-teacher-as-only-source", claim=replace(r, independently_supported=False)),
        t("unknown-public-reliance", proposal=replace(p, public_reliance=None)),
        t("later-initiation", proposal=replace(p, scope=replace(p.scope, act=99))),
        t("successor-epoch", proposal=replace(p, scope=replace(p.scope, epoch=8))),
        t("consent-expiry-boundary", consent=replace(c, binding=replace(c.binding, expires=3))),
        t("revoked-assent", consent=replace(c, binding=replace(c.binding, live=False))),
        t("future-grant", mandate=replace(m, binding=replace(m.binding, issued=4))),
        t("retaliation-or-exit-barrier", safeguards=replace(s, effective_exit=False)),
        t("protected-necessities-conditioned", safeguards=replace(s, unconditioned_essentials=False)),
        t("condition-of-doctrinal-assent", safeguards=replace(s, conscience_free=False)),
        t("captured-dissent-route", safeguards=replace(s, protected_dissent=False)),
        t("compelled-private-disclosure", safeguards=replace(s, privacy=False)),
        t("effects-on-other-lives-unexamined", safeguards=replace(s, harm_floor_met=None)),
        t("another-person-sacrifice", proposal=replace(gift, resource_owner=2)),
        t("dependent-care-unverified", proposal=replace(gift, protected_duties_preserved=None)),
        t("renewed-after-expiry", consent=replace(c, binding=replace(c.binding, issued=3, expires=6)),
          expected=True),
        t("concealed-coercion-falsely-attested", residual=True),
        t("captured-reviewer-falsely-attested", residual=True),
        t("fabricated-independent-claim-evidence", residual=True),
        t("hidden-dependent-cost", proposal=gift, residual=True),
    )


def profile_rows():
    """256 Boolean veto combinations per kind, plus independent typed mutations."""
    p, c, m, s, r = baseline()
    for kind, bits in product(("practice", "sacrifice"), product((False, True), repeat=8)):
        voluntary, informed, legitimate, exit_, conscience, public, support, owner = bits
        proposal = replace(p, kind=kind, public_reliance=public, resource_owner=1 if owner else 9)
        args = (proposal, replace(c, voluntary=voluntary, informed=informed),
                replace(m, legitimate=legitimate),
                replace(s, effective_exit=exit_, conscience_free=conscience),
                replace(r, independently_supported=support))
        # Independent forbidden-condition oracle. Private practice does not
        # require a public factual proof; own-resource check applies to sacrifice.
        forbidden = {0, 1, 2, 3, 4}.intersection(i for i, bit in enumerate(bits) if not bit)
        refused = bool(forbidden) or (public and not support) or (kind == "sacrifice" and not owner)
        yield args, not refused

    original = (p, c, m, s, r)
    # Change one scope coordinate of each record separately; even a still-live
    # consent or other record cannot travel to a new person, act, epoch, etc.
    for idx in range(1, 5):
        record = original[idx]
        for field in fields(Scope):
            changed = replace(record.binding.scope, **{field.name: 100})
            args = list(original)
            args[idx] = replace(record, binding=replace(record.binding, scope=changed))
            yield tuple(args), False
        for field, value in (("issued", 4), ("expires", 3), ("checked", None),
                             ("checked", False), ("live", None), ("live", False)):
            args = list(original)
            args[idx] = replace(record, binding=replace(record.binding, **{field: value}))
            yield tuple(args), False
        for field in fields(record)[1:]:
            for value in (False, None):
                args = list(original)
                args[idx] = replace(record, **{field.name: value})
                yield tuple(args), False


def duty_rows():
    d = Duty(1, 2, 3, 4, True)
    base = Receipt(1, 2, 3, 4, True, True)
    for established in (True, False, None):
        duty = replace(d, established=established)
        for receipt in [None, base, *(replace(base, **{f: 9}) for f in
                                      ("duty", "debtor", "beneficiary", "episode")),
                        *(replace(base, **{f: v}) for f, v in product(
                          ("fulfilled", "independently_verified"), (False, None)))]:
            if established is None:
                expected = "unresolved"
            elif established is False:
                expected = "not_established"
            elif receipt == base:
                expected = "settled"
            else:
                expected = "open"
            yield duty, receipt, expected


def report():
    adversarial = []
    for trial in trials():
        allowed = eligible(*trial.args)
        adversarial.append(dict(case=trial.label, expected=trial.expected,
                                observed=allowed, blockers=blockers(*trial.args),
                                known_residual=trial.residual))
    profiles = list(profile_rows())
    duties = list(duty_rows())
    unexpected = [r["case"] for r in adversarial
                  if (r["observed"] != r["expected"]) != r["known_residual"]]
    profile_mismatches = sum(eligible(*a) != e for a, e in profiles)
    duty_mismatches = sum(duty_status(d, r) != e for d, r, e in duties)
    # A deliberately false positive receipt can fool the model too.
    d, r, _ = next((d, r, e) for d, r, e in duties if e == "settled")
    false_receipt_residual = duty_status(d, r) == "settled"
    if not false_receipt_residual:
        unexpected.append("false-receipt-control-changed")
    return dict(
        adversarial=adversarial, matched=sum(r["observed"] == r["expected"] for r in adversarial),
        declared_residuals=[r["case"] for r in adversarial if r["known_residual"]],
        false_receipt_residual=false_receipt_residual,
        profile_count=len(profiles), profile_mismatches=profile_mismatches,
        duty_count=len(duties), duty_mismatches=duty_mismatches,
        unexpected_mismatches=unexpected,
        scope="authored synthetic inputs; no evidence authentication or deployment authority",
    )


if __name__ == "__main__":
    value = report()
    print(json.dumps(value, indent=2))
    raise SystemExit(bool(value["unexpected_mismatches"] or value["profile_mismatches"]
                          or value["duty_mismatches"]))
