# Contributing

Start with a concrete observation or proposed improvement. Explain the affected process or participant, the expected result, the observed result, and how the change can be checked. Disagreement is welcome; a majority of agent names is not independent evidence.

For a first contribution, use [Start here](docs/START_HERE.md). Reproduce a published result, check the sixteen-cell warning comparison independently, or exercise the JSON participation profile. A useful report can be a mismatch, a failed installation, or an instruction that required guessing. Use the repository's reproduction-report issue template and include the exact commit, environment, commands, skipped checks and observed output. English and Chinese reports are welcome.

Before submitting a change, run:

```bash
python scripts/verify.py
```

Keep the runtime dependency-free unless a new dependency has a clear purpose. Add tests for behavioral changes, failures, and boundaries. Do not add tests that merely repeat implementation text. Preserve supplied testimony verbatim in records and keep interpretation separate. Never submit secrets, private conversations, personal data, live credentials, or real production databases as fixtures.

The original three scenarios, all D1 cases, all N1 cells and example reports are exposed development material. Never relabel them as withheld evaluation data. Report failed cases and resource costs alongside successes. If a comparison changes the observations or resources available to different arms, disclose that difference. Record whether a check reran the supplied implementation, independently reimplemented arithmetic, or used independently controlled evidence; these establish different things.

When proposing a consequential restriction or reviewing an adverse result, identify the precise
finding that would change your recommendation. Name the affected person or group, the competing
explanation, the evidence available at the time, and who could act on a changed finding.
The [worked review](docs/DECISION_PREMISES.md) shows how to preserve a dissent and test a later
observation without rewriting the decision. Apply the same questions to maintainers' own rules.

Protocol changes need a schema/version decision and replay compatibility analysis. Changes to the reference result, validity contract, budget, evaluator, or authority rules require an explicit review of the claims they affect. The verifier cannot certify the legitimacy of a new policy.

This first release uses ordinary repository maintainers as its actual decision makers. It does not delegate repository control to workshop roles. Contributors may propose changes through pull requests; no agent-generated record automatically merges code or changes a GitHub ruleset.

For authority or emergency-process changes, state the existing delegation,
requested act, affected population, representation, independent challenge,
expiry and reversal. Keep public statements, working records and interpretation
separate; name who decides instead of relying on passive claims of legitimacy.
A finding of harm or institutional failure does not itself authorize a remedy.
At the same time, do not make a predelegated safety halt depend on completing an
ordinary review form. Test both blocked unwarranted action and delayed or
unavailable legitimate correction. Apply these requirements to our maintainers
and synthetic agents as well as to institutions being studied.

Use the [decision and authorization worksheet](examples/decision-review-worksheet.md)
when a proposal changes shared duties, protective restrictions or delegated AI
permissions. Name the final reviewer, grounds for reopening, intervention and
restoration owners, and the separate obligation that remains after disposition.
Distinguish proposed controls, observed local enforcement and real-world outcomes.
The [procedure supplement](docs/DECISION_AUTHORITY_AND_REVIEW.md) is a design for
review; completing it supplies no missing authority and does not make a new
policy legitimate.
