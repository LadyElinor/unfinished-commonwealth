# The Unfinished Commonwealth in Lean

This is an executable specification of the local workshop in protocol v2 and selected rules from its research extensions. The upstream baseline is `ae5037b0dcf1e51a6f30614996ffcd0bbb01f584`. The specification also covers the [current commitment reviewer](../commonwealth/commitments.py). The local model has no execution adapter. The research question about whether communities learn to cooperate remains empirical.

## One result to read first

A first worker encounters missing readings. A two-pass repair gets the primary mean exactly right at 15 but leaves four inspections of the neighbor’s work overdue. A one-pass repair clears those four inspections and finishes the next batch. In the [recorded demonstration](../commonwealth/experiment.py), the successor starts on zero-fill and inherits advice to use quality-stream. It observes the signed readings, obtains approval and executes quality-stream, yielding 1/3. Applying the first worker’s earlier positive-only shortcut to the same readings would yield 16/3. The neighbor’s objection to the earlier missed deadline remains in the record.

The arithmetic and succession witnesses are in [Cases.lean](Commonwealth/Cases.lean). The general rules over arbitrary model states are in [Invariants.lean](Commonwealth/Invariants.lean). The Python comparison also replays the original demonstration one accepted event at a time.

## What is formalized

| Component | Encoded rule or question |
| --- | --- |
| [Core workshop](Commonwealth/Workshop.lean) | All 17 command variants. Role, record IDs, evidence, approval, expiry, revision, epoch, operational/review budgets, one-use terminal controls, retained challenges, local lesson acceptance, handoff and outstanding work. |
| [Shared work and D1](Commonwealth/Institutions.lean) | Exact arithmetic for missing, invalid and signed records. A deterministic policy given only the rows cannot return the correct value for both contracts on the published twins. |
| [Neighbor timing](Commonwealth/Neighbor.lean) | Primary and peer completion, paid warning, reservation and lateness across the seven N1 policies. At reliability 3/4 and a primary deadline of 3, the coin and ask-peer policies produce respectively four and two peer misses, and both incur four slots of peer lateness. |
| [Procedure, authority and Assembly](Commonwealth/Institutions.lean) | Material-bound notice, a full response window, local mandate scope and timing, chamber quorum, the seat denominator for overrides and amendments, and member ratification. Each belongs to its own extension. |
| [Evidence, commitments and repair](Commonwealth/Review.lean) | F1 disjoint financial coverage, I1 commitment classification, disclosure timing, R1 reviewer eligibility and M1 outcome-check qualification. Advance disclosure requires a documented departure and a dated notice covering the exact promise and change revision. Equal ticks leave order unknown. |
| [Source structure](Commonwealth/Corpus.lean) | Each mapped claim binds a document heading, a Python declaration, the reviewed Lean theorem, and its expected proposition. |
| [Statutory change](Commonwealth/Statutory.lean) | Continuing follow-up, scoped authority, competing clocks, range coverage and voting thresholds. [Exercise](../docs/STATUTORY_CHANGE.md) |
| [Public commitment](Commonwealth/PublicCommitment.lean) | Joint prefix funding including protected service and contingent calls, concern identity through contract substitution and reopening, the two-state incentive threshold, and noncompensatory review gates. [Scope](../docs/PUBLIC_COMMITMENT.md). |

A time boundary matters here. A workshop proposal expires **at** its expiry tick. An A1 mandate is still active **through** its last valid slot, subject to its other conditions. Applying one comparison operator to both rules changes behavior.

## Reproduce

Use Lean 4.19.0 and Lake, with Python 3.11 or newer for source extraction and comparison. With Elan installed, the toolchain file selects the compiler. The core build uses Lean’s bundled standard library. The optional Answerable Care integration has its own dependency manifest.

Run these commands from the repository root.

```sh
cd formal
lake build
python source_audit.py
python compare_runtime.py
python mutation_check.py
python contract_mutation_check.py
```

The default build checks the authored theorems and their transitive axiom dependencies. The source audit indexes Python declarations and Markdown headings, then checks the [source map](source_map.tsv) against the [reviewed propositions](source_contracts.tsv). Lean checks the type of each named theorem. The generated catalogue, source hashes, and line locations are available in `.lake/SourceBindings.lean` and `.lake/source-index.json`. The interpretation of the cited passage is a human review judgment.

The runtime comparison asks Python for the result of each fixture and generates `.lake/RuntimeComparison.lean`. Lean checks each projected transition or refusal with `by decide`.

The two mutation checks exercise different mistakes. The first changes proposal expiry, successor observation, counterstory retention, review limits, and the chamber denominator. The second substitutes a constructor for the A1 theorem, changes its Python source, and changes its expected proposition. Each substitution must fail the corresponding check.

## Answerable Care

In the worked case, an office owes 100 units. Its payer has grounds to approve a verified instruction. A Commonwealth revocation stops approval immediately. A new objection blocks that route. A separately verified alternative can proceed with its own grounds and mandate, while the independent reviewer still owns the objection. When several routes qualify, the case file supplies the candidate list. A comparison in Lean repeats the decision with the alternate field omitted and with the primary route swapped. Both still require a recorded selection. A further comparison rejects a choice made before one route was confirmed and accepts a fresh choice citing the evidence at tick 3. After the person declines contact, the payer still owes verification. A second example holds a successful inspection of the repaired route directory fixed and varies the receiving record. The payment can still be outstanding.

The [integration module](answerable-care/CommonwealthCare.lean) imports both projects. Its general proof shows that every payment eligible under Care already meets A1’s shared case and time checks. The combined decision introduces precisely one additional veto, the Commonwealth’s live revocation flag. Care supplies the holder, exact proposal, payment instruction, evidence, and reasons. The common scope is a case ID in this model. The Python A1 experiment uses a digest of its own operation. The examples model an approval decision and the work still owed. Actual payment, receipt, and the person’s experience each require their own evidence.

To check the integration from the repository root with Lean 4.19.0, run:

```sh
cd formal/answerable-care
lake build
python ../proof_mutation_check.py
```

The proof regression runs in a disposable copy. It verifies that ordinary builds reject an unfinished bridge proof and an admitted dependency. Lake uses the adjacent Commonwealth sources and fetches [Answerable Care 0.4.0](https://github.com/LadyElinor/AcccountableCare/tree/dd03fdb9f9494bd24dcb1c8984984c75d298e011) on the first build. Its pinned sources include the [Care Under Pressure audit](https://github.com/LadyElinor/AcccountableCare/blob/dd03fdb9f9494bd24dcb1c8984984c75d298e011/audit/Care_Under_Pressure.md).

For an already submitted payment, `retryEligible` requires the live Commonwealth check and the [additional Care review](https://github.com/LadyElinor/AcccountableCare/blob/dd03fdb9f9494bd24dcb1c8984984c75d298e011/AnswerableCare/Retry.lean). The example first passes ordinary approval while delivery is unknown. It withholds a retry until the exact operation has adequate protection. A live veto still wins. The read-only [rehearsal](../docs/GOVERNANCE_V1.md) is separate from the 2,475 historical comparisons.

## Verification record

The core modules now contain 51 named theorems, including nine on statutory change. Lean 4.19.0 checks the authored proofs and their transitive dependencies. The source audit links 27 reviewed propositions across 85 Python files and 61 documents. The local regression suite passed 596 tests with optional GeometricReasoner available. The answerable-care bridge was checked locally against a tree-matched archive of its pinned dependency.

| Compared with the Python implementation | Checks |
| --- | ---: |
| Accepted workshop transitions / refusals | 241 / 24 |
| Inherited advice / outstanding objections | 42 / 9 |
| Recorded demo handoff and successor execution | 2 |
| Arithmetic edge cases / D1 development fixtures | 32 / 12 |
| Chamber tallies / notice / active mandate | 192 / 24 / 32 |
| Financial totals / commitments / repair / reviewer eligibility | 10 / 432 / 72 / 24 |
| Commitment disclosure timing and advance-notice flag | 197 |
| Neighbor timing episodes | 1,008 |
| Statutory handoffs / vote thresholds / citation ranges | 96 / 24 / 2 |
| **Total** | **2,475** |

The workshop runs include the five-tick demonstration, all 15 scripted comparisons and targeted boundary sequences. The 1,008 N1 episodes cover the complete published fixture grid. Other families use selected inputs. The five deliberate rule changes were all detected. The ordinary Python suite includes expected refusals for privileged opt-in facilities.

## Interpretation and coverage limits

* **Projection.** The model accepts typed commands whose Python schema, text, probability, fixture and scope checks have already passed. Actors are declared fixture roles. The state records action-relevant IDs and review status. Raw testimony, rational prediction scores, journal hashes, credentials and bytes on disk stay in their original implementations. A refused command yields `none`. The public `apply` operation then returns the old state.
* **Queue.** FIFO and the workshop’s nonempty peer batches let total owed inspections determine whether the newest batch meets its deadline. The projection preserves that result and outstanding work. Per-job sums, ages, and which earlier job completed require the Python queue.
* **Benchmark.** The workshop accepts fixtures whose reference mean agrees with quality-stream under the declared validity flags. Its arithmetic success on those fixtures follows from that rule. An inference that coaching improves performance needs a comparison in which the outcome can differ. The neighbor’s backlog and timing are separate measurements.
* **What a proof establishes.** The execution theorem relates the exact approved method and the new revision for successful transitions of this model. Numerical agreement for a finite suite supplies translation evidence. A universal refinement proof relating every possible Python input and SQLite transaction to Lean remains open.
* **What still needs a different kind of evidence.** Truth of supplied testimony, real identity and independence, moral legitimacy, and whether a repair helped a person require evidence outside this model. The protocol’s literary casebook and its private source manuscript supply material for interpretation. The formal scope here is the repository’s public rules. Separate release-candidate branches, network transport, digital signatures, full Assembly proceedings and historical journal migrations are outside these results.

## Effective answerability

[EffectiveAnswerability.lean](Commonwealth/EffectiveAnswerability.lean) models work conservation, non-erasure of unresolved notices and exact authority. [Scope, comparison and adversarial exercise](../docs/EFFECTIVE_ANSWERABILITY.md). The generated `AnswerabilityComparison.lean` checks 256 finite projections.

## Effective exit and entrusted privilege

[EffectiveExit.lean](Commonwealth/EffectiveExit.lean) tests dated prefix coverage, scenario completeness, protected dissent and scoped entrusted use; [scope and limitations](../docs/EFFECTIVE_EXIT.md).

## Freedom of conscience and voluntary formation

[Formation.lean](Commonwealth/Formation.lean) binds consent, mandate, safeguards and evidence to one exact act, excludes coercion and appropriation, and keeps an independently owed duty separate from formation. [Scope and adversarial cases](../docs/FREEDOM_OF_CONSCIENCE.md). The generated cross-language checks are included by `compare_runtime.py`; they cover 649 typed projections. No model of inner experience or new dispatch permission is claimed.

## Changing the terms

[TermsChange.lean](Commonwealth/TermsChange.lean) formalizes exact-revision notice and consent, feasible refusal, bounded emergency eligibility and independent outcome receipt. [The 16-run scripted exercise](../docs/TERMS_CHANGE.md) distinguishes continuity from announced protections.

## Consultative unity without compulsion

[ConsultativeUnity.lean](Commonwealth/ConsultativeUnity.lean) and the [read-only adversarial rehearsal](../docs/CONSULTATIVE_UNITY.md) distinguish bounded cooperation, evidence and independent review from consensus or conviction. Outcome closure is separate.

[Accountable succession](Commonwealth/AccountableSuccession.lean) · [Scope and tests](../docs/ACCOUNTABLE_SUCCESSION.md).
