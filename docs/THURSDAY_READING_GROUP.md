# Could Nora and Arthur meet?

Nora has the book. She wants to hear Arthur’s reaction when he discovers who wrote the letter. A courier can satisfy an order for a book while leaving the two readers exactly where they started.

This exposed, fictional comparison extends [the Thursday story in The Commonplace](https://the-commonplace-book.owonm.chatgpt.site/#/what-we-can-only-make-together). The story supplies the question. The schedules, willingness to use each format, care arrangements, prices, costs and threshold below are invented inputs. No people were surveyed. No program observed a conversation.

## Reproduce the comparison

From the checkout root, with Python 3.11 or newer and no new dependencies, run

```sh
python -m commonwealth.thursday_v1 examples/thursday-v1.json
python -m unittest discover -s tests -p test_thursday_v1.py -v
```

Compare the printed JSON with the [saved run](../examples/thursday-v1-results.json). The [tests](../tests/test_thursday_v1.py) compare parsed objects and separately check the time calculation against all 4,096 pairs of six-minute calendars using bit masks. The second calculation checks arithmetic on short windows. It supplies no independent evidence about readers.

Only use synthetic data. The [runner](../commonwealth/thursday_v1.py) returns the entire [packet](../examples/thursday-v1.json), including accounts, plus a digest to identify the input. The CLI rejects duplicate fields and files over 1 MiB. There is no redaction, secure storage, journal write, grant, sanction, ranking of people or production claim. The version is `thursday-1`. Earlier interfaces, authority and replay contracts are unchanged.

## Four responses to the broken lift

The library can spend 160 fictional credits. Both readers already have copies. Nora is busy from 08:30 to 17:30. Arthur is on call from 13:00 to 20:00. Each would accept either live format in the opening case. A useful discussion requires at least 45 continuous minutes of the same hour. The venue and connection are assumed usable where offered. The calendars are net of other commitments. Setup and travel are assumed feasible outside the meeting. A real review would check those assumptions with each participant.

| Proposed response | Start | Nora free | Arthur free | Longest shared stretch | Credits | Paid work | Unpaid work |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Deliver books individually | 10:00 | — | — | No session | 8 | 35 | 0 |
| Book an accessible room | 10:00 | 0 | 60 | 0 | 32 | 80 | 0 |
| Offer a remote discussion | 18:00 | 60 | 0 | 0 | 16 | 75 | 10, Arthur |
| Repair the lift and arrange a shift swap | 18:00 | 60 | 60 | 60 | 120 | 180 | 120, daughter |

Times and work are in minutes. Credits are declared public charges, not wages or a conversion of time into money. Work is planned labor by party. It includes the two-hour care assignment, without asserting the daughter’s total work over the week increased by two hours. The repair charges the whole visit to this Thursday. Other building users and future benefits are outside this comparison.

Only the fourth plan provides the opportunity as specified. It also adds help unavailable in the first three. **The four rows cannot isolate the effect of repairing the lift.**

## Change one condition at a time

Give every live format the 18:00 slot. Assume the alternative room is available then. Compare no relief, an accepted family swap and a paid substitute. Each confirmed substitute covers 17:30–19:30. Keep the two readers, duration, budget and threshold fixed.

| Evening format | Shared minutes without cover | With family cover | With paid cover | Credits with family / paid | Unpaid minutes with family / paid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Accessible room | 0 | 60 | 60 | 32 / 68 | 120 / 0 |
| Remote | 0 | 60 | 60 | 16 / 52 | 130 / 10 |
| Repaired lift | 0 | 60 | 60 | 120 / 156 | 120 / 0 |

For this pair, moving the meeting to the evening addresses Nora’s work conflict. It leaves Arthur on call. Either form of confirmed care makes the hour available across all three formats. The paid alternative adds 36 credits and 120 paid minutes. The online option still assigns ten minutes of setup to Arthur.

If the immediate aim is an evening together without assigned unpaid work, the accessible room with paid relief costs 68 credits. That finding cannot decide whether the library owes everyone a working lift. Keep that question open separately. Ask the readers which arrangement they want and the proposed substitute whether the assignment is acceptable.

### Try to break the finding

- Withhold verification of lift access. Sixty free minutes remain on the calendars. Access is unknown.
- Let the daughter decline the swap. The review removes the proposed relief. Arthur is still on call.
- Let Nora decline remote participation even with care relief. Time overlaps, and the remote arrangement lacks consent. She retains standing and owes no explanation.
- Keep the lift working next Thursday but let this week’s swap expire. The room is available, yet shared time falls to zero. Previous permission cannot staff a later shift.

The four challenges are reruns with the named changes. Work figures in blocked plans describe requests, never evidence that a person who declined actually worked. The prior missed discussion and next-week access check retain their original owners and dates. A new meeting cannot restore the surprise of hearing a friend reach the ending for the first time. Evidence offered for a prior duty still calls for review.

## Which work does a rule reward?

Run the same four independent rounds for three selection rules. Each round starts from the same nine evening alternatives plus delivery. Resources reset, including the lift cost. Families and providers can withhold support, and Nora can decline remote access. The comparison uses the same information and prices for all three rules. Ties use the plan name. An empty choice means the rule found no qualifying plan.

| Round | Available help and format | Cheapest qualifying service | Cheapest shared opportunity | Cheapest shared opportunity with no unpaid work |
| --- | --- | --- | --- | --- |
| 1 | Family or paid, both formats | Delivery | Remote, family | Room, paid |
| 2 | Paid only, both formats | Delivery | Remote, paid | Room, paid |
| 3 | Paid only, in person | Delivery | Room, paid | Room, paid |
| 4 | No relief, both formats | Delivery | None | None |

A ready delivery qualifies for the first rule even if both readers already own the book. A live option must meet the shared opportunity test. All options must fit the budget. The first rule selects four deliveries. The second finds three possible meetings and assigns 140 unpaid minutes across them. The third finds three possible meetings with zero unpaid minutes assigned. In round four the two shared rules expose the shortage. A responsible office still needs to seek alternatives.

These are the consequences of stipulated rules. They do not show that anyone learned a habit, that volunteers should be excluded or that an online and an in-person conversation have equal value. The [roadmap](../ROADMAP.md) describes a separate test of institutional learning.

## How the review works

The [shared activity calculation](../commonwealth/shared_goods_v1.py) uses half-open minute ranges on a single day. It subtracts confirmed, willingly provided relief only from the specified reader’s on-call periods. Busy intervals still block the reader. Intersect the remaining calendars first, then use [the existing time review](OUTCOMES_V1.md) to measure total and longest continuous overlap. Two people can each have thirty free minutes and share none.

A supported opportunity requires a live session, verified access, affirmative choices, any proposed support confirmed and accepted, and enough continuous overlap. The budget check is separate. A negative result means the packet did not establish feasibility under those conditions. Inspect the reasons. A missing schedule or choice stays unknown. An unconfirmed shift receives no credit. Attendance, joy, trust and friendship remain unobserved.

For a sensitivity check, copy the input and lower the credit limit to 119. The original repair plan still gives 60 minutes in principle but exceeds the limit by one. Set it to 120 and it fits. Alter the on-call interval or the minimum duration to investigate a different question. A report identifies changed inputs by digest.

Before applying the idea elsewhere, ask who is missing from the two-reader roster, whether another group lost its room, who could challenge the 45-minute assumption, what the substitute gave up and what the office is obliged to fix regardless of attendance. Use the [decision worksheet](../examples/decision-review-worksheet.md#7-what-can-people-do-together). Do not condition service on reporting what happened between the readers.
