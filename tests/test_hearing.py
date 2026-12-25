import unittest
from dataclasses import replace
from commonwealth.hearing import Application, Record, Receipt, Reply, examine, matrix, kernel


class OutsideEvidence(unittest.TestCase):
    def setUp(self):
        self.r = Record('choir:concert:1', frozenset({'child', 'driver'}),
                        frozenset({'child', 'driver'}), True, frozenset({'school'}),
                        (frozenset({'clerk', 'fund'}), frozenset({'teacher'})),
                        frozenset({'ombuds'}), 'auditor', frozenset({'auditor', 'trust'}),
                        'appeal', frozenset({'appeal', 'external'}), (), (), (), 12, 15, 2, 1)
        self.a = Application(self.r.scope, (), True, True, True, True, True, 1, 5)
        self.t = Receipt('R17', 'pressure', 'private:empty-chair-photo', 6)
        self.filed = self.r.file(self.t)
        self.ack = replace(self.a, seen=(self.t,))
        self.answer = Reply(self.t, 'auditor', 'pressure', 'Photo sent by organizer', 7, 4)

    def test_unobserved_limit_then_independent_trace(self):
        # Identical visible records with or without an off-record contact.
        self.assertEqual(examine(self.r, self.a), ())
        self.assertIn('assent', examine(replace(self.r, observations=(4,)), self.a))
        self.assertFalse(examine(replace(self.r, observations=(4,)), replace(self.a, confirmed=7)))

    def test_omitted_filer_no_membership_or_motive_field(self):
        self.assertIn('reconcile', examine(self.filed, self.a))
        self.assertIn('open_evidence', examine(self.filed, self.ack))
        changed = replace(self.t, evidence='different')
        self.assertIn('reconcile', examine(self.filed, replace(self.a, seen=(changed,))))
        with self.assertRaises(ValueError):
            self.filed.file(changed)

    def test_reply_conflict_stale_and_reopening(self):
        r = replace(self.filed, replies=(self.answer,))
        self.assertTrue(examine(r, self.ack))
        fresh = replace(self.ack, confirmed=10)
        self.assertFalse(examine(r, fresh))
        self.assertTrue(examine(r, replace(fresh, scope='another')))
        self.assertTrue(examine(r, replace(fresh, disclosed=False)))
        for bad in (dict(reason=''), dict(auditor='school'), dict(result='open'),
                    dict(event=0), dict(delivered=11), dict(delivered=4)):
            self.assertTrue(examine(replace(r, replies=(replace(self.answer, **bad),)), fresh))
        contrary = replace(self.answer, result='explained', event=0)
        self.assertTrue(examine(replace(r, replies=(self.answer, contrary)), fresh))
        self.assertTrue(examine(r.file(Receipt('R18', 'control', 'trust-deed', 12)), fresh))

    def test_auditor_can_be_challenged(self):
        t = Receipt('O', 'control', 'appointment letter', 6)
        r = self.r.file(t)
        a = replace(self.a, seen=(t,))
        found = Reply(t, 'appeal', 'control', 'common employer', 7)
        self.assertIn('open_evidence', examine(replace(r, replies=(found,)), a))
        cleared = replace(found, result='explained', reason='different employer confirmed')
        self.assertFalse(examine(replace(r, replies=(cleared,)), a))
        self.assertTrue(examine(replace(r, replies=(replace(cleared, auditor='auditor'),)), a))
        self.assertTrue(examine(replace(r, replies=(cleared,), appeal=frozenset({'appeal', 'trust'})), a))
        for actor in ('school', 'clerk', 'teacher', 'fund', 'ombuds'):
            self.assertIn('independence', examine(replace(self.r, audit=frozenset({'auditor', actor})), self.a))
        self.assertTrue(examine(replace(self.r, reviewers=()), self.a))

    def test_challenged_appeal_officer_must_recuse(self):
        t = Receipt('Z', 'control', 'letter', 6, frozenset({'external'}))
        r = self.r.file(t)
        reply = Reply(t, 'appeal', 'explained', 'no conflict claimed', 7)
        a = replace(self.a, seen=(t,))
        self.assertIn('independence', examine(replace(r, replies=(reply,)), a))
        changed = replace(r, appeal_officer='other', appeal=frozenset({'other'}),
                          replies=(replace(reply, auditor='other'),))
        self.assertFalse(examine(changed, a))

    def test_route_for_each_person_and_off_list(self):
        for change in (dict(open_intake=False), dict(usable=frozenset({'child'})),
                       dict(affected=frozenset()), dict(deadline=12), dict(wait=-1)):
            self.assertTrue(examine(replace(self.r, **change), self.a))

    def test_unconditional_refusal(self):
        self.assertEqual(examine(self.filed, replace(self.a, yes=False)), ('declined',))

    def test_finite_oracle(self):
        rows = list(matrix())
        self.assertEqual(len(rows), 1205)
        for row in rows:
            last, confirmed, wait = row[-3:]
            self.assertEqual(kernel(*row), all(row[:10]) and
                             (not last or confirmed - last > wait))

    def test_reported_event_restarts_wait_even_after_reply(self):
        # No independent trace. The reply precedes both votes. Only the
        # sustained event date, not the older reported date, blocks tick 8.
        answer = replace(self.answer, event=6)
        r = replace(self.filed, replies=(answer,))
        self.assertEqual(examine(r, replace(self.ack, confirmed=8)), ('assent',))
        self.assertFalse(examine(r, replace(self.ack, confirmed=9)))

    def test_contest_time_after_explanation(self):
        # No new influence finding or need to reconfirm. The whole reply
        # window must nevertheless elapse while the decision is reversible.
        reply = replace(self.answer, result='explained', event=0, delivered=11)
        r = replace(self.filed, replies=(reply,))
        self.assertEqual(examine(r, self.ack), ('time',))
        self.assertFalse(examine(replace(r, now=13), self.ack))
        self.assertTrue(examine(replace(r, now=15), self.ack))
