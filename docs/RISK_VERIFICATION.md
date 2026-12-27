# Verification without subordination; accountability for risk

This advisory screen supplements existing identity/authority review, [agency](AGENCY.md), [incidence](INCIDENCE.md), [financial dependence](DEPENDENCE.md) and [witness protection](WITNESS.md). Read [The keeper of names](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/the-keeper-of-names.md), [The arithmetic of power](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/the-arithmetic-of-power.md) and [research evidence](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/risk-verification-evidence.md).

## Credential evidence and correction delivery

Separate verification of a particular identity attribute from lawful authority to disclose it or perform a transaction. The evidence-use check requires exact current scope, valid proof (primary or independently established lawful alternative), active recipient, appropriate limited purpose, clear conflict status, independent review and freedom from discretionary incumbent veto. A pass is evidence usability only. It does not override enhanced review, a lawful restriction, consent, the existing dispatch protocol or emergency protections.

For correction closure freeze an independently verified roster of all recipients of the stale attribute. Bind a scope identifier to the person, exact attribute and correction episode. Mark who remains authorized and who must be delinked. Every listed recipient must provide a verified receipt for that exact scope and advanced revision, either replacing current use with the correction or ending continuing operational access. Receipt order is immaterial; duplicates, wrong status, old revisions, extra or missing recipients, unverified receipts, unresolved contrary evidence and absent independent examination block closure. An empty roster is adequate only when independently established as empty. Retain the earlier version securely wherever required to account for the error; delinking is not erasure. A shared register's own declaration cannot prove inventory completeness. Permit outside challenge, audit receiving systems (including any replicas), and test actual use. No compulsory move or withdrawal of independently owed help follows from an unresolved case.

## Paired risk account

Freeze a roster of (affected cost recipient, scenario, positive probability numerator) tuples before calculation. The scenarios for each recipient are stipulated to be mutually exclusive and exhaustive over a common horizon; verify that assumption and their respective weights independently. We require unique recipient/scenario keys, exact roster coverage, and total weights per recipient equal to a positive shared probability scale. Recipient cost accounts must be disjoint; exclude principal transfers already accounted for elsewhere. For each row supply the two monetary losses in the common unit and a separately warranted ceiling for proposed exposure. Unknown amounts and limits are not zero. No empty population can earn credit through this diagnostic.

Compute the unrounded numerator of total expected savings:
```
(institution_before - institution_after) * scale
  + sum(weight * before) - sum(weight * after)
```
Positive only when the candidate consumes fewer total resources under these exact inputs. Institution costs must be comparable expected costs represented in a common integer monetary unit; use a sufficiently fine fixed unit, document approximation, and do not infer exact real-world probabilities. Prefer interval and stress comparisons where estimates are uncertain. Count each transferred resource burden once. Every candidate worsening and ceiling breach remains visible even if the total is favorable. A breached ceiling vetoes this screen's credit; absence of breach does not settle anyone's rights. Choose justified ceilings before calculating outcomes and allow protected challenge; avoid arbitrary monetization of dignity or safety. Preserve necessary support, and establish nonfinancial effects separately.

Verify a fit between prediction target and actual decision. A spending proxy is not independent evidence of health need; increased risk-adjusted receipts are not evidence that the associated care was delivered. Establish model validation (holdouts, exposure-normalized residuals, calibration, competing outcomes, sensitivity), scope, current basis, independent review, unresolved conflicts, continuity and nonmonetary harms independently. The review flag is a projection of all those gates. A failed assurance leaves computed amounts hypothetical; incomplete cells withhold even the numerical comparison. A pass gives no contract, claim disposition, authority to deny an application or entitlement to compensation.

## Reproduction and limits

[Python](../commonwealth/risk_verification.py) and [Lean](../formal/Commonwealth/RiskVerification.lean) implement the same kernels and finite roster screens. Run:
```sh
python -m commonwealth.risk_verification
python -m unittest discover -s tests -p test_risk_verification.py -v
cd formal
lake build
python ../commonwealth/risk_verification.py --lean Commonwealth.RiskVerification > .lake/RiskVerificationComparison.lean
lake env lean -DwarningAsError=true .lake/RiskVerificationComparison.lean
```

The fixed synthetic study has 39 scenarios: 37 exposed cases (five permissible controls, 32 rejected) and two known false-acceptance residuals (undisclosed recipient and a hidden target mismatch). Eight local regression methods include 128 credential profiles and 4,096 expected-value arithmetic profiles compared with exact fractional arithmetic. The generated Lean comparison contains 1,388 cases: 128 credential, 972 arithmetic, 216 correction and 72 full risk-audit checks. The 20 named Lean theorems cover current scoped evidence, exact correction delivery and missing recipients, noncompensatory limits, unknown inputs and expected-value arithmetic.

None of these tests is a validation of actual credentials, risk probabilities, counterfactuals, affected-party coverage, motive, clinical need or reviewer independence. A colluding registry or hidden choice of target can make two worlds present the same inputs. Preserve an independently examinable route for excluded people and witnesses. The proper remedies are evidence acquisition and safe continuity, not more confident Boolean declarations.
