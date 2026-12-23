# Before a decision takes effect

The person who controls a consequential decision owes those exposed to error a usable chance to answer. This is a moral commitment. The proofs check consequences of adopting a rule. They cannot establish that the commitment is right.

Imagine a ride cancelled after an alleged missed pickup. A successor finds the authority to cancel and a file with no objection. The notice went to an old address. Keep the ride available while the office checks receipt, supplies an understandable account and restores time to answer. A change of staff carries the unspent interval forward. An amendment must carry dissent with it.

## Running the procedure

Use [AnswerableEpisode](../commonwealth/answer_dispatch.py) for the strengthened two-party simulation. The [executable cases](../tests/test_answer_dispatch.py) include both authorized and blocked runs. Run `python -m unittest discover -s tests -p test_answer_dispatch.py` from the repository root. P1 remains the historical control for pinned journals. The arithmetic workshop and other independent protocols do not inherit this rule.

Scenario authors supply a dictionary keyed by unique service slot (for example `notice-2`), then by worker and neighbor. Each entry attests receipt at service, comprehension, access, safety, continuous availability through the deadline and complete independent intake. Missing or ambiguous evidence blocks. Both reply slots must elapse. Access failures require renewed usable service on a new revision. Two slots are a fixture choice, never a general finding of adequacy.

The keeper and execution path both check current material. Opposition and formal objections require issue-specific reviews in the corresponding notice and party entry. A simultaneous verified adverse disposition keeps the issue open. Pending appeals prevent ordinary execution. Amendments carry prior dissent. Replay uses the versioned genesis and recomputes decisions. It cannot authenticate an entire replacement history or establish that a claimed opportunity existed.

## Temporary action

A dangerous crossing may need immediate closure. Record why waiting risks serious harm, why the chosen restriction is proportionate, who authorized it, when it expires and who owes notice, independent review and repair. Restore access or seek fresh lawful authority at the cutoff. A missed review cannot enlarge the grant.

The [Lean model](../formal/Commonwealth/AnswerDispatch.lean) treats a single person, claim and act per history. It models temporary action separately, with a bounded review deadline and surviving duties. The Python procedure has no emergency override. The model trusts the evidence fed to it and does not prove the Python implementation equivalent or compel actual review or restitution.

## Reproduce the access comparison

From the repository root, run

```sh
cd formal
lake build
python ../answer_dispatch_compare.py > .lake/OpportunityComparison.lean
lake env lean .lake/OpportunityComparison.lean
```

This varies all six access facts for the neighbor while keeping the worker’s evidence complete. Only one of 64 combinations allowed dispatch in the paired run. Lean assumes a current grant in every row, so its own opportunity test must do the blocking even when Python refused approval earlier. These examples cover the fixed two-slot fixture and one claim. They do not establish equivalence for arbitrary histories.
