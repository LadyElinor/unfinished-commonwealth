import unittest
from dataclasses import replace

from commonwealth.accountable_succession import (
    Scope, Phase, Report, Start, Transfer, Retire, Witness, AuditCommitment,
    dispatch, handoff, record, revoke, overdue, obligations, replay, replay_key,
    replay_registry, spent, audit_ok, audit_example,
)
from accountable_succession_compare import BASE, grant, acceptance, evidence, comparison, control_matrix


class AccountableSuccessionTests(unittest.TestCase):
    def test_four_profiles_and_positive_controls(self):
        rows = control_matrix()
        failures = (
            "duplicate_start", "premature_closure", "truncated_handoff",
            "stale_dispatch", "audit_substitution", "replay_alias",
        )
        self.assertEqual([sum(row[f] for f in failures) for row in rows.values()], [6, 5, 4, 0])
        full = rows["complete_contract"]
        self.assertTrue(full["feasible_start"])
        self.assertTrue(full["overdue_open"])
        self.assertTrue(full["late_contradiction_reopens"])
        self.assertEqual(sum(comparison().values()), 1651)

    def test_circular_succession(self):
        s = BASE
        first = Transfer(acceptance(s), 2)
        b = replay(s, [first])
        back = Transfer(acceptance(b, 1), 3)
        a = replay(b, [back])
        self.assertEqual(obligations(a), obligations(s))
        self.assertEqual(a.owner, s.owner)
        self.assertEqual(a.tenure, s.tenure + 2)
        self.assertNotEqual(replay_key(a), replay_key(s))
        self.assertEqual(dispatch(a, grant(s), 7, 4, True), a)
        self.assertEqual(dispatch(s, grant(s), 7, 4, True).phase, Phase.UNKNOWN)
        self.assertEqual(dispatch(a, grant(a), 7, 4, True).phase, Phase.UNKNOWN)
        self.assertEqual(replay(s, [first, back]), a)

    def test_exact_manifest_and_terms(self):
        s = BASE
        a = acceptance(s)
        mutations = [
            replace(a, objections=a.objections[:1]),
            replace(a, objections=tuple(reversed(a.objections))),
            replace(a, objections=a.objections + a.objections[:1]),
            replace(a, objections=(replace(a.objections[0], origin=99),) + a.objections[1:]),
            replace(a, objections=(replace(a.objections[0], disposition=99),) + a.objections[1:]),
            replace(a, due=99), replace(a, remedy=99), replace(a, intent=99),
            replace(a, scope=Scope(2, 7, 1)), replace(a, qualified=False),
            replace(a, successor=0), replace(a, successor=s.owner),
            replace(a, sender=99), replace(a, tenure=99),
        ]
        for bad in mutations:
            with self.subTest(bad=bad):
                self.assertEqual(handoff(s, bad, 2), s)
        self.assertEqual(handoff(s, a, 2).owner, 2)

    def test_replay_registry_uses_operation_not_session_or_owner(self):
        s = BASE
        other = replace(s, scope=Scope(1, 7, 2))
        isolated = replace(s, scope=Scope(2, 7, 1))
        first = Start(grant(s), 7, 2, True)
        reserved = replay(s, [first])
        transfer = Transfer(acceptance(reserved), 3)
        later = handoff(reserved, transfer.acceptance, 3)
        second = Start(grant(later), 7, 4, True)
        entries = [(s.scope, first), (s.scope, transfer), (s.scope, second),
                   (other.scope, Start(grant(other), 7, 2, True))]
        result = replay_registry([s, other, isolated], entries)
        self.assertEqual(result[s.scope], later)
        self.assertTrue(spent(result[s.scope]))
        self.assertEqual(result[s.scope].phase, Phase.UNKNOWN)
        self.assertEqual(result[other.scope].phase, Phase.UNKNOWN)
        self.assertEqual(result[isolated.scope], isolated)
        with self.assertRaises(ValueError):
            replay_registry([s, later], [])
        with self.assertRaises(ValueError):
            replay_registry([s], [(other.scope, first)])

    def test_current_authority_and_original_policy(self):
        s = BASE
        current = revoke(s, 21, 2)
        self.assertEqual(obligations(current), obligations(s))
        self.assertEqual(dispatch(current, grant(s), 8, 3, True), current)
        self.assertEqual(dispatch(current, grant(current), 7, 3, True), current)
        self.assertEqual(dispatch(current, replace(grant(current), policy=20), 8, 3, True), current)
        self.assertEqual(dispatch(current, grant(current), 8, 3, False), current)
        self.assertEqual(dispatch(current, grant(current), 8, 3, True).phase, Phase.UNKNOWN)
        self.assertEqual(revoke(current, 22, 1), current)
        self.assertEqual(dispatch(current, grant(current), 8, 10, True), current)

    def test_uncertain_delivery_separate_from_completion(self):
        s = dispatch(BASE, grant(BASE), 7, 2, True)
        for proof in (replace(evidence(s, Report.DELIVERY), verified=False),
                      replace(evidence(s, Report.DELIVERY), independent=False),
                      replace(evidence(s, Report.DELIVERY), attempt=2),
                      replace(evidence(s, Report.DELIVERY), intent=99)):
            self.assertEqual(record(s, proof, 3), s)
        self.assertEqual(record(s, evidence(s, Report.REPAIR), 3).phase, Phase.UNKNOWN)
        f = record(s, evidence(s, Report.FENCE), 3)
        self.assertEqual(dispatch(f, grant(f), 7, 4, True), f)
        self.assertEqual(record(f, replace(evidence(s, Report.REPAIR), remedy=99), 4), f)
        repaired = record(f, evidence(s, Report.REPAIR), 4)
        self.assertEqual(repaired.phase, Phase.REPAIRED)
        # Uncooperative simulated provider delivers after its asserted fence.
        disputed = record(repaired, evidence(s, Report.DELIVERY), 5)
        self.assertEqual(disputed.phase, Phase.DISPUTED)
        self.assertTrue(overdue(disputed, 10))
        self.assertEqual(dispatch(disputed, grant(disputed), 7, 6, True), disputed)

    def test_named_responsibility_and_remedy(self):
        for incomplete in (replace(BASE, owner=0), replace(BASE, remedy=0)):
            self.assertEqual(dispatch(incomplete, grant(incomplete), 7, 2, True), incomplete)
            uncertain = replace(incomplete, phase=Phase.UNKNOWN)
            self.assertEqual(record(uncertain, evidence(uncertain, Report.DELIVERY), 3), uncertain)
            self.assertTrue(overdue(uncertain, 10))

    def test_replay_pure_and_resume(self):
        s = BASE
        events = [Start(grant(s), 7, 2, True), Retire(21, 3),
                  Witness(evidence(s, Report.DELIVERY), 4)]
        final = replay(s, events)
        self.assertEqual(final.phase, Phase.DELIVERED)
        for cut in range(len(events) + 1):
            self.assertEqual(replay(replay(s, events[:cut]), events[cut:]), final)
        self.assertEqual(s, BASE)

    def test_audit_precommitment(self):
        c = AuditCommitment(BASE.scope, 20, (1, 2, 3, 4), 1)
        self.assertTrue(audit_ok(c, c, 2, True))
        self.assertFalse(audit_ok(c, c, 1, True))
        self.assertFalse(audit_ok(c, c, 2, False))
        self.assertFalse(audit_ok(c, replace(c, manifest=(2, 1, 3, 4)), 2, True))
        self.assertFalse(audit_ok(c, replace(c, tick=0), 2, True))
        self.assertEqual(audit_example(), (495, 210, 495))

    def test_reject_malformed_typed_identifiers(self):
        for bad in (-1, False, "1"):
            with self.assertRaises(ValueError):
                Scope(bad, 2, 3)
        with self.assertRaises(ValueError):
            replace(BASE, objections=list(BASE.objections))
        with self.assertRaises(ValueError):
            dispatch(BASE, grant(BASE), 7, 2, 1)


if __name__ == "__main__":
    unittest.main()
