from dataclasses import replace
from unittest import TestCase
from commonwealth.outcome_review import Review
from commonwealth.scoped_receipt import Claim, Evidence, origins, still_owed

q = Claim(6, 2, 'p1', 'trip1', 'arrived')
r = Review(6, 2, True, True, True, True, False, False, True)
e = Evidence(q, 'intake', 'page 3', True)


class ScopeTests(TestCase):
    def test_reprints(self):
        copies = [replace(e, locator=str(i)) for i in range(1000)]
        self.assertEqual(origins(q, copies), {'intake'})
        self.assertTrue(still_owed('delivered', q, replace(r, independent=False), copies))

    def test_substitutions(self):
        for k, v in [('person','p2'), ('event','trip2'), ('outcome','boarded'),
                     ('key',5), ('revision',1), ('revision',2.0), ('person','')]:
            other = replace(e, claim=replace(q, **{k:v}))
            self.assertTrue(still_owed('delivered', q, r, [other]))

    def test_missing(self):
        for x in [None, replace(e, origin=' '), replace(e, locator=''), replace(e, verified=1)]:
            self.assertTrue(still_owed('delivered', q, r, [x]))

    def test_review_controls(self):
        self.assertFalse(still_owed('delivered', q, r, [e]))
        for change in [dict(disputed=True), dict(standing=False), dict(harm_open=True)]:
            self.assertTrue(still_owed('delivered', q, replace(r, **change), [e]))
        self.assertTrue(still_owed('delivered', replace(q, revision=3), r, [e]))
        self.assertTrue(still_owed('delivered', q, r, []))
