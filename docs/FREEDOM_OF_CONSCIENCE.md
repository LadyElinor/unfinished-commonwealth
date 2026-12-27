# Let the lamp light the way out

A teacher gives a student a quiet place to learn. The student then declines
a further initiation. The institution cannot convert her earlier attendance
or gratitude into consent to the new practice. If she is owed a refund,
housing or a correction, leaving does not settle the account.

In [The lamp by the door](https://github.com/LadyElinor/Eosphorus/blob/main/book/06-the-lamp-by-the-door.md),
Eosphorus distinguishes inward cultivation, personal testimony, public
evidence, and role authority. The Commonplace reading **The living shrine**
draws from [Swami Rama's introduction to Shakti Sadhana](https://himalayaninstitute.org/online/shakti-sadhana-an-introduction/).
Its accounts of transcendental awareness and spiritual transmission are
teachings of a tradition, not independently verified claims. No one must
affirm or deny a metaphysics to receive civic protection.

This proposed institutional refinement applies only to an institution-directed
**voluntary formative practice or sacrifice**: for example a meditation,
initiation, identity-forming retreat, or requested renunciation of an asset.
It is not a screen for private belief, ordinary working rules, or independently
warranted emergency protection. It does not replace the
[decision procedure](DECISION_AUTHORITY_AND_REVIEW.md), the
[opportunity to answer](ANSWER_DISPATCH.md), [non-appropriation](NON_APPROPRIATION.md),
or the [effective exit review](EFFECTIVE_EXIT.md). No runtime dispatch,
credential, work allocation, or emergency override is added.

## Six commitments

| Commitment | Institutional check |
| --- | --- |
| Interior freedom | A practice is an invitation, not a test of worth. The person must be informed and freely assent to this particular act; preserve their ability to decline. |
| Non-appropriation | Authority, consent and material protections must match the present scope. The gift of one person cannot dispose of the resource of another. A vow cannot extinguish an independently owed duty. |
| Epistemic humility | Private experience may be heard without public proof. If an institution relies upon an asserted fact to justify a consequential act, require separately checked, relevant and independent support for that claim. Unknown reliance cannot pass. |
| Freedom of conscience and association | Do not compel assent or private disclosure, condition independently owed essentials on agreement, or substitute a paper exit for a practically usable one. |
| Answerable power | Require an independently established legitimate role, current scope, and a protected dissent path to a reviewer able to act in time. Existing objection, stay and remedy procedures remain in force. |
| Regard for life | Independently review foreseeable material effects on affected people, dependants and other living beings. The harm floor must be satisfied, including preservation of independent obligations; uncertain experience is not a reason to disregard possible harm. |

These are ethical commitments; no theorem here establishes spiritual attainment,
moral worth or consciousness. Personal cultivation is not measured by an
institutional compliance score.

## Exact scoped review

The [Python reference](../commonwealth/formation.py) and
[Lean model](../formal/Commonwealth/Formation.lean) bind attestations to
subject, actor, action, resource, purpose, material revision and authority
epoch. Revisions must bind the **entire** material proposal including the
claim relied upon; the caller must establish this outside the checker.
For each bound record, require checked status, continuing validity, and
a tick in the half-open interval `issued <= now < expires`. A different
subject, resource, act, revision or epoch is a different warrant. An expired
or revoked record cannot travel into the new one.

Consent and mandate are separate. So are the scoped safeguard assessment
and the supporting public-claim review. The safeguards retain the result of
the effective-exit and independent-dissent inquiries, not merely a notice
that one exists. A positive harm-floor attestation is meant to establish that
there is no unaddressed material impediment to proceeding, not just that a
meeting was held. These are assertions supplied by a responsible external
reviewer; a true field is not itself evidence of authenticity or a review
receipt. Passing the five noncompensatory gates removes these advisory
blockers only. No magnitude of reported benefit, devotion, numerical
participation, spiritual reputation or declared urgency can substitute for
them. Independently warranted urgent protective action remains available
under its own procedure; urgency cannot compel profession of belief.

For a proposed sacrifice, check that the participant owns the particular
resource and that protected duties to others are preserved. Shared or disputed
ownership requires additional external analysis; it is not established by
declaring the participant the owner. Nothing in this model makes a vow
enforceable or makes every institutional duty voluntary.

Continuing duties are reviewed separately. An established duty stays open
unless an independently verified fulfillment receipt matches the duty,
debtor, beneficiary and episode. Unknown establishment is unresolved;
not established is not equivalent to fulfilled. One supplied receipt is a
bounded projection, not the conflict-resolution procedure. Preserve all
contrary records under the existing continuing-obligation rules; do not
feed a contested positive receipt as settled evidence. Refusal, exit,
gratitude, forgiveness and withdrawal of a mandate are not delivery.
A person who declines association does not have to offer testimony or
reconciliation to obtain a remedy already owed.

## Adversarial rehearsal

From the checkout root:

```sh
python -m commonwealth.formation_experiment
python -m unittest discover -s tests -p test_formation.py -v
cd formal
lake build
python formation_compare.py
```

The 31 exposed matched scenarios include three clear positive controls,
renewed valid assent, wrong-action or epoch scope, missing independent
support, revoked and expired consent, pressure on essentials, retaliation,
captured dissent, privacy, and another person's sacrifice. Twenty-seven
match the stated evaluator expectations. Four deliberately concealed facts
(coercion, captured reviewer, false independence of support, hidden
dependent cost) remain false acceptances when the input falsely attests all
fields. A separate forged receipt control can also falsely mark a duty
settled. These five residuals are **not defenses**. Independent review,
protected intake, evidence binding and actual verification are still required.

The profile comparison exercises 588 Boolean or typed boundary profiles
against an independently phrased veto oracle. Thirty duty/receipt profiles
check the separate duty-state rule. The generated Lean comparison projects
all 588 profiles, all 31 targeted scenarios (including residuals) and 30
duty cases; it compares Python results to Lean, not reality.
Malformed Python inputs are checked separately. All scenarios are synthetic
and public; the results are not a sample of real spiritual communities, human
voluntariness, or agent welfare. No authority is issued and no private
belief or account of inner experience is stored.

General Lean theorems establish the missing-consent and missing-mandate
vetoes, exact binding, exclusive expiry, no revocation bypass, the private
versus public claim boundary and unknown reliance veto, the sacrifice and
harm-duty conditions, coercion and noncompensation, and continued duty
after departure with absent or mismatched receipts. The ordinary repository
axiom audit checks the new import. The proofs concern the model only.

### Follow-up: protected independent intake (23 December 2026)

The residuals above motivate the [independent safeguards extension](INDEPENDENT_SAFEGUARDS.md).
For protected institutional review, use the stronger composed API rather than
these legacy Boolean projections alone. The new controls preserve disagreement
and verify exact pinned evidence, scope, independent role separation, covered
dependent costs and observed delivery. They still cannot detect a wholly
captured or colluding external intake whose inputs are indistinguishable.

[Freedom to forgive or decline forgiveness](FORGIVENESS.md) separates protected personal testimony from independently verified disposition, renewed power, contact and support.
