# A semiotic constitution for public provision

1. The name does not exhaust the being.
2. The description does not exhaust the event.
3. The price does not exhaust the worth.
4. The measure does not exhaust the good.
5. The proof does not establish its own premises.
6. The promise does not fulfill the obligation.
7. The record does not repair the injury.
8. **The origin of desire.** The expression of a preference does not establish the freedom of its formation.
9. **The independence of confirmation.** A system cannot establish its necessity solely through dependencies it has helped create.
10. **The preservation of becoming.** Every person should retain meaningful opportunities to discover, develop and revise the purposes of their own life.

## A school crossing

A blue cross on a map means there is a crossing. A school promises an accessible journey before the bell. The register shows both children attended. One child lost an hour on the road. A punctual arrival can still leave that loss to address.

Keep a separate account for each affected person, occasion, outcome and due time. The custodian binds that scope to a unique key and supplies the latest revision. Keep identifiers private. A single household, class or service total cannot settle each member's outcome.

| Decision | Who answers | Evidence and limit |
|---|---|---|
| Plan tomorrow's journey | School transport lead before the next departure | Confirm a usable route with the family or a chosen representative. Fund a temporary alternative while access is disputed. |
| Establish receipt | Reviewer outside the provider's control after the trip | Match an actual arrival to the right child, day and deadline. Preserve contrary observations and shared origins. |
| Account for the detour | Case owner before the next review | Record time, cost, lost access and remedies separately. Never offset one child's loss with another's gain. |
| Reopen a finding | Independent reviewer on a material challenge | Advance the revision, notify those relying on the decision safely and verify restoration. A child can decline to testify. |

## Evidence boundary

Use [owed](commonwealth/semiotic_constitution.py) as a workshop check over [scoped receipt](commonwealth/scoped_receipt.py) and [outcome review](OUTCOME_REVIEW.md). Supply the whole review including objections, then classify the evidence by what it establishes for this duty. A transaction can be receipt of a promised payment and only a price record for a promised journey. Never turn unknown harm into a clearance. Keep the case open when review is incomplete.

The [Lean model](formal/Commonwealth/SemioticConstitution.lean) assumes the key binds scope. The Python check also compares private subject, event, outcome and provenance fields. Both trust the custodian's classification, verification and completeness. Mislabeling paper as verified receipt can defeat them. Neither authenticates testimony or changes the live journal. A formal proof of the rule supplies no evidence that the school followed it.

Run python -m unittest discover -s tests -p 'test_semiotic_constitution.py' from the repository root.

## Material revision and consent

The [terms-change rehearsal](docs/TERMS_CHANGE.md) extends this constitution: a notice is not consent, an export is not usable migration, an emergency announcement is not unbounded authority, and a promise of deletion is not independently verified remedy.

## Articles VIII–X · Review before renewal

A family prefers the eight o’clock bus. The operator cites a thousand trips since the earlier route closed. Before renewing exclusive provision, the transport lead must separate three questions. Keep the child's journey funded throughout review. The family can decline the inquiry, keep its preference and seek a correction without losing service.

### VIII · The origin of desire

Before asking for a decision, the lead discloses how the timetable, costs and defaults changed. Give the family time to reflect and a safe way to refuse without penalty. Record what they say in their own terms. These safeguards support a finding about the circumstances of choice. They cannot establish an inner state or supply consent.

### IX · The independence of confirmation

Before renewal, a reviewer independent of the operator checks actual safe, timely arrival by the current route. Define the required outcome, relevant alternatives and comparison period in advance. Restore the alternatives on fair terms, including accessibility and cost. Check them without compelling the child to take a risk. Record whether each fails to deliver the required outcome. One equally effective route defeats the claim of necessity within that comparison. An untried route leaves the claim open. Neither result cancels the duty to provide transport.

### X · The preservation of becoming

Before timetables close, the lead checks whether the child has protected time, a usable way to try a different activity and a safe way back. Let the child decide whether to try, stay or return. If an early rehearsal is out of reach, arrange the ride and check again with the family. A place on the orchestra list alone settles none of this.

### Review record

The custodian binds the scope key to the person, decision, outcome, period and comparison set. Supply the current revision independently of the provider. Reopen on a material change or objection. Preserve contrary accounts and assign the lead a review before the next affected journey. Unknown facts receive no positive attestation. Mark a review uncontested only after a safe opportunity to answer and resolution of outstanding objections.

[Python](commonwealth/semiotic_constitution.py) and [Lean](formal/Commonwealth/SemioticConstitution.lean) check the three sets of conditions separately. A failed check withholds support for that inference alone. A pass gives no authority to compel a choice, withdraw help or close an existing duty. Reviewers remain responsible for the truth and independence of the evidence.

Run `python -m unittest discover -s tests -p 'test_preference_formation.py'` for exhaustive Boolean cases and malformed or replayed submissions.

### XI · Reflective accountability

The bus arrived at 8:10. The register says “on time” because the bell rings at 8:30. Rehearsal began at eight. Checking the register again will give the same answer. The transport lead must ask which deadline the school used and who was left out of the comparison.

For every use of a record to justify a decision, the responsible lead must preserve three things separately. Keep the observation and its source, the method and its omissions, and the inference made for this person and purpose. Give the family a safe way to contest any of the three, including the choice of measure. Preserve their account and keep the journey funded.

Before reliance, an independent reviewer checks the method against the actual outcome and sets the next review no later than the next affected decision. A material change to the purpose, method, evidence or circumstances, or an objection, advances the custodian’s revision immediately. Keep the objection open until resolved. At expiry or on challenge, withhold reliance and arrange review before the next journey. Trace earlier uses, amend the decisions that depended on the mistake, and verify any repair with the family. Keep the original record and its correction together.

Use `reliance` for a consequential use of an VIII–X finding. The earlier `supported` check answers only the underlying evidence question. Match the review to that question, scope and revision. The custodian supplies current identifiers and time independently, in the same units as the review. The interval includes its start and excludes its end. Missing attestations fail closed. A verified correction check includes a documented finding that no correction was needed when applicable.

The advisory model assumes truthful attestations, an independent clock and fresh revisions. It cannot enforce those conditions or deliver transport. No review clears the separate `owed` test. A failed check calls for reconsideration while provision continues.

Run `python -m unittest discover -s tests -p 'test_preference_formation.py'` to exercise the review window, evidence combinations and replay attacks.
