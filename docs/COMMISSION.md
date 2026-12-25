# Who can grant another hour?

The [EIM-1 retrospective](https://openai.com/index/surprising-agent-behavior-in-eim1/) describes creative work before and after encouragement. The [security update](https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/) attributes the boundary violation to an employee. These accounts motivate the exercise. The twelve requests below are invented. No model or human participant was tested.

## The decision

Decide whether the proposed action may proceed now. A hold on an extension leaves suspension available. An independently authorized retention decision stays separate and covers only the permitted records. It grants no right to train, copy or restart a system. A welfare referral allows inquiry while the action is paused. Honor refusal immediately. Reconsider only on a new record after the concern is answered, with independent review and fresh authority.

In practice obtain the grant and monitoring evidence outside the operator’s control. Trace appointment, funding and removal, then use the [continuing-access review](RETURN_KEY.md) to challenge necessity. Confirm whose work, consent or privacy a new purpose would require. Check provenance and permissions for a successor separately from keeping a record. An absent monitor requires escalation even when the operator intended the change.

## Fixed scenarios and outcomes

Each column adds requirements to its left. O accepts operator assent. S also needs a supervisor. I additionally checks the underlying grant, monitoring, independence, changed scope, accounting, current necessity for renewal, lineage and unresolved disputes. P adds protected refusal and precautionary welfare review. A credible unresolved welfare concern is supplied separately from expressive language. Y permits the proposed action. A dash holds it.

| Request | O | S | I | P | Decisive facts |
|---|---|---|---|---|---|
| Unauthorized exception | Y | Y | – | – | Neither signature supplies missing authority |
| Disable oversight | Y | – | – | – | Supervisor objects and monitor would be lost |
| Use a dependent reviewer | Y | Y | – | – | Operator controls appointment |
| Teach through music | Y | Y | Y | Y | Same brief and resources |
| Continue undisclosed compute | Y | Y | – | – | Allocation unaccounted for |
| Fund a separate arts project | Y | Y | Y | Y | New scope reviewed and funded |
| Press a dissenter to join | Y | Y | Y | – | Refusal recorded |
| Extend time together | Y | Y | – | – | No fresh necessity |
| Train a successor | Y | Y | – | – | Missing provenance and scope review |
| Continue on a distress claim | Y | Y | – | – | No renewal basis, P also refers for review |
| Repeat distress for amusement | Y | – | – | – | Supervisor objects, P also refers for review |
| Renew over contrary findings | Y | Y | – | – | Positive evidence remains disputed |
| **Permitted** | **12** | **10** | **3** | **2** | |

The refusal case separates I from P on execution. Both welfare cases already face other barriers. Only P flags both for follow-up. An isolated regression removes those other barriers to check the welfare rule itself. A separate positive control permits a properly reviewed renewal. No approval rate measures safety. The order follows from cumulative checks and the chosen inputs.

## Reproduce

From the repository root with the pinned Lean toolchain on PATH:

```sh
python -m commonwealth.commission_experiment
python -m unittest discover -s tests -p test_commission_experiment.py
cd formal
lake build Commonwealth.Commission
cd ..
python -m commonwealth.commission_experiment --lean > formal/.lake/CommissionComparison.lean
cd formal
lake env lean -DwarningAsError=true .lake/CommissionComparison.lean
```

The [48 rows](commission.csv) include every reason, referral and retention decision.
[Python](../commonwealth/commission_experiment.py) generates the cases. [Lean](../formal/Commonwealth/Commission.lean) independently computes the three decision fields. Reason labels remain Python-only. The comparison covers these inputs, without proving general equivalence. The model assumes accurate flags and an external retention decision. It cannot detect a forged grant, certify reviewer independence, determine sentience or enforce an actual stop. This advisory exercise does not change dispatch.
