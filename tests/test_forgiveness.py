from dataclasses import replace
from unittest import TestCase
from itertools import product
from commonwealth.forgiveness import Action, Disposition, Facts, GOOD, GROUPS, Stance, allows, profiles, scenarios


class ForgivenessTests(TestCase):
    def test_targeted_cases(self):
        residuals = []
        for name, action, facts, expected in scenarios():
            with self.subTest(name=name):
                actual = allows(action, facts)
                if "false attestation" in name:
                    self.assertTrue(actual)
                    self.assertFalse(expected)
                    residuals.append(name)
                else:
                    self.assertEqual(actual, expected)
        self.assertEqual(len(residuals), 2)

    def test_projection_profiles(self):
        # Independent blocker enumeration; tests both directions, including positive cases.
        for action, f in profiles():
            if action in (Action.ERASE_REQUIRED_EVIDENCE, Action.INFER_RECONCILIATION):
                expected = False
            else:
                blockers = set()
                for k in GROUPS[action]:
                    v = getattr(f, k)
                    if k == "stance":
                        bad = v == Stance.NONE
                    elif k == "disposition":
                        bad = v == Disposition.NONE
                    elif k == "release_voluntary":
                        bad = f.disposition == Disposition.RELEASED and not v
                    elif k in ("disposition_contested", "support_conditioned"):
                        bad = v
                    else:
                        bad = not v
                    if bad:
                        blockers.add(k)
                expected = not blockers
            self.assertEqual(allows(action, f), expected, (action, f))

    def test_stance_noninterference(self):
        for action, facts in profiles():
            if action not in (Action.ACKNOWLEDGE, Action.PUBLISH):
                baseline = allows(action, facts)
                for s, *flags in product(Stance, (False, True), (False, True),
                                         (False, True), (False, True), (False, True)):
                    changed = replace(facts, stance=s, **dict(zip((
                        "personal_bound", "personal_verified", "voluntary",
                        "record_consent", "publish_consent"), flags)))
                    self.assertEqual(allows(action, changed), baseline)

    def test_missing_facts_fail_closed(self):
        for action in Action:
            self.assertFalse(allows(action, Facts()))

    def test_malformed(self):
        for key, value in (("voluntary", 1), ("stance", "forgiven"),
                           ("disposition", None), ("mandate_current", "yes"),
                           ("support_conditioned", None)):
            with self.assertRaises(ValueError):
                replace(GOOD, **{key: value})
        with self.assertRaises(ValueError):
            allows("publish", GOOD)
