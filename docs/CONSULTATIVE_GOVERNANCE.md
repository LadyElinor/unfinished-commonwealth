# What could the public still change?

A night worker tells the county that the last bus is useless without a connection. The minutes say she prefers a later bus. The county moves the departure ten minutes and reports that it adopted her suggestion. She still cannot get home.

The county needs to hear a second objection. **You misunderstood the first one.**

[Principle IX](PREAMBLE_AND_GUIDING_PRINCIPLES.md#ix-consult-those-who-bear-the-consequences) gives the worker a place in defining the problem, checking what the county heard and testing the result. This is a proposed practice for consequential public choices. Use the [public consultation record](../examples/public-consultation-record.md) with the [decision procedure](DECISION_AUTHORITY_AND_REVIEW.md). One record can follow a proposal through all six functions.

## Six chances to change a decision

| Function | What participants can do | What the responsible office returns |
| --- | --- | --- |
| Discover | Riders, former riders and drivers challenge the question. When did the connecting bus disappear? | The evidence office publishes the original question, the alternative and the observation period behind each count. |
| Deliberate | Compare keeping the timetable, restoring the connection and shifting a departure. Invite the neighborhood that could lose a bus. | The sponsor shows which trips each option makes possible, the strongest objection to each and any alternative still unpriced. |
| Authorize | Review the exact text while amendment is possible. Challenge who may decide and which routes the text covers. | The body empowered to decide names the revision, explains its choice and identifies the last moment for effective review. |
| Finance | Test the staffing assumptions with drivers, dispatchers and households paying for substitute rides. | The budget office shows the funded shifts, the competing use of the money and whose unpaid time fills any gap. |
| Deliver | Check whether a person leaving work can actually make the transfer. Invite accounts from people who gave up. | The operator compares scheduled and completed connections, records disagreement and identifies who can arrange an authorized alternative today. |
| Reconsider | Challenge the official summary, report new harm or propose a different service. | The reviewer returns a reasoned answer, the change or refusal, a route to challenge it and a date to check the result. |

The functions can overlap. A budget amendment that eliminates the connecting driver changes the proposal that people considered. Show the difference and reopen that question to those affected before relying on earlier support. Carry forward objections that remain relevant. A person should not have to start over when the draft or officeholder changes.

## Who speaks and what can we infer?

Start by publishing the choices still open, the limits on them, who controls the agenda and the last useful time for a reply. Invite a challenge to the way the question is framed. When nothing can change in this round, call the event a briefing and identify who can reopen the issue. Give people a way to initiate a proposal of their own.

| Source of knowledge | Useful for | Check before drawing a conclusion |
| --- | --- | --- |
| People invited from a defined population | Estimating how widespread a view is | Who was eligible, how invitations were drawn, who could respond and how nonresponse affects the estimate |
| People directly affected, including those who declined or left | Discovering consequences and feasible alternatives | Offer contact outside the service provider. A single account can reveal a serious problem without establishing prevalence. |
| Frontline workers | Testing schedules, cost and feasibility | Provide a route around supervisors and check actual capacity and working conditions. |
| Specialists and organized groups | Examining assumptions and options | Disclose funding, original data, drafting roles and who can appoint or replace a spokesperson. |
| Trustees for people who cannot appear and for future generations | Identifying lasting risks and irreversible losses | Publish the mandate, uncertainty, competing accounts and route to challenge or replace the trustee. |

Open comment remains available alongside these methods. Publish selection and exclusion criteria, the recruiting office and who reviews objections to the roster. Let a group choose its own spokesperson where possible. Give people outside organized groups a direct route. Offer accessible formats, interpretation, phone, paper, private conversations and support for time, transport or dependent care. Estimate participation costs in advance. Anyone may decline without losing access to a service.

**Keep three questions separate.** How common is the preference? How serious and reversible is the burden? How many independent observations support the factual claim? Fifty letters citing one timetable may express fifty real preferences while relying on a single schedule. Common funding warrants examination of control. It cannot by itself settle whether a claim is true. Treat machine summaries as interpretations and keep corrections visible wherever a summary was used.

## A reply that can be challenged

1. **Before inviting input**, name the office that can change the decision, who else can protect an urgent deadline, the resources available, and how people can bypass a conflicted intermediary. Budget time for participants to correct the draft account.
2. **Before the choice closes**, return the office’s reading of each material objection in an accessible form. Keep the original account, the interpretation and any correction distinct. Give grouped comments a reference and a way to contest the grouping. Ask a reviewer independent of the author to examine disputed summaries. Send the disagreement to decision makers even if it cannot yet be resolved.
3. **At the decision**, publish the objection, the response, the reason and the exact text or budget change in a form safe to share. Identify remaining dissent. A deferral needs an owner and return date. If a last-minute amendment changes a burden, identify who had a fresh chance to object and whose opportunity was lost.
4. **After delivery**, ask what happened through a voluntary channel and offer a way to correct the public account. Keep implementation, lost opportunities and remaining obligations separate. Return errors to everyone who relied on them. Transfer the original deadlines to successors.

Use informed permission for collecting, retaining and quoting accounts. Keep originals in an authorized private setting under stated access and deletion rules. Publish only safe summaries with identifying details and revealing combinations removed. When disclosure would expose someone, record why public detail was withheld and how a protected reviewer can check it.

Under the [proposed constitution](MACHINE_INTELLIGENCE_COMMONWEALTH.md#article-iii-the-human-institutions-of-the-compact), the civic jury retains its existing power to return a major coercive proposal. Ordinary consultation supplies advice and evidence. Each vote, consent, stay and expenditure still needs its own authority. Individual complaints retain their own deadlines. Use [existing emergency powers](DECISION_AUTHORITY_AND_REVIEW.md#emergency-action) immediately when warranted, then consult about continuation and repair before renewal. Scale the process to the stakes. A small timetable correction may need only a phone call, a corrected notice and a check that the ride worked.

## Try the evening bus case

From the repository root, run the [fictional example](../examples/consultation-v1.json).

```sh
python -m commonwealth.consultation_v1 examples/consultation-v1.json
```

| Filed issue | What the example shows | Human follow-up |
| --- | --- | --- |
| Connection | Draft B was published at 20. The office issued its reply at 26. The worker needed it before 35 and received it at 37. The vote closes at 50. | Examine the disputed summary and the missed trip. Moving receipt to 34 removes only the timing flag. |
| Counts | A driver received an answer at 16 on draft A. The worker and driver both cite October boardings. | Check that the comparison survived into B. Keep both accounts while checking their shared evidence once. |
| Last trip | The committee deferred the staffing question. Receipt is unconfirmed when the opportunity closes at 48. | Obtain the estimate, name who can still act and check receipt. A later delivery of the reply leaves the deferral open. |

Former riders are on the roster and supplied no account. Other omitted groups are invisible to the program. Nothing in the example establishes whether a bus ran. See [the outcome review](OUTCOMES_V1.md) for an independent question about actual delivery.

### How to read the check

This optional, read-only tool checks dates, identifiers and reported actions. Use synthetic, nonidentifying data only. The [blank record](../examples/public-consultation-record.md) covers the judgments the tool cannot make.

- Use version `consultation-1` and the example’s exact fields. Give the case a current revision, its publication time, an observation time (`as_of`), a closing time and the intended groups. List each issue separately with a unique ID, roster group, filing time, source references, original account, office summary and any unresolved dispute. Null means no dispute supplied. It cannot establish agreement.
- All times are integer ticks on one clock, from 0 through one billion. Each `closes` is the **first tick too late**. Use the earlier of the issue and decision cutoffs. A received answer at that tick is late. Unknown receipt stays unconfirmed even after closure. The [outcomes example](OUTCOMES_V1.md) uses an inclusive last useful minute instead.
- Supply one reply per issue or null. Identify revision, office, reason, issue time and receipt time if known. Use `adopt` or `modify` with a change description, or `decline` or `defer` with a null change. Retain earlier snapshots separately. A different revision requires review even if the timing was good. A matching label cannot verify the underlying text.
- The CLI accepts up to 1 MiB, 128 entries per list and 4,000 trimmed characters per text field. It prints issue references, timing, follow-up flags, groups without accounts, repeated source IDs and a digest of the supplied packet. Identifiers can disclose information. The digest cannot authenticate the record. The tool cannot judge meaning, independence, representation, lawful authority, consent or actual influence. It changes no journal, voting rule or permission.

### When two reports share a source

The [source trace](INHERITED_ASSUMPTIONS.md#run-a-source-trace) follows different reports back to the same observation and forward to a proposed closure. A correction may need to travel further than the original consultation.

## Test the practice with people

For one voluntary pilot, compare the current process with returning a summary for correction before a decision. Preserve the same access to urgent help in both. Before starting, publish who selects the cases and who will check results independently. Count all invited groups, submitted objections, corrections sought and received, replies received while change was possible, and changes that survived into delivery. Report unknowns and withdrawals separately. Ask participants privately if the reply addressed their concern. Record time and costs for participants and staff, including delays imposed on others.

Pause the added paperwork if it costs someone a chance at relief. If summaries become more accurate but journeys still fail, investigate the timetable. If former riders remain absent, change recruitment before drawing population conclusions. The [Utah application](UTAH_BUDGET_REVIEW.md#who-can-correct-the-account) shows how this test could work in an existing advisory process.

## Sources and limits

The [overview of public consultation](https://en.wikipedia.org/wiki/Public_consultation) distinguishes notice, exchange and participation in drafting. [Patterns of Power](https://www.patternsofpower.org/patterns/consultative-governance/) asks who represents whom and how to weigh concentrated losses. Its discussions of [representation](https://www.patternsofpower.org/patterns/representation-in-consultations/) and [legitimacy](https://www.patternsofpower.org/patterns/legitimacy-of-consultations/) inform the questions above. The [OECD guidelines, steps 1, 2 and 8](https://www.oecd.org/en/publications/oecd-guidelines-for-citizen-participation-processes_f765caf6-en.html) call for real scope to influence a decision and reasons when recommendations are set aside. These sources inform a proposal. The fictional exercise has yet to be tested with participants.
