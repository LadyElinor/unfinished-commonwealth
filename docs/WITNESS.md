# The missing shift

The caretaker files a message about pressure on a pupil. Her Friday shift disappears. A clerk says the pupil had already agreed. Three questions now have different owners. Can the school rely on the answer? Is the caretaker safe and paid? What explains the rota change?

This is a synthetic exercise for [outside evidence](HEARING.md). [The implementation](../commonwealth/witness.py) supplements the existing hearing. It issues no sanctions, credentials or judgments of motive.

## Procedure for a rehearsal

1. Give a person who is turned away a second place to record the attempt without first obtaining an office receipt. Offer phone, paper and a trusted advocate. Agree a safe contact method, including no contact. Provide an opaque reference the person can check. Let them avoid a public register, their manager and a compelled confrontation. Avoid collecting details that would identify them through timing or role.
2. Separate the original evidence, the contact key and the public account. Keep the minimum necessary private record under independently controlled custody, with restricted, logged access and a retention and deletion plan. Preserve corrections as linked entries during review. Reconcile refusals, missing items and changed references with the outside record before action. A missing entry triggers preservation and safe inquiry. It does not establish deliberate suppression.
3. Use a safeguarding officer outside management, custody and the merits review. Offer immediate protection against threats, lost pay, exclusion, exposure or changes in duties. Arrange paid alternatives the witness accepts. Never make silence, continued testimony, transfer or withdrawal a price of protection. Do not automatically contact an employer or reveal who filed. If the deadline for preventing harm is near, protect first.
4. Compare similar periods of work, including customary opportunities absent from formal contracts. Check alternative explanations such as a building closure. Give the affected worker and anyone facing an adverse finding a way to correct the account safely. A failed allegation, a retraction or a decision against the witness leaves independent safety obligations intact.
5. Check actual delivery, for example a credited payment and a usable shift, rather than a promise to repair. Continue checking through later rosters by safe agreement, including after the inquiry closes. Record new incidents separately. Transfer unfinished work and original deadlines to successors. A late repair can help today while leaving the original missed deadline visible.

## Running the exercise

Run `python -m commonwealth.witness` and `python -m unittest discover -s tests -p 'test_witness.py'`. The finite table spans eight flags and 256 combinations. Eighteen permit reliance. [Lean](../formal/Commonwealth/Witness.lean) checks the Boolean decisions. The normal runtime comparison generates examples for all 256 rows. The integration tests exercise the records that supply those decisions.

* Use signals on comparable windows. Open a separate Incident for each signal or direct concern, including one from a former witness. No measured loss is required. The caller supplies those incidents to the ledger. An incident is a prompt to check welfare, never proof of retaliation.
* Use advance to check an exact, ordered, append-only prefix within the same scope. Keep prior incidents even when records are restored. A new scope needs a separately verified handoff. Before resealing a reconciled ledger, its independent custodian must record every previously discovered gap and carry the original deadlines. Never replace protected history with the office’s current list.
* Call evaluate with fresh records and independent remedies. The baseline is hearing.examine. Protection can remain due when that hearing has already refused clearance. A false may_rely blocks this proposed use alone. A false protect means no further immediate measure indicated by these inputs. It says nothing about whether harm occurred.
* verified records the first independently confirmed safety tick. restored and reviewed describe current verified repair and review, not promises at that tick. A safety tick equal to the due tick is timely. Status is unknown for malformed incidents or an unreconciled gap without an established miss. The projection preserves this uncertainty outside the Boolean table.

## Limits to test in the field

The advisory model assumes honest external custody, complete incident transfer, clocks, control ancestry, confidentiality and delivery evidence. It cannot detect off-record threats or erasure of every trace. Compare a quiet week with one in which both custodians suppressed the report. They produce identical inputs. A receipt held outside both chains may change that result. Establish whether a person could actually keep and use one safely before relying on the design. This repository supplies no live reporting service, surveillance, durable record store or physical protection.

[Can the next person safely speak?](CHILLING.md) examines risks to others after individual repair.
