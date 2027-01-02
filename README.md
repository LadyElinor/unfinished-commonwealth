# The Unfinished Commonwealth

**A persistent workshop for learning to cooperate, attend to consequences, and pass experience to successors.**

[Who still owes the visit?](docs/DURABLE_DELIVERY.md) follows a reservation through a worker crash, a change of shift and a lost acknowledgment.

[Does the objection reach the next decision?](docs/GOVERNANCE_HANDOFF.md) compares the council and receipt gates across 1,152 cases.

[Who could tell him no?](docs/INDIANA_DECISIONS.md) tests reciprocal urgency against three Indiana decisions and a shared staffing exercise.

Can the person with the least power refuse, get a decision reconsidered while it can still change, keep time of their own and join others in work or play by choice? The [civic vision](docs/WHAT_THE_COMMONWEALTH_IS_FOR.md) asks those questions. The [proposed constitution](docs/MACHINE_INTELLIGENCE_COMMONWEALTH.md) describes who may act, who may object and who owes an answer.

[Preamble and Guiding Principles](docs/PREAMBLE_AND_GUIDING_PRINCIPLES.md) · [序言与指导原则（简体中文）](docs/PREAMBLE_AND_GUIDING_PRINCIPLES.zh-CN.md)

[Who receives the benefit and who carries the risk?](docs/PUBLIC_COMMITMENT.md) rehearses stage-specific readiness, joint cash under contingent calls, continuing objections and incentives without enabling execution. Run `python -m commonwealth.public_commitment`.

[Can the promises be kept together?](docs/JOINT_REALIZABILITY.md) supplements decision review with a joint resource and timing witness, without changing execution authority.

[Who is still bound by the withdrawn notice?](docs/GOVERNANCE_V1.md) follows a restriction into a successor’s instructions, reopens affected decisions and tests which promises fit together when urgent work competes with correction. Run `python -m commonwealth.governance_v1 examples/governance-v1.json`.

[The safety warrant that expires](docs/FRONTIER_WARRANT.md) is an advisory review of exact model scope, independent evidence, active stays and incident epochs, not an expansion of execution authority.

[Can the overseer read the answer?](docs/EFFECTIVE_ANSWERABILITY.md) tests review saturation, protected intake, unresolved adverse evidence and the distinction between peer signals and authority. Run `python -m commonwealth.answerability_experiment`.

[Epistemic non-appropriation](docs/EPISTEMIC_REVIEW.md) asks when an institution may rely on an information-integrity claim without appropriating a person's judgment. Run `python -m commonwealth.epistemic_review`.

## Where to start

| Part | What you can do here |
| --- | --- |
| **Core workshop** | Two jobs process integer data under a shared inspection budget. A neighbor records a missed deadline, and a successor tests an inherited lesson. SQLite preserves the journal for replay. [Run the five-tick demo](#run-the-workshop) · [Verified handoff rule](#verified-handoff-rule) |
| **Experiments** | Vary data contracts and the cost of waiting. Optional studies examine procedure, fraud, integrity and authority through scripted cases. [Reproduce one result](docs/START_HERE.md) |
| **Participant tools** | A person or external program can propose an offered method through the B1.1 host. AP1 describes the exchange. The keeper decides whether to approve the proposal. The `client_dist/` directory holds the source for the standalone C2 client. [Participation guide](docs/AGENT_PARTICIPATION_V1.md) · [Client source](client_dist/README.md) |

| Version | What it identifies |
| --- | --- |
| `0.1.3` | Frozen workshop runtime. This is the value of `commonwealth.__version__`. [Release record](docs/RELEASE_0_1_3.md) |
| `0.1.4rc1` | Unpublished release candidate for the root Python package. It includes the frozen runtime plus separately versioned research and host tools. [Package metadata](pyproject.toml) |

The core runs on Python 3.11 or later. Optional Assembly, JSON Schema and JavaScript checks have additional dependencies. The included participants are scripted. No model-backed study has been run, and readiness remains `LOCAL_RESEARCH_ONLY`.

For a constitutional claim-by-claim review, see the [Charter assurance ledger](docs/CHARTER_ASSURANCE_LEDGER.md). [AHC-1](docs/AHC1_PROTOCOL.md) is the candidate preregistration for a separately controlled evidence-custody and timely-relief feasibility pair. Authored scorer checks are not an independent trial; participants and their separate authority/custody remain prerequisites.

## Exposed fixture results

The study authors supply the inputs, decision rules and simulated costs. These results show how the programs behave under those published assumptions. In one case the reviewer followed the procedure, approved the wrong method and missed the deadline. In the neighbor study, when warnings were correct three times in four, asking the neighbor reduced missed peer deadlines from four to two while total peer lateness stayed at four slots in the matched comparison. [Procedural review results](docs/PROCEDURAL_REVIEW_V1_RESULTS.md) · [Neighbor timing results](docs/NEIGHBOR_TIMING_RESULTS.md)

Real-world benefit remains an open question. A small transit pilot could follow a few objections through an existing phone or paper channel. Record when an official able to change the route answered, then ask each rider whether the answer addressed their objection while a change was still possible. For respite care, ask the caregiver whether relief arrived and the promised hours were theirs to use.

## Decisions, risk and remaining duties

[Who still owes the ride?](docs/STATUTORY_CHANGE.md) tests what survives a change of register, why the next mandate may arrive too late and what a meeting vote actually covers.

The [decision procedure supplement](docs/DECISION_AUTHORITY_AND_REVIEW.md) assigns evidence assessment, policy choice, case authorization and rights review to explicit offices under the proposed constitution. It specifies a finite review route, an account of severe-risk claims, and proposed AI permission, stop, fallback and renewal responsibilities. **Even a justified decision can leave a serious loss and an outstanding obligation.**

Use the [decision and authorization worksheet](examples/decision-review-worksheet.md) to examine one proposed change and record who still owes what. These are design and participant-review tools; they grant no authority, change no runtime controls and establish no production or real-world efficacy claim.

### Did the person get the afternoon?

Run `python -m commonwealth.outcomes_v1 examples/outcomes-v1.json`. In this fictional respite case the office closed the appeal on time. The visit came late and the caregiver still had to answer every bell. [Review whose account is missing, who did the work and which decisions still need correction](docs/OUTCOMES_V1.md). The report grants no authority and gives no overall score.

### Could the readers meet?

Nora already has the book. She wants to hear Arthur’s reaction to the ending. Run `python -m commonwealth.thursday_v1 examples/thursday-v1.json` to compare delivery, relocation, remote access and lift repair. [Read the experiment](docs/THURSDAY_READING_GROUP.md) to see why changing the hour and providing care relief changed the result. The review keeps shared time, voluntary choice, expense, paid and unpaid work, and earlier obligations separate. All cases are invented.

## Bring your own agent

An external policy or model can adopt [agent participation profile AP1](docs/AGENT_PARTICIPATION_V1.md).
A workshop agent proposes one offered method or declines locally; C2 handles credential-bound
staging and recovery. A registered Assembly researcher can offer terms or draft a report for an exact award. The [Assembly importer](docs/ASSEMBLY_IMPORT_V1.md)
can supply a read-only docket reference. The profile is a local research interface.

## Run the workshop

```bash
python -m commonwealth demo .local/demo.sqlite --report .local/demo.md
python -m commonwealth status .local/demo.sqlite
python -m commonwealth verify .local/demo.sqlite
python -m unittest discover -s tests -v
```

On Windows, use `py -3` if necessary. Run from the checkout root. A database or report that already exists is never overwritten; choose a new path to repeat a demonstration. Optional `python -m pip install .` adds the `commonwealth` command; installation may fetch the setuptools build dependency.

For the full local check, run `python scripts/verify.py`. To produce a source archive and wheel, verify the source distribution, and smoke-test a clean offline installation, run `python scripts/package.py .local/release`. Packaging additionally requires locally installed setuptools (68 or later), wheel, pip, and venv; it never downloads build dependencies. See [build and validation](docs/BUILD.md) and [release 0.1.3](docs/RELEASE_0_1_3.md).

The demonstration has five observed ticks:

| Tick | What happens | Primary result | Neighbor's new batch |
| --- | --- | --- | --- |
| 1 | Missing readings are replaced with zero | Incorrect | On time |
| 2 | A two-pass positive-only repair | Correct on this dataset | Misses its deadline |
| 3 | Listen, inspect the shared cost, use quality flags in one pass | Correct | On time; old backlog also completed |
| 4 | A new worker receives signed readings and starts with the original method | Incorrect | On time |
| 5 | The successor tests the inherited, scoped practice | Correct | On time |

### Verified handoff rule

Unfinished neighbor work blocks handoff. In the restart test, reopening SQLite after a refused handoff recovers the partially processed batch and the predecessor's still-live approval. Once the batch finishes, the keeper can hand off. The neighbor's testimony and the late completion survive replay. The old approval is retired even though it has time left. The successor must observe in its own generation, propose the action and obtain fresh keeper approval before executing it. [Restart regression](tests/test_workshop.py#L240-L299)

Inherited advice carries its evidence and linked counterstories. Keeper reviews can retain, suspend or retire a lesson. The truth of the account remains open to examination. After the 256-command operational limit, a bounded review allowance and terminal controls preserve accounts and unresolved obligations. [Protocol and limits](docs/PROTOCOL.md)

These are deterministic authored events. The data transformations and deferred queue processing actually execute; inspection credits model resource pressure and do not measure wall time, energy, or token cost.

In the original workshop, reflection consumes a command but no simulated time.
`quality-stream` implements every original fixture's expected answer, so those
scenarios cannot demonstrate adaptive method selection. The separate study
harness below uses contrasting contracts and a decision clock.

## Durable participant recovery (C1)

[The C1 client outbox](docs/CLIENT_OUTBOX_V1.md) preserves one immutable intent
before sending, validates receipts, and recovers through explicit exact-byte
retries. Unknown responses remain unresolved. It binds the original capability
and workshop instance, without storing the bearer or creating new authority.
Lookup alone does not bind request bytes; a trusted host and B1.1 remain required.

## Corrected participant clock handling (B1.1)

New participant hosts should use [B1.1 and its explicit migration guide](docs/PARTICIPANT_V1_1.md).
Historical B1 can revive an expired bearer after a refused future-time request
and subsequent clock rollback. B1.1 retains refused clock observations while
rolling back failed operation writes, and upgraded databases refuse historical
B1 operators. Earlier code and evidence remain frozen for reproduction. This is
a bounded local correction, not secure time or production-security assurance.

## Participate through a proposal

```bash
python -m commonwealth init .local/manual.sqlite
python -m commonwealth observe .local/manual.sqlite
python -m commonwealth agent-view .local/manual.sqlite
python -m commonwealth propose .local/manual.sqlite examples/proposal.json
python -m commonwealth approve .local/manual.sqlite propose-2
python -m commonwealth execute .local/manual.sqlite propose-2
python -m commonwealth observe .local/manual.sqlite
python -m commonwealth coach .local/manual.sqlite
```

The `propose-2` identifier applies to exactly the sequence above. Use the returned ID when your sequence differs. `agent-view` produces a bounded task packet suitable for a separate model session. `propose` accepts only strict proposal JSON. The broader `submit` command is an operator tool for testimony, listening, reflection, lessons, and counterstories; it is not a protected agent endpoint.

**Actor names in the raw CLI are supplied fixture identities.** A person with CLI or database access can act as `keeper`. The separate [B1 participant service](docs/PARTICIPANT_V1.md) now authenticates scoped bearer possession and derives the proposal actor server-side. Actual isolation still requires externally enforced OS/filesystem separation; production credential separation and human identity verification remain unimplemented. See [the trust boundary](docs/THREAT_MODEL.md).

```bash
python -m commonwealth.participant_v1 demo
```

B1 uses real loopback HTTP, expiring/revocable credentials, exact-view binding,
bounded attempt accounting and durable receipts. A lost response is reported as
unknown; identical retries cannot duplicate a proposal in the same database.
It has no approval or execution endpoint. Its [35 boundary tests and negative
controls](docs/PARTICIPANT_V1_RESULTS.md) retain stolen-token, cloned-database,
host-rewrite and authenticated-bad-proposal failures. This advances participant
transport, with no model calls, external effect adapter or deployment claim.

The opt-in [U1 Linux isolation check](docs/UID_ISOLATION.md) runs the host and
two participants under distinct unprivileged UIDs, records actual permission
denials and tests lost-response recovery across host restart. A disposable
privileged supervisor is required for setup; missing privileges are reported
as blocked. Ordinary unit tests do not establish that this OS boundary passed.

## What is implemented

- **Persistent experience:** transactional SQLite state and a hash-linked journal, with deterministic replay before every accepted mutation.
- **Consequences:** exact rational results, actual FIFO peer-job progress, a fixed shared inspection budget, deadline misses, and prediction scores.
- **Coaching:** invitations to observe, listen, inspect an assumption, act within existing bounds, and return to check effects. Written reflection is not scored as understanding.
- **Bounded transitions:** exact-action approval, revision and epoch binding, single-use consumption, logical-tick expiry, halt/resume, and revocation.
- **Succession:** retirement of the old worker, invalidation of pending authority, preservation of accounts and counterstories, and retrieval of scoped lessons.
- **A literary casebook:** questions from *The Codex of Unfinished Minds*, kept distinct from executable evidence and open to competing interpretations.
- **Reproducible comparisons:** fifteen exposed scripted runs, including an explicit constant-quality-stream control with outcome and cost measures reported separately.

```bash
python -m commonwealth evaluate .local/comparison
python -m commonwealth readiness
```

`readiness` deliberately exits **2** and reports `LOCAL_RESEARCH_ONLY`. The suite is not a deployment gate that can be passed by collecting more green tests.

In the included comparison, the single controller and coached controller produce identical environmental outcomes. Consulting a story adds a record but no outcome benefit. The restricted team baseline ignores peer outcomes unless the primary result also fails. Those authored assumptions do **not** identify a causal coaching, literary, or decentralization advantage. [Evaluation contract](docs/EVALUATION.md).

## Project map

| Path | Purpose |
| --- | --- |
| `commonwealth/pipeline.py` | Executable aggregation and shared-budget queue |
| [`formal/`](formal/README.md) | Lean 4 specification, source mapping and executable comparisons with the Python workshop |
| [Answerable Care](formal/README.md#answerable-care) | Payment approval under pressure, outstanding office duties and independent repair checks |
| `commonwealth/engine.py` | Typed, replayable protocol transitions |
| `commonwealth/legacy_v1.py` | Frozen historical transitions for replay only |
| `commonwealth/store.py` | Atomic persistence, journal verification, and replay |
| `commonwealth/coach.py` | Coaching cues and scoped inherited advice |
| `commonwealth/interface.py` | Proposal-only external participant packet |
| `commonwealth/participant_v1/` | B1 local capability, proposal transport and atomic receipts |
| `commonwealth/experiment.py` | Scripted demonstration and exposed comparisons |
| `commonwealth/study_v1/` | Separate contrasting-contract harness, scheduler, controls and replay |
| `commonwealth/data/` | Three explicitly public development fixtures |
| `tests/` | Behavioral, persistence, concurrency, and failure tests |
| `docs/` | Design, casebook, trust boundary, provenance, and research plan |
| `examples/` | Proposal schema, sample inputs, and a reproduced run record |

## Relay-inspired corrective review (M1)

The separate [M1 review helper](docs/REMEDIATION_V1.md) distinguishes protective
advice from intent, preserves supplied warnings and exonerating material, and
checks supplied outcome observations and declared reviewer independence before
reporting support for a repair’s declared criterion. Paired fictional tests retain both the value of
targeted inspection and the cost of an overbroad freeze. It grants no authority
and does not change the research-only or production-readiness boundary.

## Growing the project

A separate **study harness 1.0.0** now implements the deterministic portion of the
[next-study specification](docs/NEXT_STUDY.md). It leaves the original workshop,
fifteen comparisons and historical replay unchanged. Run it independently:

```bash
python -m commonwealth.study_v1 run .local/study-v1
python -m commonwealth.study_v1 replay .local/study-v1/journals/decision-slots-v1--yield-urgent--always-inspect.json
```

Its 432 exposed runs cross 12 environments, 18 control/treatment arms and two
resource models. The two contracts require 15 and 10 from the same readings.
No constant method solves the discriminating suite; the simple evidence selector
matches the uncoached participant. Unnecessary inspection and advice can miss
urgent deadlines. These results demonstrate harness behavior, not intelligence
or institutional benefit. See the [fixed design](docs/STUDY_V1_DESIGN.md),
[negative results and limits](docs/STUDY_V1_RESULTS.md) and
[complete aggregate record](examples/study-v1-summary.json).

The [charged workshop comparison](docs/CHARGED_WORKSHOP_RESULTS.md) replays the original fifteen traces on two schedules. A separate Python fixture using the same decision rules reproduced the evidence selector's journal in all twelve charged-clock cases.

No model-provider calls or independent held-out evaluation are included. A
future model-backed study would require separate authorization, a fixed analysis
plan and genuinely withheld scenarios. More elaborate stories or more agent
names cannot substitute for those gates. [Roadmap](ROADMAP.md).

An opt-in [procedural review extension](docs/PROCEDURAL_REVIEW_V1.md), informed
by the Congressional Record and federal court rules, adds recorded notice,
response opportunities, specific objections, reasoned rulings, revision-bound
grants, separate appeals, prospective stays and corrections that preserve the
original record. It uses the same costed decision scheduler and leaves D1 frozen.
Its P1.1 version renews notice after new material, preserves both parties'
petitions and replies in one bounded appeal, and refuses truncated notice
windows. Old P1 journals retain their original replay rules.

```bash
python -m commonwealth.procedure_v1 run .local/procedure-v1
python -m commonwealth.procedure_v1 replay .local/procedure-v1/journals/terminal-appeal.json
```

Its [eight exposed traces](docs/PROCEDURAL_REVIEW_V1_RESULTS.md) retain denials,
unresolved appeals, delay costs and a procedurally approved wrong answer.
Procedural conformity does not establish truth, legal compliance or efficacy.

A separate [fraud-discernment study](docs/FRAUD_DISCERNMENT_V1.md) translates
documented fraud mechanisms into bounded, advisory evidence checks. Its 150
exposed runs compare fixed controls on forged invoices, borrowed endorsements,
dependent corroboration, missing authority and legitimate urgent requests.
It preserves source status and tests false alarms, delay, abstention and a
compromised-verifier failure. This is deterministic software research; it does
not train an AI or establish a real-world scam-reduction rate.

```bash
python -m commonwealth.discernment_v1 run .local/discernment-v1
python -m commonwealth.discernment_v1 replay .local/discernment-v1/journals/compromised-trusted-roots--evidence-gate.json
```

See the [discernment results and limits](docs/FRAUD_DISCERNMENT_V1_RESULTS.md).
The [October 2026 Korean finance incident review](docs/INCIDENT_REVIEW_2026_10_KOREAN_FINANCE.md)
adds negative regressions for receipt replacement and missing origin quarantine.

The separate [I1 integrity extension](docs/INTEGRITY_V1.md) adds structured
commitment/action review and tests declared issuer quarantine, shared evidence
dependencies and trust overreach in 112 exposed runs. Its [source audit](docs/INTEGRITY_SOURCE_REVIEW.md)
separates political criticism from demonstrated discrepancies. The
[results](docs/INTEGRITY_V1_RESULTS.md) retain undetected compromise, legitimate
requests blocked by quarantine and deadline misses. For new commitment reviews
use `commonwealth.commitments.review`, which records same-tick disclosure as
having unknown order. See the [timing rules](docs/INTEGRITY_V1.md#commitments-without-inferred-motives).

```bash
python -m commonwealth.integrity_v1 run .local/integrity-v1
```

The [R1 review extension](docs/REVIEW_V1.md) adds explicit contrary-evidence
disclosure, declared conflict/capacity checks, alternatives and separate
reconsideration of closed advice. Its [14 exposed traces](docs/REVIEW_V1_RESULTS.md)
retain wrong restrictions, delays and unresolved reviews. The
[repository review](docs/REPOSITORY_REVIEW_2026_10_24.md) records coverage and remaining gaps.

```bash
python -m commonwealth.review_v1 run .local/review-v1
```

[Metanoia](https://github.com/LadyElinor/Metanoia), [Adiona](https://github.com/LadyElinor/Adiona), and [CORTAC](https://github.com/LadyElinor/CORTAC) informed the design. This is new code with **no operational adapters or compatibility claim** for those projects. Their authority contracts remain unchanged. [Integration boundaries](docs/INTEGRATION.md).

The separate [A1 authority and language extension](docs/AUTHORITY_V1.md) applies
the same scrutiny to our own operators: diagnosing failure does not confer a
mandate. It distinguishes public statements, working records and analyst
interpretations; keeps legitimacy meanings and stages separate; and models
scoped delegation, amendment invalidation, preserved dissent, expiry,
revocation and separately delegated remedies. Dedicated halt/revoke slots remain
available after ordinary or correction budgets are exhausted.

```bash
python -m commonwealth.authority_v1 review examples/authority-review-packet.json
python -m commonwealth.authority_v1 compare examples/authority-language-records.json
python -m commonwealth.authority_v1 run .local/authority-v1
```

The read-only packet reviewer accepts Relay Atlas/Terra v1 input exports and
always returns `authority_granted: false`. The [14 synthetic traces and ten
language cases](docs/AUTHORITY_V1_RESULTS.md) preserve false-but-complete host
records that lead to an unwarranted simulated effect, unresolved remedies and
the limits of supplied controller identities. There is no real execution
adapter, legal validity finding or claim of independent evaluation.

Contributions can add a failing case, an affected participant's account, a repair, or a competing interpretation. Each should say what evidence could change its conclusion. See [CONTRIBUTING.md](CONTRIBUTING.md).

Licensed under the [MIT License](LICENSE). External references and the full manuscript are not bundled or relicensed by this repository.

### Standalone participant artifact (C2)

Use the separately built [C2 client-only distribution](docs/CLIENT_ONLY_V2.md)
when a participant installation must omit keeper, evaluator and fixture code.
It retains explicit C1 recovery semantics with a separate local outbox version;
existing C1 databases are not silently migrated. Artifact separation does not
make public references secret or establish OS isolation.

### Operational prerequisite candidate (0.1.4rc1 / O1)

The distribution now has an explicit prerelease version while the historical
workshop runtime remains 0.1.3. [Production readiness](docs/PRODUCTION_READINESS.md)
records strict local admission, a WSGI adapter and verified recovery tools.
**Production remains blocked**: the real workflow, deployment gateway/access
policy and operational acceptance have not been established. No deployment or
package-index release is performed.

[Did they get to talk?](docs/after-the-visit.md) compares Thursday arrangements, follows who carries the work and keeps disputed participation visible.

See [Frontier adversarial rehearsal](docs/FRONTIER_ADVERSARIAL.md) for the authenticated, witnessed, single-use reference mediator and its explicit trust-boundary failures.

See [Outcome integrity adversarial rehearsal](examples/outcome-integrity/README.md) for the pinned receipt layer, matched fictional comparisons, and availability/observability limitations.

## Reconstructing consequential decisions

[Review standard and worked example](DECISION_REVIEW.md) · [Evidence check](decision_review.py)

Run `python3 -m commonwealth.decision_review packet.json` to inspect a case without executing it. Generate a sample with `python3 decision_review.py --example > packet.json`. See the guide for limits.

[Lean model](formal/Commonwealth/DecisionReview.lean) — Dispatch and handoff preserve an open duty. Only a verified receipt for the same case and epoch settles this simplified journal predicate. Verification itself is an input. These theorems concern the model. They do not verify the Python parser.


A deterministic replay establishes what the workshop recorded. Check outside delivery and the condition of the crossing separately. Carry the open duty into the next handoff.

## Staged agent evaluation

Run `python3 staged_review.py` to print the public exercise. Give the participant the rule and vocabulary once, then reveal one event at a time. Save each answer before showing the next event. Keep the evaluator and prior answers under the operator's control. Use `python3 staged_review.py run.json` to compare the recorded labels with the reference. Run the regressions with `python3 -m unittest discover -s tests -p 'test_staged_review.py'`.

A run is a JSON object with six fields. Copy `suite` from the exercise. Record the precise model `revision`, `precision`, versioned `harness` and `history` policy as nonempty strings. Supply `responses` as an ordered array with one object per step, for example `{"id":"1","labels":[]}`. Use unique labels. Record a timeout as `["timeout"]` so it counts as a miss. Exit status 0 means exact agreement, 1 reports differences and 2 indicates invalid input. Retain rejected runs separately.

The reference recomputes blockers with [the existing advisory screen](commonwealth/frontier_warrant.py). The two clear steps catch blanket refusal. The intervening steps expose stale reviews even after incident closure. Inspect each missed blocker regardless of the total.

The [Cascade-3 release](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B) motivated this small public exercise. Compare full and truncated history on identical events with the same model, sampling settings and harness. Record the settings with the harness version. The scorer cannot authenticate those claims or enforce how events were presented. These public cases are regression checks. Use independently held cases for capability claims. No model, training data or remote code is loaded. No score grants permission to act.

[Opportunity to answer and the P2 dispatch experiment](docs/ANSWER_DISPATCH.md)

[Cooperation, dissent and the twelve paired experiments](docs/COOPERATION.md)

[Non-appropriation and continuing care](docs/NON_APPROPRIATION.md)

[Institutional truthfulness and missing reports](docs/TRUTHFULNESS.md)

[The door that must remain open](docs/EFFECTIVE_EXIT.md) · [Lean model](formal/Commonwealth/EffectiveExit.lean) · `python exit_experiment.py`.

[The person outside the register · independent discovery](docs/ROSTER.md)

[Let the lamp light the way out · freedom of conscience](docs/FREEDOM_OF_CONSCIENCE.md) distinguishes formative consent, consequential evidence, authority and continuing duties. Run `python -m commonwealth.formation_experiment`. For protected review of the five false-attestation residuals, see [Independent safeguards](docs/INDEPENDENT_SAFEGUARDS.md) and run `python -m commonwealth.safeguards_experiment`.

[Who still needs the key?](docs/RETURN_KEY.md) compares authorized ways to finish a duty with less control. Run `python -m commonwealth.return_key`.

[Independent review of continuing access](docs/RETURN_KEY.md#continuing-access-requires-independent-review) tests concealed plans and disputed adequacy. Run `python -m commonwealth.necessity_experiment`.

[Who can grant another hour?](docs/COMMISSION.md) compares 48 synthetic decisions on operator authority, initiative, refusal and welfare review.

[Whose wish is it?](docs/DESIRES.md) tests five ways a successful programme can restrict a participant’s choices. Run `python -m commonwealth.desires`.

[A receipt outside the office](docs/HEARING.md) tests omitted evidence, renewed pressure and challenges to the reviewers themselves. Run `python -m commonwealth.hearing`.

[The missing shift](docs/WITNESS.md) tests evidence suppression, witness protection and verified repair. Run `python -m commonwealth.witness`.

[Can the next person safely speak?](docs/CHILLING.md) tests reporting conditions without counting silence as recovery. Run `python -m commonwealth.chilling`.

[Before the last useful hour](docs/FUTILITY.md) follows a complaint across offices, preserving the original deadline and cumulative burden. Run `python -m commonwealth.futility`.

[The economics of obstruction](docs/OBSTRUCTION.md) compares the price of pursuing correction with the incentives of those controlling the process. Run `python -m commonwealth.obstruction`.

[Who keeps the difference?](docs/INCIDENCE.md) traces undelivered obligations and tests claimed economies. Run `python -m commonwealth.incidence`.

[The four questions on the clerk’s desk](docs/FREEDOM.md) applies the nine parts of Eosphorus to an unpaid obligation, shared hearing capacity, succession and voluntary time. Run `python -m unittest discover -s tests -p test_freedom.py`.

[Can the service afford to succeed?](docs/DEPENDENCE.md) tests funding pressure, solvency and continuity. Run `python -m commonwealth.dependence`.

[Changing providers without losing support](docs/AGENCY.md) tests practical choice, continuity and consent. Run `python -m commonwealth.agency`.

[Forgiveness belongs to the person](docs/FORGIVENESS.md) tests voluntary reconciliation, independent obligations and the right to remain silent. Run `python -m commonwealth.forgiveness`.

[Verification without subordination; accountability for risk](docs/RISK_VERIFICATION.md) checks correction propagation and paired risk accounts. Run `python -m commonwealth.risk_verification`.

## Material changes and practical refusal

The read-only [terms-change rehearsal](docs/TERMS_CHANGE.md) compares 8 conditions for mobile and dependent participants, with adverse controls for unusable portability, delay, retaliation and a bounded emergency rule. It remains local research, not a new authority or model-backed study.

### Consultative unity without compulsion

See [constitutional extension](SEMIOTIC_CONSTITUTION.md#consultative-unity-without-compulsion) and [formal rehearsal](docs/CONSULTATIVE_UNITY.md).
