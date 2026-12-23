"""Advisory boundary for institution-directed voluntary formation.

No authorization, beliefs database, emergency override, or inference about
consciousness. Evidence flags are supplied attestations, not authentication.
"""
from dataclasses import dataclass, fields


def _nat(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected a natural-number identifier or tick")


def _flag(value):
    if value is not None and type(value) is not bool:
        raise ValueError("expected true, false or unknown (None)")


def _checked(value):
    return value is True


@dataclass(frozen=True)
class Scope:
    subject: int
    actor: int
    act: int
    resource: int
    purpose: int
    revision: int
    epoch: int

    def __post_init__(self):
        for f in fields(self):
            _nat(getattr(self, f.name))


@dataclass(frozen=True)
class Bound:
    scope: Scope
    issued: int
    expires: int
    checked: bool | None
    live: bool | None

    def __post_init__(self):
        if type(self.scope) is not Scope:
            raise ValueError("expected exact scope")
        _nat(self.issued)
        _nat(self.expires)
        for v in (self.checked, self.live):
            _flag(v)


@dataclass(frozen=True)
class Consent:
    binding: Bound
    informed: bool | None
    voluntary: bool | None

    def __post_init__(self):
        if type(self.binding) is not Bound:
            raise ValueError("expected consent binding")
        _flag(self.informed)
        _flag(self.voluntary)


@dataclass(frozen=True)
class Mandate:
    binding: Bound
    independent_basis: bool | None
    legitimate: bool | None

    def __post_init__(self):
        if type(self.binding) is not Bound:
            raise ValueError("expected mandate binding")
        _flag(self.independent_basis)
        _flag(self.legitimate)


@dataclass(frozen=True)
class Safeguards:
    binding: Bound
    conscience_free: bool | None
    unconditioned_essentials: bool | None
    effective_exit: bool | None
    protected_dissent: bool | None
    privacy: bool | None
    harm_floor_met: bool | None

    def __post_init__(self):
        if type(self.binding) is not Bound:
            raise ValueError("expected safeguards binding")
        for f in fields(self)[1:]:
            _flag(getattr(self, f.name))


@dataclass(frozen=True)
class ClaimReview:
    binding: Bound
    relevant: bool | None
    independently_supported: bool | None

    def __post_init__(self):
        if type(self.binding) is not Bound:
            raise ValueError("expected claim binding")
        _flag(self.relevant)
        _flag(self.independently_supported)


@dataclass(frozen=True)
class Proposal:
    scope: Scope
    now: int
    kind: str  # practice or sacrifice; no emergency or compulsory action here
    public_reliance: bool | None
    resource_owner: int
    protected_duties_preserved: bool | None

    def __post_init__(self):
        if type(self.scope) is not Scope or type(self.kind) is not str or self.kind not in ("practice", "sacrifice"):
            raise ValueError("unknown formation scope or kind")
        _nat(self.now)
        _nat(self.resource_owner)
        _flag(self.public_reliance)
        _flag(self.protected_duties_preserved)


def bound_ok(p: Proposal, b: Bound):
    return (p.scope == b.scope and b.issued <= p.now < b.expires
            and _checked(b.checked) and _checked(b.live))


def blockers(p: Proposal, consent: Consent | None, mandate: Mandate | None,
             safeguards: Safeguards | None, claim: ClaimReview | None):
    """Report separate necessary conditions, not a score or dispatch warrant."""
    if type(p) is not Proposal or any(
        v is not None and type(v) is not cls for v, cls in (
            (consent, Consent), (mandate, Mandate), (safeguards, Safeguards),
            (claim, ClaimReview))
    ):
        raise ValueError("malformed review")
    missing = []
    if not (consent is not None and bound_ok(p, consent.binding)
            and _checked(consent.informed) and _checked(consent.voluntary)):
        missing.append("consent")
    if not (mandate is not None and bound_ok(p, mandate.binding)
            and _checked(mandate.independent_basis) and _checked(mandate.legitimate)):
        missing.append("mandate")
    if (safeguards is None or not bound_ok(p, safeguards.binding)
            or not all(_checked(getattr(safeguards, f.name)) for f in fields(safeguards)[1:])):
        missing.append("safeguards")
    if not (p.public_reliance is False or (p.public_reliance is True
            and claim is not None and bound_ok(p, claim.binding)
            and _checked(claim.relevant) and _checked(claim.independently_supported))):
        missing.append("public_claim")
    if p.kind == "sacrifice" and not (p.resource_owner == p.scope.subject
                                      and _checked(p.protected_duties_preserved)):
        missing.append("sacrifice")
    return tuple(missing)


def eligible(p, consent, mandate, safeguards, claim):
    return not blockers(p, consent, mandate, safeguards, claim)


@dataclass(frozen=True)
class Duty:
    duty: int
    debtor: int
    beneficiary: int
    episode: int
    established: bool | None

    def __post_init__(self):
        for v in (self.duty, self.debtor, self.beneficiary, self.episode):
            _nat(v)
        _flag(self.established)

    @property
    def key(self):
        return self.duty, self.debtor, self.beneficiary, self.episode


@dataclass(frozen=True)
class Receipt:
    duty: int
    debtor: int
    beneficiary: int
    episode: int
    fulfilled: bool | None
    independently_verified: bool | None

    def __post_init__(self):
        for v in (self.duty, self.debtor, self.beneficiary, self.episode):
            _nat(v)
        _flag(self.fulfilled)
        _flag(self.independently_verified)

    @property
    def key(self):
        return self.duty, self.debtor, self.beneficiary, self.episode


def duty_status(duty: Duty, receipt: Receipt | None):
    """Separate from formation: decline, exit, revocation and assent aren't receipts."""
    if type(duty) is not Duty or (receipt is not None and type(receipt) is not Receipt):
        raise ValueError("malformed duty review")
    if duty.established is None:
        return "unresolved"
    if duty.established is False:
        return "not_established"
    if (receipt is not None and duty.key == receipt.key and
            _checked(receipt.fulfilled) and _checked(receipt.independently_verified)):
        return "settled"
    return "open"
