import unittest
import json
from pathlib import Path
from dataclasses import replace
from itertools import product
from commonwealth.answerability_experiment import run, ticket, receipt
from commonwealth.effective_answerability import (
    assess, backlog, mandate_matches, Request, Mandate, CRITICAL, UNKNOWN, ROUTINE,
)


class AnswerabilityTests(unittest.TestCase):
    def screen(self, rows, ds=(), **kwargs):
        return assess(rows, ds, **({"now":2,"capacity":10,"reserved":0,
                                   "intake_verified":True,"proposed":0}|kwargs))

    def test_adversarial_controls_and_residuals(self):
        rows = run()
        published = Path(__file__).resolve().parents[1] / "examples/answerability-results.json"
        self.assertEqual(rows, json.loads(published.read_text(encoding="utf-8")))
        for r in rows:
            with self.subTest(r=r["case"]):
                self.assertEqual(r["matched"], not r["residual"])
        self.assertEqual(len([r for r in rows if r["residual"]]), 2)

    def test_exhaustive_capacity_conservation(self):
        for b,g,c in product(range(8),repeat=3):
            self.assertEqual(backlog(b,g,c)+min(b+g,c),b+g)
            if g>c:
                self.assertGreater(backlog(b,g,c),b)

    def test_exhaustive_queue_prefix_and_conservation(self):
        for levels in product(range(3),repeat=3):
            rows = [ticket(i,cost=i+1,level=level) for i,level in enumerate(levels)]
            for cap,reserve in product(range(8),range(4)):
                r = self.screen(rows,capacity=cap,reserved=reserve)
                order = sorted(rows,key=lambda x:(x.priority,x.received,x.id))
                self.assertEqual(r["pending"],[x.id for x in order])
                self.assertEqual(r["planned"]+r["deferred"],r["pending"])
                self.assertLessEqual(r["planned_work"],max(0,cap-reserve))
                self.assertEqual(r["retained"],[0,1,2])
                self.assertEqual("oversight-saturated" in r["blockers"],reserve+6>cap)
                if r["deferred"]:
                    cost = next(x.work for x in rows if x.id==r["deferred"][0])
                    self.assertGreater(r["planned_work"]+cost,max(0,cap-reserve))

    def test_exhaustive_disposition_flags(self):
        r = ticket(0,level=CRITICAL)
        for independent,reviewed,verified,addressed,adverse in product((False,True),repeat=5):
            d = receipt(r,independent=independent,reviewed=reviewed,verified=verified,
                        addressed=addressed,adverse=adverse)
            self.assertEqual(not self.screen([r],[d])["material_pending"],
                             independent and reviewed and verified and addressed and not adverse)

    def test_priority_cannot_downgrade_unverified(self):
        rows = [ticket(0),ticket(1,triage=False),ticket(2,level=CRITICAL)]
        self.assertEqual(self.screen(rows)["pending"],[2,1,0])

    def test_duplicate_ids_rejected_even_with_distinct_payload(self):
        r = ticket(1)
        with self.assertRaises(ValueError):
            self.screen([r,replace(r,payload=12)])

    def test_no_orphan_disposition(self):
        with self.assertRaises(ValueError):
            self.screen([], [receipt(ticket(1))])

    def test_numeric_and_boolean_types(self):
        for x in (True,1.5,-1,"1"):
            with self.assertRaises(ValueError):
                self.screen([],capacity=x)
        with self.assertRaises(ValueError):
            self.screen([replace(ticket(1),work=0)])
        with self.assertRaises(ValueError):
            self.screen([],intake_verified=1)

    def test_pending_survives_zero_budget(self):
        r = self.screen([ticket(1,level=UNKNOWN)],capacity=0)
        self.assertEqual(r["retained"],[1])
        self.assertEqual(r["planned"],[])
        self.assertEqual(r["material_pending"],[1])

    def test_provenance_claim_specific_and_incomplete(self):
        r = self.screen([ticket(1),ticket(2,claim=2),ticket(3,domain=None)])
        self.assertEqual(r["coverage"][1],{"roots":[7],"domains":[9],"unresolved":[3]})
        self.assertEqual(r["coverage"][2],{"roots":[7],"domains":[9],"unresolved":[]})

    def test_expansion_demand_and_existing_hold(self):
        from commonwealth.frontier_warrant import Review, Live, Target
        from commonwealth.effective_answerability import assess_frontier_expansion
        t = Target("r","artifact","policy","context",frozenset({"tools"}))
        v = Review(t,"dev","audit","office",1,3,0,t.capabilities,*([True]*8))
        live = Live(t,2,0,False,True,False)
        result = assess_frontier_expansion(v,live,[],[],capacity=10,reserved=8,
                                           proposed=3,intake_verified=True)
        self.assertEqual(result,("stay-active","expansion-demand-unfunded"))
        live = replace(live,stay=False)
        self.assertEqual(assess_frontier_expansion(v,live,[],[],capacity=10,
                         reserved=8,proposed=2,intake_verified=True),())
        self.assertIn("expansion-demand-unknown",self.screen([],proposed=None)["blockers"])

    def test_authority_exact_epoch_and_time(self):
        q = Request(1,2,3,4)
        m = Mandate(q,1,4,True)
        for tick,epoch,field in product(range(5),range(4,6),range(4)):
            req = [q,replace(q,holder=2),replace(q,action=3),replace(q,target=4)][field]
            self.assertEqual(mandate_matches(req,m,tick,epoch),field==0 and epoch==4 and 1<=tick<4)


if __name__=="__main__":
    unittest.main()
