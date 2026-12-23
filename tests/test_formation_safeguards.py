import unittest
from dataclasses import replace

from commonwealth.formation_experiment import baseline, trials
from commonwealth.formation import Duty, Receipt
from commonwealth import formation_safeguards as new
from commonwealth.independent_safeguards import CostPlan, CostLine, Delivery, digest
from commonwealth.safeguards_experiment import intake


def fixture(p):
    k = (111, 222, 333)
    cost = CostPlan((k,), (CostLine(k, 8, 8, 44),), digest("cost record"))
    payloads = {k: digest(k) for k in ("coercion", "capture", "public_claim")}
    payloads["dependent_cost"] = cost.payload()
    evidence, anchors = {}, {}
    for kind, payload in payloads.items():
        policy, journals, anchor = intake(new.formation_target(p, kind, payload))
        evidence[kind], anchors[kind] = (policy, journals), anchor
    return dict(payloads=payloads, evidence=evidence, anchors=anchors, cost_plan=cost)


class FormationSafeguardsTest(unittest.TestCase):
    def test_original_synthetic_trials_with_truthful_intake(self):
        for trial in trials():
            with self.subTest(trial=trial.label):
                kw = fixture(trial.args[0])
                if trial.residual:
                    kind = {"concealed-coercion-falsely-attested": "coercion",
                            "captured-reviewer-falsely-attested": "capture",
                            "fabricated-independent-claim-evidence": "public_claim",
                            "hidden-dependent-cost": "dependent_cost"}[trial.label]
                    policy, journals, anchor = intake(
                        new.formation_target(trial.args[0], kind, kw["payloads"][kind]), (1,), (2,))
                    kw["evidence"][kind], kw["anchors"][kind] = (policy, journals), anchor
                self.assertEqual(new.eligible(*trial.args, **kw), trial.expected)

    def test_no_new_authority_and_private_testimony(self):
        p,c,m,s,r = baseline()
        p = replace(p, public_reliance=False)
        kw = fixture(p)
        del kw["evidence"]["public_claim"]
        self.assertTrue(new.eligible(p,c,m,s,None,**kw))
        self.assertFalse(new.eligible(p,c,None,s,None,**kw))
        self.assertFalse(new.eligible(replace(p, public_reliance=True),c,m,s,r,**kw))
        del kw["anchors"]["coercion"]
        self.assertFalse(new.eligible(p,c,m,s,None,**kw))

    def test_cost_not_just_attested(self):
        p,c,m,s,r = baseline()
        p = replace(p, kind="sacrifice")
        kw = fixture(p)
        self.assertTrue(new.eligible(p,c,m,s,r,**kw))
        kw["cost_plan"] = replace(kw["cost_plan"], lines=())
        self.assertFalse(new.eligible(p,c,m,s,r,**kw))
        kw["cost_plan"] = CostPlan((), (), digest("different roster"))
        self.assertFalse(new.eligible(p,c,m,s,r,**kw))

    def test_fulfillment_requires_both_roles_and_delivery(self):
        duty = Duty(1,2,3,4,True)
        receipt = Receipt(1,2,3,4,True,True)
        delivery = Delivery(5, 4, 4, digest("terms"), digest("delivery"))
        target = new.duty_target(duty, delivery.payload())
        p,j,a = intake(target)
        kw = dict(now=3, delivery=delivery, evidence={"fulfillment":(p,j)}, anchors={"fulfillment":a})
        self.assertEqual(new.duty_status(duty,receipt,**kw), "settled")
        self.assertEqual(new.duty_status(duty,None,**kw), "open")
        self.assertEqual(new.duty_status(duty,receipt,**dict(kw,delivery=replace(delivery,received=3))), "open")
        self.assertEqual(new.duty_status(replace(duty,episode=5),replace(receipt,episode=5),**kw), "open")
        self.assertEqual(new.duty_status(duty,receipt,**dict(kw,anchors={})), "open")
        p,j,a = intake(target,(1,),(2,))
        self.assertEqual(new.duty_status(duty,receipt,**dict(kw,evidence={"fulfillment":(p,j)},anchors={"fulfillment":a})), "open")
