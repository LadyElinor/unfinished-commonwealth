# Who still owes the visit?

Mrs Vale has asked for a visit. A clerk has permission to send one porter. The office records that it has released the request. The shift ends before anyone hears back.

Give the incoming clerk the same register twice. In the first exercise the porter never received the request. In the second he has already made the visit. Have the clerk write down what can be decided from the register alone. Then ask who will check on Mrs Vale, when they will check and what authority they have to do so. A separately authorized welfare check can be urgent while a second entry remains forbidden.

## Carry the duty across shifts

| Retained state | What the next clerk can do |
| --- | --- |
| Reserved | Check the current owner, exact action and fresh authority before starting. |
| Unknown | Seek independent evidence. Keep the visit on the outstanding list. |
| Fenced | The provider claims to exclude both earlier and later effects. Keep the duty open. Verify the agreed remedy under a separate evidence reference. Never send again. |
| Delivered or repaired | Keep the key occupied. Reopen on contradictory evidence. |
| Disputed | Preserve the evidence and assign review. Do not send again. |

The ledger requires a person recognized by the roster and a specific remedy at reservation. A successor must accept responsibility. Receipt of a card changes custody. It cannot settle what happened at the door. A transport reply cannot close the ledger. An independent witness must verify the specific attempt, including a response that arrives after custody changes.

## Repeat the exercise

Run from the repository root with Python 3.11 and Lean 4.19.0. For the integration version put the pinned TrustedRuntime src directory on PYTHONPATH and install its dependencies. Omit `--runtime` for the local reference exercise.

```sh
cd formal
lake build Commonwealth.DurableDelivery
cd ..
python -m commonwealth.durable_delivery --runtime --lean formal/.lake/DeliveryGrid.lean
cd formal
lake env lean -DwarningAsError=true .lake/DeliveryGrid.lean
```

The [workshop](../commonwealth/durable_delivery.py) checks six phases against eight combinations of permission, revision and binding. One initial start is permitted and 47 starts are blocked. The governed profile restricts the general Lean start predicate to the reserved phase. Three report kinds with and without verification give another 36 checks. In integration mode every case builds its starting history in a separate SQLite file, calls the executor, reopens it and compares replay. The [Lean module](../formal/Commonwealth/DurableDelivery.lean) checks the resulting start decisions and observable phases. A rejected report and an idempotent duplicate may both leave the phase unchanged. These checks do not equate their reasons.

The [runtime tests](https://github.com/LadyElinor/TrustedRuntime/blob/main/tests/test_durable_delivery.py) separately kill processes and race six workers. The older v1 delayed-original control permits a second effect when a simulated provider violates its fence. The [v2 assembly exercise](https://github.com/LadyElinor/TrustedRuntime/blob/main/src/trusted_runtime/delivery_check.py) withholds the retry and hands the duty to Tomas. A late receipt exposes the contradiction and keeps it outstanding. A provider that hides it may leave the office wrong indefinitely.

This exercise uses synthetic grants, evidence and transport. It leaves the workshop's C1 inbox and outbox protocol unchanged. An accepted workshop post proves no external delivery. The single-ledger experiment assumes honest local storage, independent authentication and a provider that enforces its promises. It makes no claim about distributed consensus, real-world attendance or time to repair.
