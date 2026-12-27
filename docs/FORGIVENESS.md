# Forgiveness belongs to the person

A witness may release resentment and still require the record to be corrected. Another witness may decline reconciliation. Neither must condition the receipt of an independently owed service on a statement about their conscience.

See [Eva Kor's account of forgiveness](https://candlesholocaustmuseum.org/our-survivors/eva-kor/forgiveness/forgiveness-definition.html) and [Eosphorus, The freedom to begin again](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/the-freedom-to-begin-again.md). This proposal supplements [freedom of conscience](FREEDOM_OF_CONSCIENCE.md), [witness protection](WITNESS.md), [chilling effects](CHILLING.md), [independent safeguards](INDEPENDENT_SAFEGUARDS.md), and [changing providers](AGENCY.md).

## Scope and decision procedure

* **Personal declaration.** Establish the speaker's identity and exact personal injury and the specific recording purpose and revision through consented records. Require a current voluntary declaration and distinct recording permission. Record no stance when there is no declaration. Publishing requires separate permission. Neither declaration nor silence establishes an inward state, and no selected spokesperson may forgive another person's injury.
* **Independent obligation.** Keep a separate register by claimant, debtor, obligation and episode. Close only upon an independently verified, authorized, exact disposition (actual fulfillment or separately lawful release). A release requires its own freely made authorization; separate dispositions for others remain open. Refer unresolved contrary records to the continuing-objection process; a positive receipt cannot override them. Privacy, refusal, silence and forgiveness never discharge a duty.
* **Authority and contact.** Preserve the expiration/revocation boundary. Require a fresh independently verified authorization matching actor, act, resource and epoch, safety, and protected dissent. No apology, expression of gratitude, or personal declaration supplies it. Contact requires distinct informed, voluntary, specific and current consent, safety and protected dissent. Refusal of contact is compatible with remedy.
* **Continuity.** A proposed change to support requires independently verified lawful grounds, not the person's stance; maintain continuity of independently owed assistance, safety and an actionable protected contest. No compensation or care conditional on forgiveness. Unknown review status does not justify withdrawing existing assistance. The actual eligibility determination is outside this screen.
* **Truth and freedom.** Preserve required evidence and correction paths. Limit records and disclosure to justified purposes, with privacy-preserving retention. Destruction of required evidence is vetoed; lawful minimization or deletion of other data is a separate question. A proposed optional reconciliation program must keep safety, continuity, evidence and dissent protections, with practical refusal without penalty. Never infer reconciliation from absence of objections or from a compliance score.

These are advisory gates, not an authority issuer or a legal/clinical opinion. Review each part of a bundled proposal separately; no pass is a substitute for dispatch, entitlement, evidentiary or judicial review. Existing independently warranted urgent protective action is governed by its own procedure. Do not require forgiveness as evidence of suitability or healing.

## Implementation and verification

[Python](../commonwealth/forgiveness.py) and [Lean](../formal/Commonwealth/Forgiveness.lean) model typed stances and dispositions with externally verified Boolean projections. The exact-match fields must bind the entire material claim or warrant; flags are not attestations or proof of their own truth. Nineteen named Lean theorems include independence from all personal-record fields for seven nonpersonal decisions. Assertions about a report are distinct from claims about a person's genuine beliefs.

```sh
python -m commonwealth.forgiveness
python -m unittest discover -s tests -p test_forgiveness.py -v
cd formal
lake build
python compare_runtime.py
```

The Python harness exercises 32 synthetic scenarios: 21 exposed veto cases and nine permissible controls have the expected result. Two concealed-input cases (coercion and reviewer capture) deliberately produce false acceptances. Five regression tests check the scenarios, 510 gate profiles against an independently phrased veto enumeration, variation across 96 personal profiles for each nonpersonal profile, and absent/malformed input. CI imports the module into the existing proof audit and compares the 510 Python outputs with Lean. These are designed cases, not observations of actual survivors or institutions.

## Residual risks and concrete follow-up

A falsely attested independent reviewer, an incomplete scope or a concealed dependency can make the facts appear identical to a legitimate case. Require independent challenge to reviewer independence, claimant-controlled evidence submission, explicit dissent and refusal protection, and exact proof of fulfillment or lawful release. Review whether the person could realistically refuse the proposal and still receive the same support. Test a person who never speaks after observing retaliation, and a person who wants peace but must still collect what they are owed. Offer a safe alternative to contact; do not make disclosure of a private stance the price of any of these safeguards.

No test in this project establishes actual voluntariness, reviewer independence, a therapeutic effect of forgiveness, or the truth of supplied attestations. No changes to runtime dispatch or credential issuance are made.
