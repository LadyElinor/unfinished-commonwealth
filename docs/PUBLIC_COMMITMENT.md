# Who receives the benefit and who carries the risk?

*Public-commitment review supplement, 22 December 2026. Proposed
deliberation procedure and offline synthetic rehearsal, not a new
mandate, expenditure authorization or execution adapter.*

A county must keep a crossing open while considering a new bridge.
A builder can offer a less costly contract if the county guarantees
a portion of its downside. An earlier utility objection remains
unresolved. The person who relies on the crossing asks what will
happen if the builder cannot complete the work.

The [decision supplement](DECISION_AUTHORITY_AND_REVIEW.md) already
assigns the judgments; the [joint-resource review](JOINT_REALIZABILITY.md)
requires one feasible common witness; the [governance exercise](GOVERNANCE_V1.md)
preserves withdrawn premises and continuing duties. Apply those duties
also to contingent commitments, stages and contracts. The following
review adds a bounded arithmetic and evidence exercise:

    python -m commonwealth.public_commitment

## Readiness at the point of exposure

Name the workfront, stage, exact revision, proposed act, last useful
decision time and independently checked roster of prerequisites,
including dependencies of any enabling package. Evidence must be
available and valid for the question at the commitment cutoff:
forecast land purchase is not present access, a different utility
agreement is not the selected interface, and a later receipt does not
supply earlier knowledge. A milestone or aggregate percentage cannot
replace actual readiness. Distinguish supported negative findings,
unresolved findings and conflicting records. An empty or incomplete
roster cannot certify readiness.

Financial exposure may begin before machinery moves. Genuinely
separable design or enabling work may proceed on its own lawful warrant;
do not demand closure of unrelated downstream conditions, but verify
shared dependencies, compensation obligations, limits and stopping
conditions. Review may not obstruct an already-authorized emergency
stop or separately warranted protection of affected people.

## Joint funding and protected service

Specify each dated legally usable receipt and each incremental
obligation by cutoff on a common basis. Distinguish ordinary project
costs, payments triggered under the specified scenario (guarantees,
termination or other contingencies), and obligations for protected
services and fallback capacity. Use the same cutoffs and disjoint
obligations in each scenario. Do not count a promised future allocation
as presently usable cash or count an obligation twice under different
names. Include financing and debt costs in their periods when applicable.

In the fictional example zero opening cash and eight receipts at each
of two cutoffs meet five ordinary and three protected units due each
time. A separate scenario calls a four-unit guarantee at the first
cutoff. If receipts are eight and twelve, the balance is minus four
then zero; if twelve and eight, both cutoffs are covered. Total receipts
and obligations are identical in the two call scenarios. The first
does not fund every duty in time even though its final balance is zero.
Never silently drop the protected service to make the project fit.

The strongest objection is that financing, lawful priority changes,
contract renegotiation or shared protection may create a better
alternative. Compare the adjusted schedule and its burdens, do not
assume that all commitments must retain their initial timing. The
review cannot itself prioritize actual creditors, establish default,
or infer the complete scenario universe. A supplied scenario that
fails requires renewed review, not an automatic conclusion that a
different project is authorized.

## The concern follows the obligation

Assign each material objection a stable identifier, an epoch, an
owner, a documented opening time and the last useful response time.
Changing a contract number, task order, subcontract, office or funding
route does not establish a resolution. Retain the issue across the
revision until the qualified dispositions
for that issue and epoch contain a positive disposition and no negative
disposition. A negative alone (or no determinate qualified observation)
leaves it unresolved; a positive and a negative leave it in conflict.
Duplicates and order do not change the result. Reopening advances the
epoch and resets the opening time, so old dispositions do not settle
the new question. An unavailable later receipt cannot alter an earlier
as-of review, but a later eligible negative can reopen the *review
finding* from settled to conflict without advancing the issue epoch.
A new epoch is an explicit reopening, not an automatic consequence
of chronological disagreement. When the useful time passes, record lost opportunity, outstanding duty,
fallback and who still must answer. A verified disposition of an
objection is not by itself evidence that every injured party has
received relief. Follow the remedy separately.

## Who is insured against what?

Record privately received upside, downside retained, contingent public
exposure, premiums, recovery terms, actual receipts and ultimate
incidence. A transfer to a vulnerable person differs from protecting
an investor from a voluntarily chosen risk. The objective is to keep
necessary functions available, not reflexively to preserve incumbent
ownership. Compare no intervention, orderly transfer or reorganization,
direct relief, bounded guarantees and temporary liquidity on a matched
basis. Identify lawful priorities, authority, recovery and exit; an
emergency must retain its own warrant.

For two equally weighted states and a risk-neutral actor, let the
safer action yield eight in both states, the riskier twenty or minus
ten. A ten-unit transfer in the adverse state reverses the ranking;
an appropriate differentiated fee can remove this specific reversal.
The same good-state receipt cannot disclose the contingent promise.
The model reports the strict reversal even after an independent terms
review is supplied; it is a question for judgment rather than an
automatic finding of wrongdoing or a prohibition on insurance.

A common premium can leave the modeled ranking unchanged while
affecting participation. Different risks, values of continuity,
administrative costs, time, risk aversion or unequal probabilities may
change the conclusion. A guarantee may be justified where public
control or protection of innocent parties makes it preferable. Gross
cash disbursed is not ultimate fiscal loss, and gains on a private
balance sheet are not a measure of net social benefit.

## Reproduction, integration boundaries and next evidence

The [Python review](../commonwealth/public_commitment.py) reports distinct
blockers and findings rather than a compensatory score. It requires
explicit complete prerequisite, scenario and material-objection
rosters; complete is a supplied independent assessment, not proved by
the program. Exact workfront, revision and condition bind receipts
within an inclusive start and exclusive expiry window. Conflicting
qualified findings stay explicit. Cash balances are exact only while
all supplied amounts remain known; a prior verified shortfall survives
later unknown amounts. Concern disposition cannot be supplied by a
wrong epoch, future, pre-opening or nonindependent record. The
incentive exercise assumes a comparable basis, but does not reconcile
its invented private payoff figures to real public cash schedules.
Nothing identifies whether a review is substantively sound simply
because its existence is supplied. Review must verify those records,
obtain lawful authority and recheck live execution boundaries.
Every result explicitly has execution false. Neither a clear review
nor a failed one grants, withdraws or transfers any real authority.

The [unit tests](../tests/test_public_commitment.py) include 54
three-condition/roster combinations, 256 small joint two-cutoff
cash schedules, cutoff boundaries, wrong revision, inconsistent
evidence, incomplete rosters, stale concerns and incentive controls.
The [Lean specification](../formal/Commonwealth/PublicCommitment.lean)
preserves the historical funding, contract and incentive proofs. Its
list-level disposition classifier now has three outcomes. A single
positive record is only a candidate; closure requires positive evidence
and absence of qualified negative evidence in the supplied roster.
The source audit binds the conflict-preservation theorem to this
section and the Python `outstanding` implementation. The classifier
is invariant under equal membership (thus permutations and duplicates);
ineligible and missing dispositions are inert. An explicitly reopened
epoch cannot be settled by old-epoch records. Contradictions prevent
the noncompensatory advisory gate from clearing.

The runtime comparison retains its 256 complete cash schedules,
64 single-resolution cases and 121 payoff/fee examples. It additionally
checks 1,670 roster/cutoff examples: ordered pairs, repeated records,
empty rosters, triples, both polarities of excluded records, missing
observations, later evidence and reopened epochs. It compares status,
pending duty and (when outstanding) lateness. Python tests also exercise
the full review screen and non-authorizing result.

Refinement limits: these checks quantify over supplied Lean lists and
numeric identifiers or compare finite examples; they do not prove
Python constructors, roster completeness, owner identity/assignment,
authenticated independent verification, reliable availability times or
a persistent revision history. Lean's reopen helper assumes a valid new
opening/deadline; Python rejects malformed/future concerns and duplicate
issue identities in the current roster. The formal deadline is not an
expiry: later qualified dispositions remain relevant. A deliberate
adjudication that sets evidence aside, changes its authority or resolves
an actual conflict needs separate provenance and a justified epoch
transition; neither implementation infers that from record order.
Readiness, funding, actual relief and lawful authorization remain
separate. No whole-program refinement proof is claimed.

### Related specifications (source review)

- [Eosphorus DispositionHistory](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/formal/DispositionHistory.lean)
  separates procedural closure from standing merits and keeps historical
  findings. Its support/reject actions stipulate an authoritative event
  order, not independent simultaneous evidence; a list-level conflict
  gate belongs upstream of any promotion to a standing finding.
  [StageReadiness](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/formal/StageReadiness.lean)
  tests scope and availability of individual receipts but receives
  already assessed conditions. A qualified conflict reducer is warranted
  at that input boundary, without treating old evidence as current.
  [Continuity](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/formal/Continuity.lean)
  already separates ownership transfer from actual delivery; a favorable
  disposition must not be treated as delivery.
- [Answerable Care SafetyDisposition](https://github.com/LadyElinor/AcccountableCare/blob/c341dc9dbf2f6f008d1637664255b75fab64a889/AnswerableCare/SafetyDisposition.lean)
  qualifies one optional disposition by notice, checkpoint, independent
  reviewers, time, authority and nonretaliation. Extending its boundary
  to multiple live positive and adverse dispositions is warranted before
  a caller can select a favorable disposition; an adverse verdict is
  not the same as a failed authentication check. Care's
  [CareUnderPressure](https://github.com/LadyElinor/AcccountableCare/blob/c341dc9dbf2f6f008d1637664255b75fab64a889/AnswerableCare/CareUnderPressure.lean)
  already retains conflicting equally dated authoritative challenge
  rulings using the ledger, and requires new selection for verified
  alternatives. Its explicitly adjudicated, most-recent-ruling semantics
  must not be replaced wholesale with Commonwealth's same-epoch
  observational rule. The Commonwealth/Care bridge should retain both
  independent screens and never substitute a contract or route change
  for delivery.

These are scope comparisons against the named revisions, not findings
of operational failure or modifications to the other repositories.

Source basis: Eosphorus at revision
[`da6868855d26e04f5efe686832aff603b03cf88e`](https://github.com/LadyElinor/Eosphorus/commit/da6868855d26e04f5efe686832aff603b03cf88e),
[RAIL-002](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/integration/notes/RAIL-002.md),
[LOSS-001](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/integration/notes/LOSS-001.md),
[stage readiness](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/formal/STAGE_READINESS.md),
and [matched public works accounts](https://github.com/LadyElinor/Eosphorus/blob/da6868855d26e04f5efe686832aff603b03cf88e/formal/PUBLIC_WORKS_REVIEW.md).
Those notes preserve the selected California audit and later corrective
records, GAO's final TARP accounting, statutory design for orderly
liquidation and limitations on factual inference. This implementation
does not claim a fresh independent historical examination, or that a
particular investment, subsidy or contract is justified or unlawful.

Next: ask an independently identified adopting institution and a
qualified reviewer to supply a real, suitably redacted stage dossier
with linked obligations and scenario assumptions. Test missing
dependencies, alternative guarantees, the fiscal stress path, lawful
continuity measures, conflict resolution and proof of relief reaching
people. Until then the **bounded synthetic review only** is warranted.
