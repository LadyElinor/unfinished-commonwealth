# Charter assurance ledger — first review

Baseline reviewed: `a2af1273ae00131fddd0086c551ff2353efb4fb1` (main, after PR #48). This is an assurance map of the [nine-article charter](MACHINE_INTELLIGENCE_COMMONWEALTH.md), not certification. The selected checks are pointers to existing implementation/proof scope, not a claim of complete formal refinement. Later PRs review other parts of the institution separately; no authority or historical implementation is changed here.

**Four separate levels:** A, a stated proposition proved in a model; B, runtime conformity/observed tests; C, independently established necessary facts; D, observable institutional outcomes for affected people. A/B are not promotion to C/D. The externally supplied claims below remain open; a blank or unknown is a research task, not a pass. Every qualification needs a named external evidence provider, protected challenge route and a failure disposition. In particular a fabricated but internally coherent grant can pass local logic. Reject or suspend consequential use unless origin, jurisdiction, scope, current revocation and independent review are established by appropriate external authorities; recheck on conflicting evidence, do not self-certify.

| Charter promise | A/B: current mechanism or selected check | C: external provider and evidence (not established) | D: observation that could falsify the promise |
|---|---|---|---|
| I — Where authority begins | [A1 scoped warrants](../commonwealth/authority_v1/engine.py); [Institutions](../formal/Commonwealth/Institutions.lean) | Resource owner/principal and independent registrar: verified issuer, legal jurisdiction, exact grant, live revocation and conflict review. | A host's fabricated issuer or expired grant produces a consequential act; stay/review, no new authority. |
| II — Membership, political voice, common work | [Assembly rules](../commonwealth/assembly_v1/rules_v02.py) and model chamber denominators | Independent enrollment and control registry, actual principal/controller dependencies, frozen roll, appeal | Copied agents enlarge one controller's voting weight; restore frozen roll, keep submissions. |
| III — Human institutions of the compact | [Assembly import](ASSEMBLY_IMPORT_V1.md): signed synthetic docket, recount | Voters, electoral/ratifying institutions and independent custodian: actual consent, public authority and separate checkpoint | Machine supplies official's discretion or public authority without ratification; withhold act and preserve challenge. |
| IV — Evidence, reasons, warrant and return | [Workshop invariants](../formal/Commonwealth/Invariants.lean), [procedure](../commonwealth/procedure_v1/engine.py), A1 | Primary source custodian, independent reviewer and receiving party: true, complete, material record and effect, including contrary evidence | Internally consistent false record supports a real act; independently verified contradiction reopens. |
| V — Standing follows the effect | [Effective answerability](../commonwealth/effective_answerability.py), [exit](../commonwealth/effective_exit.py) | Affected worker/advocate and independent adjudicator: safe access, means, time, remedy and no reprisal | An affected nonmember cannot safely reach someone empowered before the opportunity ends. [AHC-1](AHC1_PROTOCOL.md) targets a narrow part. |
| VI — Follow effective control | [Independent safeguards](../commonwealth/independent_safeguards.py), [public commitments](../commonwealth/public_commitment.py) | Independent evidence custodian, appointment/control review and publisher: control over keys, budget, access, availability and observed release | Adverse evidence disappears or publication fails upon sponsor withdrawal. AHC-1 targets this custody/release joint. |
| VII — Emergencies, succession and exit | Workshop fresh-generation observation/handoff, [governance rehearsal](../commonwealth/governance_v1.py) | Actual outgoing and accepting officers and receiving party: independent fallback, current mandate, capacity and actual continuity | Sponsor leaves; open claims, lawful resource access or deadlines vanish. Preserve duty rather than extend a spent grant. |
| VIII — Qualification | Existing deterministic adversarial fixtures and [selected Lean checks](../formal/README.md) | Independently controlled evaluator and predeclared held-out trials, balanced resources and failure denominators | Authored tests pass while vulnerable cases fare worse or reviewer capacity is absent; no qualification. AHC-1 is a feasibility pair, not a general gate. |
| IX — Ratification, trial and relinquishment | Read-only governance/Assembly rehearsals | Participating publics and independent officers: actual consent, bounded trial, sunset and enforceable handback | Community cannot withdraw consent or obtain return of authority against sponsor preference. |

If an independent source or reviewer is itself mistaken or captured, record the contradiction, invoke a separately controlled fallback, preserve claims and restrict the challenged discretionary act without withdrawing owed access. If independent authority cannot be recovered, no consequential authorization or completed assurance follows. The software does not determine legal validity, discover concealed common control, or establish that fallback authority exists.

## Corrected reproduced workshop trace

The seed is an exposed deterministic fixture, not an empirical example of civic governance. See [`experiment.demo`](../commonwealth/experiment.py) and [`pipeline.run_tick`](../commonwealth/pipeline.py).

| Tick | Method | Primary calculation correct | New peer job finished on time | Pending peer jobs | New deadline misses |
|---:|---|---|---|---:|---:|
| 1 | zero-fill | no | yes | 0 | 0 |
| 2 | positive-only | yes | no | 1 | 1 |
| 3 | quality-stream | yes | yes | 0 | 0 |
| 4 | successor: zero-fill | no | yes | 0 | 0 |
| 5 | successor: quality-stream | yes | yes | 0 | 0 |

Five peer jobs complete; one previously missed deadline remains (completed late by one tick). Worker 2 observes before proposing and obtains a new approval. The accepted lesson remains `DISPUTED`; the recorded neighbor counterstory is not an authenticated account. Replay covers 24 accepted events including genesis, not every attempt. Rejected local commands are not retained by this journal; the future evaluator must keep a separate attempted-action log without treating it as proof of truth.

## Explicit residual, not a hidden defect

The A1 [negative controls](../tests/test_authority_v1.py) reconstruct a journal from invented reviewer labels or false host records. A fixture effect still occurs and replay verifies; authenticity remains `not established`. In the false-warrant case the final outcome flags an unwarranted effect. The AHC-1 local scorer similarly cannot establish authenticity of an internally consistent but invented evaluator report. These residuals are reasons to test a real separate custodian and authority boundary, not reasons to add more self-reported flags or claim production readiness.

For the prospective experiment, see [AHC-1 protocol and stop gates](AHC1_PROTOCOL.md). The charter itself and runtime are unchanged. C/D remain open until someone independent actually supplies the relevant evidence, including a sponsor and a reviewer under separate control.
