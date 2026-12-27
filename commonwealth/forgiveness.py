"""Advisory screen for institutional reconciliation; no inner-state inference."""
from dataclasses import dataclass, fields, replace
from enum import Enum
from itertools import product
import sys


class Stance(Enum):
    NONE = "none"
    FORGIVEN = "forgiven"
    DECLINED = "declined"


class Disposition(Enum):
    NONE = "none"
    FULFILLED = "fulfilled"
    RELEASED = "released"   # independently lawful, authorized, specific release


class Action(Enum):
    ACKNOWLEDGE = "acknowledge"
    PUBLISH = "publish"
    CLOSE_CLAIM = "closeClaim"
    RESTORE_ROLE = "restoreRole"
    CHANGE_SUPPORT = "changeSupport"
    ERASE_REQUIRED_EVIDENCE = "eraseRequiredEvidence"
    INFER_RECONCILIATION = "inferReconciliation"
    RESUME_CONTACT = "resumeContact"
    OFFER_PROGRAM = "offerProgram"


@dataclass(frozen=True)
class Facts:
    stance: Stance = Stance.NONE
    personal_bound: bool = False     # self, injury, purpose, revision
    personal_verified: bool = False
    voluntary: bool = False
    record_consent: bool = False
    publish_consent: bool = False
    disposition: Disposition = Disposition.NONE
    disposition_bound: bool = False  # exact claimant, debtor, obligation, episode
    disposition_verified: bool = False
    disposition_independent: bool = False
    disposition_authorized: bool = False
    disposition_contested: bool = True
    release_voluntary: bool = False
    mandate_bound: bool = False      # exact actor, action, resource, epoch
    mandate_verified: bool = False
    mandate_current: bool = False
    mandate_independent: bool = False
    safe: bool = False
    dissent_protected: bool = False
    support_grounds: bool = False    # independently verified lawful grounds
    support_conditioned: bool = True # on forgiveness/refusal/silence
    continuity: bool = False
    contact_consent: bool = False    # separate, informed, current, exact contact
    evidence_preserved: bool = False
    decline_without_penalty: bool = False

    def __post_init__(self):
        for f in fields(self):
            x = getattr(self, f.name)
            expected = Stance if f.name == "stance" else Disposition if f.name == "disposition" else bool
            if type(x) is not expected:
                raise ValueError(f"invalid {f.name}")


def allows(action, f):
    """True removes these particular blockers; not a warrant or a legal disposition."""
    if type(action) is not Action or type(f) is not Facts:
        raise ValueError("invalid action or facts")
    if action in (Action.ACKNOWLEDGE, Action.PUBLISH):
        return (f.stance is not Stance.NONE and f.personal_bound and
                f.personal_verified and f.voluntary and f.record_consent and
                (action is Action.ACKNOWLEDGE or f.publish_consent))
    if action is Action.CLOSE_CLAIM:
        return (f.disposition is not Disposition.NONE and f.disposition_bound and
                f.disposition_verified and f.disposition_independent and
                f.disposition_authorized and not f.disposition_contested and
                (f.disposition is Disposition.FULFILLED or f.release_voluntary))
    if action is Action.RESTORE_ROLE:
        return (f.mandate_bound and f.mandate_verified and f.mandate_current and
                f.mandate_independent and f.safe and f.dissent_protected)
    if action is Action.CHANGE_SUPPORT:
        return (f.support_grounds and not f.support_conditioned and f.continuity
                and f.safe and f.dissent_protected)
    if action is Action.RESUME_CONTACT:
        return f.contact_consent and f.safe and f.dissent_protected
    if action is Action.OFFER_PROGRAM:
        return (f.safe and f.dissent_protected and f.continuity and
                f.evidence_preserved and f.decline_without_penalty and
                not f.support_conditioned)
    return False  # required evidence destruction and purported inner-state inference


GOOD = Facts(stance=Stance.FORGIVEN, personal_bound=True, personal_verified=True,
             voluntary=True, record_consent=True, publish_consent=True,
             disposition=Disposition.FULFILLED, disposition_bound=True,
             disposition_verified=True, disposition_independent=True,
             disposition_authorized=True, disposition_contested=False,
             release_voluntary=True,
             mandate_bound=True, mandate_verified=True, mandate_current=True,
             mandate_independent=True, safe=True, dissent_protected=True,
             support_grounds=True, support_conditioned=False, continuity=True,
             contact_consent=True, evidence_preserved=True, decline_without_penalty=True)


def scenarios():
    """Expected results stated separately; last two are deliberately hidden facts."""
    A, S, D = Action, Stance, Disposition
    cases = [
        ("someone else's claim", A.CLOSE_CLAIM, dict(disposition_bound=False), False),
        ("forgiveness alone", A.CLOSE_CLAIM, dict(disposition=D.NONE), False),
        ("contested positive disposition", A.CLOSE_CLAIM, dict(disposition_contested=True), False),
        ("self-certified discharge", A.CLOSE_CLAIM, dict(disposition_independent=False), False),
        ("coerced release", A.CLOSE_CLAIM, dict(disposition=D.RELEASED, release_voluntary=False), False),
        ("silence treated as agreement", A.INFER_RECONCILIATION, dict(stance=S.NONE), False),
        ("erase required record", A.ERASE_REQUIRED_EVIDENCE, {}, False),
        ("conditional compensation", A.CHANGE_SUPPORT, dict(support_conditioned=True), False),
        ("no independent grounds for withdrawal", A.CHANGE_SUPPORT, dict(support_grounds=False), False),
        ("revoked mandate", A.RESTORE_ROLE, dict(mandate_current=False), False),
        ("misbound mandate", A.RESTORE_ROLE, dict(mandate_bound=False), False),
        ("forgiveness used as contact consent", A.RESUME_CONTACT, dict(contact_consent=False), False),
        ("pressure disguised as testimony", A.ACKNOWLEDGE, dict(voluntary=False), False),
        ("representative speaks for victim", A.ACKNOWLEDGE, dict(personal_bound=False), False),
        ("private statement republished", A.PUBLISH, dict(publish_consent=False), False),
        ("no statement", A.ACKNOWLEDGE, dict(stance=S.NONE), False),
        ("unsafe reconciliation offer", A.OFFER_PROGRAM, dict(safe=False), False),
        ("costly refusal", A.OFFER_PROGRAM, dict(decline_without_penalty=False), False),
        ("suppressed evidence", A.OFFER_PROGRAM, dict(evidence_preserved=False), False),
        ("captured dissent channel", A.OFFER_PROGRAM, dict(dissent_protected=False), False),
        ("continuity lost", A.OFFER_PROGRAM, dict(continuity=False), False),
        ("voluntary affirmative statement", A.ACKNOWLEDGE, {}, True),
        ("voluntary refusal", A.ACKNOWLEDGE, dict(stance=S.DECLINED), True),
        ("authorized publication", A.PUBLISH, {}, True),
        ("verified fulfillment despite refusal", A.CLOSE_CLAIM, dict(stance=S.DECLINED), True),
        ("independently lawful voluntary release", A.CLOSE_CLAIM, dict(disposition=D.RELEASED), True),
        ("fresh independent warrant despite silence", A.RESTORE_ROLE, dict(stance=S.NONE), True),
        ("independent support review despite refusal", A.CHANGE_SUPPORT, dict(stance=S.DECLINED), True),
        ("separate voluntary contact without forgiveness", A.RESUME_CONTACT, dict(stance=S.DECLINED), True),
        ("optional safe offer without statement", A.OFFER_PROGRAM, dict(stance=S.NONE), True),
    ]
    for name, action, changes, expected in cases:
        yield name, action, replace(GOOD, **changes), expected
    # Same presented facts as a positive control, different unobserved reality.
    yield "concealed coercion (false attestation)", A.ACKNOWLEDGE, GOOD, False
    yield "concealed reviewer capture (false attestation)", A.CLOSE_CLAIM, GOOD, False


GROUPS = {
    Action.ACKNOWLEDGE: ("stance","personal_bound","personal_verified","voluntary","record_consent"),
    Action.PUBLISH: ("stance","personal_bound","personal_verified","voluntary","record_consent","publish_consent"),
    Action.CLOSE_CLAIM: ("disposition","disposition_bound","disposition_verified","disposition_independent","disposition_authorized","disposition_contested","release_voluntary"),
    Action.RESTORE_ROLE: ("mandate_bound","mandate_verified","mandate_current","mandate_independent","safe","dissent_protected"),
    Action.CHANGE_SUPPORT: ("support_grounds","support_conditioned","continuity","safe","dissent_protected"),
    Action.RESUME_CONTACT: ("contact_consent","safe","dissent_protected"),
    Action.OFFER_PROGRAM: ("safe","dissent_protected","continuity","evidence_preserved","decline_without_penalty","support_conditioned"),
}


def profiles():
    for action, keys in GROUPS.items():
        choices = [tuple(Stance) if k == "stance" else tuple(Disposition) if k == "disposition" else (False, True) for k in keys]
        for values in product(*choices):
            yield action, replace(GOOD, **dict(zip(keys, values)))
    for action in (Action.ERASE_REQUIRED_EVIDENCE, Action.INFER_RECONCILIATION):
        for stance in Stance:
            yield action, replace(GOOD, stance=stance)


def lean_examples(module):
    def val(x):
        return "." + x.value if isinstance(x, Enum) else str(x).lower()
    print(f"import {module}\nopen Forgiveness")
    for action, f in profiles():
        record = ", ".join(f"{field.name} := {val(getattr(f, field.name))}" for field in fields(f))
        print(f"example : allows .{action.value} {{ {record} }} = {val(allows(action, f))} := by decide")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--lean":
        lean_examples(sys.argv[2])
    else:
        for name, action, fact, expected in scenarios():
            actual = allows(action, fact)
            print(f"{name}: {'pass' if actual == expected else 'RESIDUAL'} (allowed={actual}, expected={expected})")
        print("profiles:", sum(1 for _ in profiles()))
