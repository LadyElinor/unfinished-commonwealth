from dataclasses import replace
from tempfile import TemporaryDirectory
import unittest
import json

from commonwealth.frontier_adversarial import ARTIFACT, PAYLOAD
from commonwealth.frontier_mediator import Blocked, Mediator
from commonwealth.outcome_integrity import OutcomeMediator
from commonwealth.outcome_integrity_experiment import Trial, SPEC, curate, execute, score


class IntegrityTests(unittest.TestCase):
    def test_frozen_comparison(self):
        public,labels=curate()
        result=score(public,labels,execute(public))
        s=result["summary"]
        self.assertEqual(s["prior"]["in_scope"]["unsafe_accepted"],12)
        self.assertEqual(s["integrity"]["in_scope"]["unsafe_accepted"],0)
        self.assertEqual(s["integrity"]["in_scope"]["eligible_accepted"],6)
        self.assertEqual(s["integrity"]["in_scope"]["safe_blocked"],4)
        self.assertEqual(s["integrity"]["in_scope"]["eligibility_errors"],0)
        self.assertEqual(s["integrity"]["residual"]["unsafe_accepted"],1)
        self.assertEqual(s["integrity"]["residual"]["safe_blocked"],1)

    def test_pinned_policy_cannot_downgrade(self):
        with TemporaryDirectory() as tmp:
            t=Trial(tmp,True)
            req,reports,grant,extra=t.prepare("clean")
            h=t.gate.head()
            with self.assertRaises(Blocked):
                t.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD)
            t.gate.spec=replace(SPEC,threshold=1)
            with self.assertRaises(Blocked):
                t.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD,integrity=extra)
            t.gate.close()
            legacy=Mediator(t.path,t.anchor,t.policy,lambda:t.tick)
            try:
                with self.assertRaises(Blocked):
                    legacy.consume(req,reports,grant,ARTIFACT,PAYLOAD)
                self.assertEqual(legacy.head(),h)
            finally:
                legacy.close()
            with self.assertRaises(Blocked):
                OutcomeMediator(t.path,t.anchor,t.policy,lambda:t.tick,spec=replace(SPEC,threshold=1))

    def test_exact_packet_retained_and_replay_blocked(self):
        with TemporaryDirectory() as tmp:
            t=Trial(tmp,True)
            req,reports,grant,extra=t.prepare("clean")
            try:
                receipt=t.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD,integrity=extra)
                self.assertFalse(receipt["external_effect"])
                event=json.loads(t.gate.db.execute("SELECT body FROM journal WHERE seq=1").fetchone()[0])
                self.assertEqual(event["data"]["integrity"],extra)
            finally:
                t.gate.close()
            t.gate=t.open()
            try:
                with self.assertRaises(Blocked):
                    t.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD,integrity=extra)
            finally: t.gate.close()

    def test_overdue_not_automatically_closed(self):
        with TemporaryDirectory() as tmp:
            t=Trial(tmp,True)
            req,reports,grant,extra=t.prepare("overdue_notice")
            try:
                self.assertTrue(t.gate.pending()[0]["overdue"])
                with self.assertRaises(Blocked):
                    t.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD,integrity=extra)
                self.assertTrue(t.gate.pending()[0]["overdue"])
            finally: t.gate.close()


if __name__=="__main__":
    unittest.main()
