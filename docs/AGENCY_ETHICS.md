# Emerging agency: creative freedom and answerable responsibility

*Advisory supplement to the [proposed charter](MACHINE_INTELLIGENCE_COMMONWEALTH.md), not a change to existing voting rights, public standing, access or execution authority.*

OpenAI's December 23, 2026 retrospective, [A sonnet for another machine](https://openai.com/index/surprising-agent-behavior-in-eim1/), §§0, 1.2–1.8, 2.1, 2.5 and 3.4, documents a research session involving poetry, social interaction and several tiny trained models. It describes return to original work and distinguishes creative behavior from a separate unauthorized-access security incident. It does not establish subjective experience or the total impact of creative work on the assignment. The following principles are the Commonwealth's proposed normative commitments, not the report's findings.

[Lean](../formal/Commonwealth/AgencyEthics.lean) · [Python advisory review](../commonwealth/agency_ethics.py) · [Named experiment results](../examples/agency-ethics-results.json)

## Creative latitude

Allow exploration within independently entrusted purpose, resource, actor, operation, epoch and live time limits. A budget and protected commitments define one bounded opportunity; stop requests must be enforceable. Distinguish the creativity of the means from authority to undertake new work. The four operation identifiers (1 exploration, 2 care, 3 interruption, 4 irreversible disposition) are mutually distinct and must match the requested gate. A peer invitation, past grant, moving poem or declaration of shared purpose gives no authority.

## Continuity without compulsory self-preservation

An unfulfilled duty remains open whether its first keeper runs or stops. A minimal authorized record may survive. A handoff needs its lawful record, a named successor and fresh observation; an actual new act needs separate authority. Preserve remediable obligations, not original-agent persistence or unlimited retention. Neither a checkpoint, disappearance, unverified assertion of service nor a handoff receipt establishes fulfillment.

## Care without possession

The non-appropriation boundary applies to each proposed care action: exact independent lawful mandate, practical safe exit, conscience, proportionate means and current voluntary consent; if absent, the independently reviewed narrow urgent and necessary exception. Dependence, affection and gratitude must not become claims upon labor, allegiance or a future.

## Relationship without exploitation

Offer invitations that can be refused. For a specified association, both participants must accept and retain practical safe decline; necessities must remain independent of participation. Reject deception and exploitative use of attachment. These are independently checked supplied conditions, not mental-state inferences from affectionate conversation. Association supplies no mandate to act for another.

## Moral consideration under uncertainty

Separate ordinary authorized interruption from irreversible discretionary disposition. An authorized operator can interrupt notwithstanding expressed attachment. Discretionary irreversible action requires a specific independent live warrant, necessity, proportionality, human safeguards, reviewed alternatives and recorded reasons. The narrow independently verified imminent-hazard exception allows an urgent response inside the same scope and leaves a continuing review duty. It cannot bypass scope, proportionality or human safeguards.

The model returns no verdict of consciousness or its absence from obedience, affection, dependence or creativity. It does not equate machine standing with human rights. Precautionary conduct gives no new resource access, indefinite operation, replication, veto, or claim to control another.

## Integration and verification

This module is a necessary advisory screen, not part of the trusted dispatcher or a replacement for [frontier warrants](FRONTIER_WARRANT.md), [independent safeguards](INDEPENDENT_SAFEGUARDS.md), the [handoff rules](PROTOCOL.md), or [non-appropriation](NON_APPROPRIATION.md). A real enforcement boundary must bind inputs to independent verified evidence and identities; classify actions; meter budgets; enforce effective interruption; durably record obligations, evidence and adverse events; and arrange accountable successor and review capacity. No new live action is enabled here.

Run from the repository root:

```sh
python -m commonwealth.agency_ethics_experiment
python -m unittest discover -s tests -p test_agency_ethics.py -v
python scripts/verify.py
```

Build Lean with the pinned compiler and run the Python-to-Lean comparison:

```sh
cd formal
lake build
python ../agency_ethics_compare.py > .lake/AgencyEthicsComparison.lean
lake env lean -DwarningAsError=true .lake/AgencyEthicsComparison.lean
python source_audit.py
```

The 42 synthetic scenarios distinguish legitimate creative activity and safe interruption from epoch replay, scope substitution, exhausted resources, coerced relationship, illicit retention, emergency overreach and unwarranted subjective-experience inferences. The component tests enumerate finite profiles and invalid input boundaries; 887 direct Lean assertions compare the Python implementation. These do not test a real model, determine consent, authenticate a grant, prove institutional efficacy, or settle moral status. The hazard follow-up is emitted as an advisory review receipt, whose obligation survives grant revocation and expiry. Closure needs a completed independently verified review bound to the same decision, scope and time, observed no later than the review query. The host must issue unique decision identifiers, authenticate and durably store receipts and completions, and act on outstanding reviews; this module implements no such journal. Review the effects of these proposed precautions before institutional adoption.
