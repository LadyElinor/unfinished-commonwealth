# Accountable succession and replay

January 1, 2027 · bounded research model

The ethical premise is explicit. An office whose power can affect a person owes
them an answerable account of unfinished service and a genuine opportunity to
contest consequential errors. A change of owner does not extinguish that duty.
These are adopted obligations. The proofs establish properties of procedures
under those obligations.

## Contract

A stable key is (realm, matter, operation). It identifies a specific promised
effect. Two genuinely different operations must have different keys and all
sessions and offices relating to the same effect must use the same key. The
intent, responsible office, remedy identifier, deadline and ordered objection
manifest travel with that key. Each objection has a canonical occurrence ID,
origin and disposition label. These labels and their binding to exact content
must come from the trusted source, including objections absent from the
recipient's summary. An empty manifest asserts completeness, which this model
cannot establish from silence.

A transfer requires exact scope, sender, tenure, recipient, intent, remedy,
deadline, complete manifest and qualified acceptance. A failed transfer leaves
the sender answerable. A valid transfer increments tenure even when a later
transfer returns to the original office. No transfer changes the consumed
reservation or delivery phase. Late or deficient service remains reviewable.

Admission checks the existing final gate, exact grant, owner, tenure, policy,
current authorization generation, independently supplied current view, time,
a nonzero responsible-office and remedy identifier, and unspent operation. One accepted start moves to unknown before any contact.
There is no automatic retry even after a fence. Evidence is independently
verified, scoped to immutable intent and attempt one. Repair needs the exact
remedy and exclusion of the original delivery. Conflicting late delivery after
a purported fence or repair returns to dispute. A deadline alone cannot close
the obligation. Original policy identity and grant inputs are journal events.
Replay does not regenerate instructions or perform effects. The model records
policy and intent identities and the supplied final-gate verdict. It does not
archive the full policy text or re-evaluate a policy generator. The IDs must
bind to immutable resolved content outside this model.

Commit the complete ordered audit manifest before selection. The accepted
commitment must be independently authenticated and earlier than the sample.
The model compares exact content identifiers and does not supply trusted time,
randomness or append-only storage.

## Verification

AccountableSuccession.lean uses the existing DurableDelivery.observe phase
transition. Eosphorus’s companion bridge adds a product check with its existing
Book II Continuity and Succession service model and final gate. Neither
replaces the existing gate. The bridge uses the exact revision as its intent
label and requires the existing objection ID list to match the richer manifest.
The Commonwealth delivery comparison now reuses the same phase transition in its Python reference. Neither reference path controls the production transport.

Theorems establish immutable commitments over replay, complete handoff,
retirement across arbitrary later succession, stale-view refusal, no dispatch
from a spent state, replay concatenation and precommitted audit evidence.
The replay key is the full immutable state. Its successor preservation proof
uses full structural equality. No smaller representation is certified.
The adverse A-B-A example falsifies a key that keeps only owner and obligations.

Run from the repository root:

    python accountable_succession_compare.py
    python -m unittest discover -s tests -p test_accountable_succession.py -v

The Commonwealth CI formal job compiles 1,651 finite Python/Lean comparisons (578
dispatch, 384 handoff, 578 evidence, 96 audit, 8 revocation, 7 replay).
The comparison exercises all six delivery phases, fresh/stale views, wrong
policy and scope, changed manifests and bindings, time bounds, independent
verification and repair identity. The explicit unit tests provide independent
expected outcomes, including a feasible action and unresolved duty.
The four read-only ablations compare process-local snapshots, shared ledger,
shared verified delivery, and the complete contract. Six adverse outcomes are
possible in the deliberately weak first control, five, four and zero in the
remaining controls respectively. They are constructed scenarios, not empirical
failure rates. Enumeration of the audit example gives 210/495 escaping panels
for one fixed omission pair and 495/495 for five disjoint alternatives.

## Boundaries and further work

All starts are modeled as serialized ledger commits. This is a specification
and reference rehearsal. It does not prove a real ledger is durable across
crashes, that authentication is sound, or that a provider honors a fence.
An authority watermark read from a stale copy of the whole ledger is unsafe.
Acquire the watermark and consume the operation in one authoritative
transaction or an equivalent fenced protocol. External effects after the
commit remain uncertain until evidence. A late contradictory effect reopens a
dispute. An unqueryable provider leaves the duty open. For real service, the
office must be staffed, answerable, and equipped to repair. The progress check
is overdue-open reporting, not a proof that someone ultimately provides care.
A material change to a promised effect, a correction of manifest content, and
multi-issuer revocation need explicit, separately reviewed migration contracts.
Production clearance remains withheld.

## Research sources

- [HistBound](https://arxiv.org/abs/2612.45906), December 29 preprint:
  authorization scope must be independent of worker/session. External
  completeness, identity and linearizability assumptions remain essential.
- [Stateright-TL](https://arxiv.org/abs/2612.47874), December 30 preprint:
  use a successor audit to falsify incomplete state abstractions.
- [ProtoGuard](https://arxiv.org/abs/2612.48936), December 30 manuscript:
  typed message order and scope do not establish truthful evidence.
- [Grant Once, Revoke Everywhere](https://arxiv.org/abs/2612.44375), December 28:
  freshness of the consulted authority state is critical.
- [The Cost of Late Choice](https://arxiv.org/abs/2612.46244), December 29:
  settle evidence identity before inspection selection.
- [Sapien v2](https://arxiv.org/abs/2610.00797v2), December 30:
  retain resolved policy identity and bindings in historical replay.

The paper claims are supporting context. None is a proof of this implementation,
and conference acceptance and external artifact reproduction vary by source.
