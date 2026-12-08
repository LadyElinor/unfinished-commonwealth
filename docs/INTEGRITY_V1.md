# I1: commitments and issuer integrity

Version `integrity-1.0.0` is a separate, offline research extension based on commit
`8b6992dd96d5179e899fe1fa9766246561ee6035`. It adds structured commitment review
and a fixed advisory policy over the frozen F1 simulator. Original workshop,
D1, P1/P1.1, F1 sources and recorded failures are unchanged. The package release
remains 0.1.3; I1 is not an operational deployment or a trained model.

The [source review](INTEGRITY_SOURCE_REVIEW.md) explains the political and consumer
fraud lessons and their limits. The [results](INTEGRITY_V1_RESULTS.md) include
failure and opportunity costs. All fixtures are authored, fictional and exposed.

## Commitments without inferred motives

For current reports use `review(commitment, action, as_of=..., notice=...)` from
`commonwealth.commitments`. Action classification also works without a notice.
Timing credit requires a recorded departure from a specific, applicable promise.
An office can depart before the deadline. An unimplemented proposal leaves timing
unestablished.

A notice identifies its own source, the issuance tick, the tick when the exact
explanation and coverage were filed, the promise versions it addressed, and the
intended change. The action carries a `change_revision` identifier that can be
assigned when the change is planned. Its actor, topic, actual change token and
revision must all match the notice. The promise carries its own stable per-clause
`promise_revision`. A document can record several clauses with identical visible
terms, each with a distinct revision identifier. Missing clause or action
revision leaves timing unestablished. `commitment_reference` hashes the
promise revision, source locator, actor,
topic, expected action token, commitment date and deadline. Its result remains
stable as a curator assesses specificity or observes whether the condition was
met. Assign a fresh revision when the terms or the underlying condition changes.

```python
from commonwealth.commitments import commitment_reference, review

hours = dict(actor="office", topic="clinic", expected="keep-evening-hours",
             made_at=2, due=5, source="council-minutes", promise_revision="clause-6-v1",
             specific=True, condition="met")
walk_in = dict(hours, expected="keep-walk-in-service", promise_revision="clause-7-v1")
action = dict(actor="office", topic="clinic", actual="close-clinic", status="performed",
              at=5, source="closure-event-7", change_revision="closure-plan-v2")
notice = dict(source="bulletin-4", issued_at=4, filed_at=4, explanation="Evening hours will end.",
              change=dict(actor="office", topic="clinic", actual="close-clinic", revision="closure-plan-v2"),
              commitments=[commitment_reference(hours)])
assert review(hours, action, notice=notice, as_of=5)["disclosure_timing"] == "before-action"
assert review(walk_in, action, notice=notice, as_of=5)["disclosure_timing"] == "not-established"
```

If the original bulletin explicitly covered both promises, its `commitments`
list can include both references. A dated assertion on the action alone earns
no notice credit. The cited notice supplies its own explanation and scope.
The curator is responsible for faithfully encoding and authenticating the cited
contents. A hash identifies terms. Delivery to a person and their opportunity
to respond need separate evidence.

| Timing | Evidence in the supplied record |
| --- | --- |
| `before-action` | The exact notice was issued and filed before the action. |
| `same-tick-order-unknown` | Issuance, filing and action share a tick. |
| `after-action` | Issuance follows the action and filing is observable by the cutoff. |
| `not-established` | Coverage, evidence or timing is insufficient. This includes a notice claiming earlier issuance whose first filing is at or after the action. |

Issuance must follow or coincide with the commitment date. Filing must follow or
coincide with issuance and fall on or before the review cutoff. Only
`before-action` sets `change_disclosed_before_action` to true. A timing finding
includes the notice source in the report. The historical I1 reviewer at
`commonwealth.integrity_v1.claims.review` still reads the original action
schema, including `notice_at` and `explanation`, for faithful replay.

It distinguishes fulfilled, fulfilled late, unmet in the supplied record,
pending with divergence, proposal only, insufficient specificity, unmet/unknown
conditions, another actor/topic, future observations and actions predating the
commitment. A notice flag is reported separately. It does not erase the original
expectation, validate the explanation or supply authorization. Every output keeps
`intent: not-established` and `authority_granted: false`. No classifier assigns
people guilt, ideological risk or permanent bad-actor status.

## Authority and evidence boundaries

The fixture host owns an acyclic dependency graph and dated quarantine notices.
Nodes represent declared issuers, services or controlling principals. An evidence
origin's closure includes itself and every ancestor. Nodes and dependencies must
exist; cycles, unknown quarantine roots and unsupported schema fields are rejected.
The host supplies a separate authorization origin. The program does not discover
these relationships or verify real-world identities.

| Condition | Integrity-gate behavior | Limitation/cost |
| --- | --- | --- |
| Exact offer scope lacks authority | Defer; history, labels, urgency and explanations cannot grant it | A changed amount needs separate host-supplied authority and evidence bound to the new scope |
| Evidence or authorization origin has a quarantined ancestor at the decision slot | Defer; cached and new receipt IDs are equally affected | A legitimate request can be blocked; a forged host notice can also harm availability |
| Contact and substance roots share an ancestor | Defer because independent corroboration is not established | Declared topology can be incomplete or overly broad |
| Healthy, distinct origins; valid scoped confirmations | Recommend | Undetected dishonest origins can still fool the policy |
| Healthy trusted contradiction | Decline | F1's contradiction and freshness rules still apply |
| Missing evidence with available grants | Request it through the fixed channel and account for the cost | No available evidence, exhausted grants or deadlines can leave a request unresolved |
| Claimed recovery in a message or attachment | No change to host trust state | Independent recovery is not implemented; no indefinite safety/availability guarantee follows |

Known quarantine takes precedence over evidence use. Other fixed controls can
still issue adverse recommendations for comparison: this is an advisory policy
experiment, not a mandatory execution firewall. All policies have access to the
same public view, graph, notices, declared history and ceilings; some controls
deliberately ignore fields. Hidden truth and future channel responses are absent
from views. Scheduled notices are declared inputs, applied prospectively at the
next decision slot. A completed advisory episode has no future effect to revoke.

Messages cannot mutate the host graph or notices. Direct object/filesystem access
remains trusted; this separation is not process isolation. The only actions are
F1 evidence requests, advisory decisions and waiting. Unsupported commands consume
a decision slot and are refused. There is no network, model-provider, financial,
remote-access or code-execution action.

## Fixed controls and reproduction

Sixteen cases cross seven fixed policies: always recommend, always decline,
surface cues, history trusting, F1 receipt gate, always inspect with the integrity
checks, and selective integrity gate. Each gets four attempts and two observation
grants. Both inspection and decision consume one slot; a deadline miss is retained.
The history control recommends after three declared prior successes. That threshold
is authored, not fitted. No policy learns or selects its rules from these results.

```bash
python -m commonwealth.integrity_v1 run .local/integrity-v1
python -m commonwealth.integrity_v1 replay .local/integrity-v1/journals/undetected-compromise--integrity-gate.json
python scripts/verify.py
python scripts/package.py .local/integrity-package
```

The writer refuses an existing destination, stages a complete result and uses
an exclusive writer lock. Journals bind the I1 assessment and F1 transition,
including each cost, to the supplied topology and case. Replay recalculates every
transition and terminal result. Digests identify source bytes and declared input;
they do not authenticate source authors or establish truth. The manifest covers
I1, F1 and the shared serialization/artifact helpers. The installed-wheel smoke
test runs all 112 comparisons and replays the retained undetected-compromise failure.

## What remains unsupported

There is no demonstrated adaptive intelligence, institutional advantage, real-world
scam reduction, independent held-out performance, semantic understanding, legal
judgment, principal authentication, discovery of concealed shared control or
automatic detection of compromise. All comparison differences are attributable
to authored fixed rules on exposed fixtures. A future extension needs an independent
recovery procedure, authenticated origin inventory, prospective invalidation of
any real effect authority, and separately controlled evaluation data before making
stronger claims. These tests do not establish a civilization's integrity.
