from dataclasses import replace
import unittest

from commonwealth.chilling import Probe
from commonwealth.futility import Case, Event, replay, advance, checked_probe, assess, cases


class FutilityTests(unittest.TestCase):
    def setUp(self):
        self.c = Case('route', 'A', 10, 20, 3, 30, frozenset({'map'}))
        self.good = Event(17, 'answer', 'A', 'route', True, reason='Stop retained after access review')
        self.offer = Event(11, 'refer', 'A', 'B')
        self.take = Event(12, 'accept', 'B', verified=True)
        self.probe = Probe('route', 20, 'test', frozenset({'external'}),
                           frozenset({'outside'}), True, True, True)

    def test_delay_by_activity(self):
        empty = replay(self.c, (), 17)
        self.assertTrue(empty.intervene)
        self.assertFalse(replay(self.c, (), 16).intervene)
        self.assertEqual(empty, replay(self.c, (Event(11, 'ack', 'A'),)*100, 17))
        self.assertTrue(replay(self.c, (self.good,), 17).useful)
        self.assertFalse(replay(self.c, (replace(self.good, at=18),), 18).useful)

    def test_referral_without_acceptance(self):
        self.assertEqual(replay(self.c, (self.offer,), 13).owner, 'A')
        for change in (dict(actor='C'), dict(verified=False)):
            out = replay(self.c, (self.offer, replace(self.take, **change)), 13)
            self.assertEqual(out.owner, 'A')
            self.assertIn('failed_handoff', out.flags)
        self.assertTrue(replay(self.c, (self.offer, self.offer), 13).intervene)

    def test_capable_successor_and_original_clock(self):
        chain = (self.offer, self.take)
        self.assertEqual(replay(self.c, chain, 13).owner, 'B')
        self.assertTrue(replay(self.c, chain, 17).intervene)
        self.assertIn('wrong_owner', replay(self.c, chain+(self.good,), 17).flags)
        out = replay(self.c, chain+(replace(self.good, actor='B'),), 17)
        self.assertTrue(out.useful)
        self.assertFalse(out.intervene)
        for change in (dict(filed=12), dict(cutoff=22), dict(budget=60)):
            with self.assertRaises(ValueError):
                advance(self.c, chain, replace(self.c, **change), chain)
        with self.assertRaises(ValueError):
            advance(self.c, chain, self.c, (self.take,))

    def test_return_to_sender(self):
        seq = (self.offer, self.take, Event(13, 'refer', 'B', 'A'),
               Event(14, 'accept', 'A', verified=True))
        out = replay(self.c, seq, 14)
        self.assertEqual(out.owner, 'B')
        self.assertIn('cycle', out.flags)

    def test_burden_survives_transfer(self):
        req = Event(10, 'request', 'A', 'survey', True, 20, 'changed crossing')
        seq = (req, self.offer, self.take)
        new = replace(req, at=13, actor='B', ref='notice', minutes=10)
        self.assertFalse(replay(self.c, seq+(new,), 13).intervene)
        for change, flag in ((dict(minutes=11), 'burden'), (dict(ref='map'), 'repeat'),
                             (dict(ref='survey'), 'repeat'), (dict(verified=False), 'unsupported_request')):
            out = replay(self.c, seq+(replace(new, **change),), 13)
            self.assertIn(flag, out.flags)

    def test_no_contact_is_not_resolution(self):
        for kind in ('silence', 'stop_contact'):
            out = replay(replace(self.c, owed=True), (Event(15, kind, 'resident'),), 20)
            self.assertTrue(out.intervene and out.pending)
            self.assertFalse(out.useful)

    def test_wrong_answer_or_pending_challenge(self):
        for change in (dict(ref='another'), dict(reason=' '), dict(verified=False)):
            self.assertFalse(replay(self.c, (replace(self.good, **change),), 17).useful)
        for extra in (self.good, Event(18, 'challenge', 'driver')):
            self.assertIn('contested', replay(self.c, (self.good, extra), 19).flags)

    def test_promised_and_late_repair(self):
        seq = (Event(13, 'promise', 'A', 'route'), self.good)
        delivery = Event(20, 'delivery', 'inspector', 'route', True)
        self.assertTrue(replay(self.c, seq, 20).pending)
        self.assertFalse(replay(self.c, seq+(delivery,), 20).pending)
        late = replay(self.c, seq+(replace(delivery, at=21),), 21)
        self.assertFalse(late.pending)
        self.assertIn('late_delivery', late.flags)
        for change in (dict(verified=False), dict(ref='other')):
            self.assertTrue(replay(self.c, seq+(replace(delivery, **change),), 20).pending)

    def test_route_check_only_restricts(self):
        self.assertTrue(checked_probe(self.probe, self.c, (self.good,)).answered)
        self.assertFalse(checked_probe(self.probe, self.c, (self.offer,)).answered)
        self.assertFalse(checked_probe(self.probe, replace(self.c, owed=True), (self.good,)).answered)
        for change in (dict(scope='other'), dict(answered=False)):
            self.assertFalse(checked_probe(replace(self.probe, **change), self.c, (self.good,)).answered)

    def test_burden_cannot_disappear(self):
        req = Event(12, 'request', 'A', 'new', True, 0, 'need the date')
        self.assertIn('unpriced_request', replay(self.c, (req,), 12).flags)
        seq = (Event(11, 'stop_contact', 'driver'), replace(req, minutes=5))
        self.assertIn('unwanted_request', replay(self.c, seq, 12).flags)

    def test_grid(self):
        rows = list(cases())
        self.assertEqual(len(rows), 576)
        for row in rows:
            s, c, o, w, d, r, b, k, n, _ = row
            valid = s and r <= min(n, k-b)
            expected = any((c, o, not valid and n >= k-b, w and not d and n >= k))
            self.assertEqual(assess(*row), (valid, expected, w and not d))

    def test_pending_before_cutoff_blocks_positive_probe(self):
        # Timely response, no intervention yet, performance still due.
        c = replace(self.c, owed=True)
        probe = replace(self.probe, tick=18)
        out = replay(c, (self.good,), probe.tick)
        self.assertTrue(out.useful and out.pending)
        self.assertFalse(out.intervene)
        self.assertFalse(checked_probe(probe, c, (self.good,)).answered)
        delivered = Event(18, 'delivery', 'inspector', 'route', True)
        self.assertTrue(checked_probe(probe, c, (self.good, delivered)).answered)
