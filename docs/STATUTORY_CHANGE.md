# Who still owes the ride?

A town moves its transport service to a new register. The rider keeps the first letter. When the new clerk searches the old number, the screen is blank. Does the rider have to apply again?

Run the exposed exercise from the repository root.

```sh
python -m commonwealth.statutory_v1 examples/statutory-change-v1.json
```

The [packet](../examples/statutory-change-v1.json) contains three independent exercises. The county numbers come from public records. The ride and the meeting are invented. The report preserves a digest of the input and grants no authority. It never dispatches a workshop command, changes a journal, clears a hold or delays a predelegated emergency stop.

## Keep the first letter

The service desk accepts that the undertaking survives. Its dispatcher loses authority at slot 5. A new mandate begins at 8. The formal deadline is 9, but the last useful ride is at 6. The desk has scheduled review at 8.

| Slot | Active matches | What the desk must notice |
|---|---:|---|
| 4 | 1 | A timely match exists. Review is already scheduled too late. |
| 5 | 0 | The old mandate has ended. Seek an independently empowered alternative now. |
| 6 | 0 | The last useful slot has arrived. Follow-up is still due. |
| 8 | 1 | The new mandate arrives after the opportunity was lost. Ask what repair is possible. |
| 10 | 1 | Both clocks have passed. The original obligation remains on the record. |

Change only the proposed number. None of these results changes. Change survival to unresolved and the question stays open, without a timely match. The owner is responsible for obtaining an answer. The office must separately document any transfer of responsibility, available capacity, safe contact, actual service and remaining loss. Use the [decision worksheet](../examples/decision-review-worksheet.md).

Review assumes supplied judgments about preservation or discharge. A basis string cannot authenticate them. The code uses the [A1 timing convention](AUTHORITY_V1.md) with inclusive term endpoints and revocation effective at its slot. Exactly one matching mandate for the actor, act, matter and revision is required. Overlap calls for review. The supplied slots share one clock. Establish the calendar and governing computation rule before entering them. An extended filing period cannot move the last bus.

## Count the hands and name the act

For two routes in [Utah 52-4-204](https://le.utah.gov/xcode/Title52/Chapter4/C52-4-S204_2024050120240501.pdf), three votes among five present fall short of two thirds but exceed half. Change the route only after establishing whether [52-4-205](https://le.utah.gov/xcode/Title52/Chapter4/C52-4-S205_2026050620260506.pdf) requires closure. Both routes require a quorum, a properly noticed open meeting and permissible subject matter. Unknown facts cannot yield a pass. Other routes need separate review. These thresholds do not replace the workshop Assembly rules.

An officer may owe a duty to give notice. Notice can also be a prerequisite to power. Check each consequence separately. Even a passing closure vote cannot approve a contract in the closed meeting. Preserve the reasons, location and individual votes in the public record as required. The exercise cannot determine the purpose or verify the minutes.

## Follow every paragraph

[Utah 63I-2-217(3)](https://le.utah.gov/xcode/Title63I/Chapter2/C63I-2-S217_2026050620260701.pdf) identifies 17-62-203(10) through (12) for a July 2029 repeal. [Enrolled S.B. 1006 §§ 53–54](https://le.utah.gov/Session/2025S1/bills/enrolled/SB1006.pdf) connects the old and new numbers. The published [203](https://le.utah.gov/xcode/Title17/Chapter62/C17-62-S203_2025120620251206.pdf) retains an earlier heading and ends at (9). The neighboring [204](https://le.utah.gov/xcode/Title17/Chapter62/C17-62-S204_2025120620251206.pdf) has the three paragraphs and similar subject matter. Changing the parent changes the form of county government involved. Preserve the printed target, check each child and seek authoritative clarification. The reviewer never adopts a replacement. Check intervening acts before relying on a future repeal.

[Utah Title 68](https://le.utah.gov/xcode/Title68/C68_1800010118000101.pdf), particularly 68-3-3 and 68-3-5 through 7, motivates checking accrued rights, continuing duties, unchanged provisions and deadlines separately. Compare [Indiana Title 1](https://iga.in.gov/laws/2026/ic/titles/1), especially the historical citation in IC 1-1-1.1-8 and the joint-authority default in IC 1-1-4-1(2). A historical reference can remain meaningful after repeal. Indiana examples use the unofficial December 8 Open Indiana Law extraction. No cross-state rule is assumed.

[Lean model](../formal/Commonwealth/Statutory.lean) · [Regression cases](../tests/test_statutory_v1.py) · [Eosphorus case](https://github.com/LadyElinor/Eosphorus/blob/f0f727af7d9cf15359d45c5746ac3e387febc992/cases/county-number.md)

The proofs assume a faithful encoding of scope, dates and source facts. They cannot authenticate records, determine governing law or establish that anyone received help.
