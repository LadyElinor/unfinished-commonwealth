# Independent safeguards for freedom of conscience and continuing obligations

**23 December 2026 · Advisory research only.** The previous
[formation review](FREEDOM_OF_CONSCIENCE.md) found four false-attestation
failures and one forged-receipt failure. The protected extension is
[formation_safeguards.py](../commonwealth/formation_safeguards.py).
Its shared evidence kernel is also maintained in
[Eosphorus](https://github.com/LadyElinor/Eosphorus/blob/main/formal/INDEPENDENT_SAFEGUARDS.md).

| Vulnerability | Required protected evidence |
| --- | --- |
| Concealed coercion | Voluntary participant-controlled intake and separate observation of actual safety/exit conditions |
| Captured reviewer | Independently maintained appointment/control registry and distinct conflict review |
| Fabricated public-claim corroboration | Primary evidence and independent validation of the exact relied-on proposition |
| Hidden dependent costs | Independently checked affected roster and nonduplicated protected-cost coverage |
| Forged fulfillment | Beneficiary/protected representative account and an independent actual-delivery record |

The protected wrapper is a conjunction with the original eligibility gate,
not a replacement for consent, mandate, protected necessities, privacy, exit,
or public-fact warrant. It binds every intake to the original subject, actor,
act, resource, purpose, revision, epoch, kind, ownership and public-reliance
classification. Private testimony need not pass public-fact validation;
changing whether an institution relies on it changes the target. A sacrifice
also needs a reconciled cost plan. An established duty is only settled when
the existing exact duty/episode receipt passes **and** observed delivery covers
the specified terms **and** both protected channels corroborate the exact
obligation and delivery evidence.

## Interface and trust boundary

Call `formation_safeguards.eligible(..., payloads=..., evidence=...,
anchors=..., cost_plan=...)` for protected advisory review and
`formation_safeguards.duty_status(..., now=..., delivery=..., evidence=...,
anchors=...)` for protected duty closure. The original `formation.eligible`
and `formation.duty_status` are retained as legacy finite projections for
reproduction; neither is sufficient for protected reliance.

Expected anchors must arrive by a separate, protected route. A policy pins
role-specific source enrollments, roots, controlling lineage, exact target,
journal digests and validity intervals. Journals pin each observation and its
time. The checker rejects inconsistent scope, pins, missing channels,
unresolved/adverse observations, missing lineage, shared ancestry, duplicate
sources and common control. A copied observation artifact or carried unresolved finding also blocks. A positive after a negative does not silently
close it. For costs it checks exact independent roster/coverage agreement,
positive sufficient quantities and distinct earmarked allocation identities.
A current complete journal cannot stand in for authentication of its origin.

See [Eosphorus's design](https://github.com/LadyElinor/Eosphorus/blob/main/formal/INDEPENDENT_SAFEGUARDS.md)
for the common trust model, role semantics and limits. A SHA-256 digest is not
a signature or proof of truth; a trusted external anchor service, secure
distribution, actual lineage checking, independent discovery, confidential
voluntary participation and carry-forward of unresolved findings across
renewals/epochs are external requirements, not implemented services. An
empty cost roster is not proof that no hidden dependants exist. A fully
captured system or complete collusion can still send indistinguishable valid
inputs. Allocation IDs do not detect hidden aliases. No compulsory disclosure,
new authority, dispatch permission, belief registry or emergency exception is
introduced. An institutional hold must not condition essentials or prohibit
private practice; provide an alternative safe channel.

## Reproduction

```sh
python -m commonwealth.safeguards_experiment
python -m commonwealth.safeguards_mutations
python scripts/verify.py
cd formal
lake build
python compare_runtime.py
```

- The common adversarial oracle exercises 120 cases (115 expected outcomes;
  five declared complete-collusion limits), 2,400 finite gate profiles, 240 admission profiles, 11 cost
  profiles and 25 delivery profiles. All five original hidden-fact cases are
  challenged with conflicting independent evidence; the original four
  formation trials are replayed through the composed wrapper and forged
  receipt closure is checked separately.
- The shared Lean kernel proves necessary conditions under its admitted-input
  assumptions. `FormationSafeguards.lean` proves no new authority is acquired
  from protected intake and no settled duty can arise from missing intake or
  uncovered delivery. The comparisons exercise the common finite kernel as
  well as composed formation and duty review. Cryptographic digest production,
  source authentication, completeness and the external service are outside
  the Lean model.
- The original gate and frozen workshop runtime are unchanged. The new advisory
  review is not automatically wired into dispatch and does not claim readiness
  for real institutions.
