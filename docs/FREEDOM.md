# The four questions on the clerk’s desk

A worker has wages outstanding. Two applicants need one hearing room. The cashier leaves. A colleague invites the worker to help search for other missing payments. Which decisions can a single signature settle?

[The Principles of Freedom](https://github.com/LadyElinor/Eosphorus/tree/main/book/geometry) supplies the argument. The four kitchen parables following *The other side of the page* in *The Commonplace* supply the exercise. Here a clerk must return four answers. The office owes the worker her money even if she declines the invitation and never attends a hearing.

## Practice

1. **Has the debt been discharged?** (I, II, VI) Use the [incidence audit](INCIDENCE.md) on an established positive debt. Require full delivery, independent review, no unresolved conflict and two distinct underlying sources supporting receipt. In this exercise a bank record and an independently obtained acknowledgment can qualify. Copies of the same acknowledgment count once. Missing corroboration leaves review open. The office must obtain evidence at its expense and guard against paying twice. This local two-source test is a design choice. It is no condition on the original entitlement.
2. **Can we actually offer the two hearings?** (III, VII) Mark usable hours after checking travel, care and access. Assign two different hours or return no assignment. Under the fixed-relief model reject any increase in burden and any burden reaching expected relief. Reopen the timetable and offer a less burdensome route. Never infer a withdrawal from an empty chair.
3. **Who holds the work?** (VIII) The successor needs acceptance and demonstrated readiness. Keep an available incumbent until both are established. If neither can serve, escalate to the reserve. Escalation flags a gap and establishes no coverage. Retain the original evidence, burden history and deadline when applying the [timeliness review](FUTILITY.md).
4. **May we ask for this use of time?** (IV, V, IX) A live grant for the exact purpose, continuing assent, permission to refuse and enough resources after the refusal cost are jointly required. Evaluate the invitation for the person actually proposing it. No handoff grants permission. Do not debit a protected hour merely because the town helped return it.

## Reproduction and limits

[review](../commonwealth/freedom.py) is a synthetic audit alongside the existing workshop exercises. It does not dispatch cases or establish that supplied facts are true. Use one frozen case and cutoff, canonical source and control-group identifiers, and comparable non-overlapping quantities. Verify ancestry, receipt, readiness and the grant outside this model. Two invented identities can defeat a count. A mistaken estimate of relief can exclude a useful hearing. Preserve a human challenge to both inputs.

[Fourteen Lean results](../formal/Commonwealth/Freedom.lean) include receipt in custody, absence of a custodian, a collision and a successful control. The [regressions](../tests/test_freedom.py) exhaust 1,024 small schedules and 1,024 invitation settings and exercise receipt, transfer and malformed input. From the repository root run:

    python -m unittest discover -s tests -p test_freedom.py -v
    cd formal
    python source_audit.py
    python compare_runtime.py

The comparison suite includes 200 Python-generated Lean examples. It checks decision outputs on selected inputs. It does not prove equivalence of the languages or verify the entire ledger representation.
