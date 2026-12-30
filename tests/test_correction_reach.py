import unittest
from dataclasses import replace
from commonwealth.correction_reach import Edge, Receipt, review_graph, reform_held, experiment

class CorrectionReachTest(unittest.TestCase):
    def setUp(self):
        self.ok = Receipt(2, True, True, "upheld_on_other_evidence", True, False)

    def test_material_transitive_cycle_and_unknown(self):
        edges = [Edge("a","b","material"), Edge("b","c","material"),
                 Edge("c","a","material"), Edge("a","d","citation"), Edge("c","e","unknown")]
        r = review_graph("a",2,edges,{"a":self.ok,"b":self.ok})
        self.assertEqual(r["required"], ["a","b","c"])
        self.assertEqual(r["outstanding"], ["c"])
        self.assertEqual(r["unresolved_leads"], [["c","e"]])
        self.assertEqual(r["automatically_invalidated"], [])

    def test_receipt_mutations_fail(self):
        for kw in (dict(revision=1), dict(notified=None), dict(independent_review=False),
                   dict(disposition="pending"), dict(outcome_observed=None), dict(unresolved_objection=True),
                   dict(unresolved_objection=None), dict(outcome_observed=1)):
            with self.subTest(kw=kw):
                self.assertFalse(replace(self.ok, **kw).closed(2))
        self.assertTrue(self.ok.closed(2))

    def test_independent_basis_not_revoked(self):
        r = review_graph("a",2,[Edge("a","b","material")],{"a":self.ok,"b":self.ok})
        self.assertTrue(r["ready_for_scope_review"])
        self.assertFalse(r["graph_completeness_established"])
        self.assertEqual(r["automatically_invalidated"], [])

    def test_unknown_not_clearance(self):
        r = review_graph("a",2,[Edge("a","b","unknown")],{"a":self.ok})
        self.assertTrue(r["known_scope_receipts_complete"])
        self.assertFalse(r["ready_for_scope_review"])

    def test_reform_each_missing_or_false(self):
        values = dict(function_mapped=True,replacement_usable=True,independent_followup=True,
                      protected_dissent=True,observed_outcome=True)
        self.assertTrue(reform_held(**values))
        for key in values:
            for bad in (False,None,1):
                self.assertFalse(reform_held(**(values | {key:bad})))

    def test_factorial_and_scripted_gaps(self):
        rows = experiment()
        self.assertEqual(len(rows),32)
        self.assertEqual(sum(r["reform_certifiable"] for r in rows),2)
        self.assertEqual(sum(r["scripted_public_private_gap"] for r in rows),8)
        self.assertEqual(sum(r["scripted_function_continues"] for r in rows),16)

    def test_bad_edge(self):
        with self.assertRaises(ValueError):
            review_graph("a",2,[Edge("a","b","rumor")],{})
