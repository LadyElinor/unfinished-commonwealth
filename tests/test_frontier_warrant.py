from dataclasses import replace
from itertools import product
from unittest import TestCase
from commonwealth.frontier_warrant import Target, Review, Live, assess, eligible_for_review

class FrontierWarrantTests(TestCase):
    def setUp(self):
        self.target = Target("v1", "digest-a", "p1", "isolated-review", frozenset({"network", "tool-use"}))
        self.review = Review(self.target, "lab", "audit", "office", 4, 10, 2,
                             self.target.capabilities, *([True] * 8))
        self.live = Live(self.target, 5, 2, False, False, False)

    def test_clean_screen_is_local_only(self):
        self.assertTrue(eligible_for_review(self.review, self.live))

    def test_exact_binding(self):
        for field, value in (("revision", "v2"), ("artifact", "digest-b"), ("policy", "p2"),
                             ("context", "production"), ("capabilities", frozenset({"network"}))):
            with self.subTest(field=field):
                self.assertIn("target-mismatch", assess(self.review, replace(self.live, target=replace(self.target, **{field: value}))))

    def test_expiry_and_future(self):
        for tick in [3, 10, 11]:
            self.assertIn("expired-or-future", assess(self.review, replace(self.live, now=tick)))
        self.assertEqual(assess(self.review, replace(self.live, now=4)), ())

    def test_incident_blocks_old_review_even_after_closure(self):
        updated = replace(self.live, incident_epoch=3)
        self.assertIn("incident-epoch-mismatch", assess(self.review, updated))
        self.assertTrue(eligible_for_review(replace(self.review, incident_epoch=3, checked_at=5), updated))
        self.assertFalse(eligible_for_review(replace(self.review, incident_epoch=3), replace(updated, unresolved_material_incident=True)))

    def test_roles_and_coverage(self):
        for r in [replace(self.review, assessor="lab"), replace(self.review, authority="audit"),
                  replace(self.review, tested=frozenset({"network"}))]:
            self.assertFalse(eligible_for_review(r, self.live))

    def test_no_benchmark_substitution_or_override(self):
        names = ("benchmark_pass", "original_evidence", "independent_funding",
                 "publish_adverse", "conflicts_checked", "monitor_and_stop_tested",
                 "protected_objection", "authority_current")
        for values in product((False, True), repeat=len(names)):
            r = replace(self.review, **dict(zip(names, values)))
            for incident, stay, objection in product((False, True), repeat=3):
                live = replace(self.live, unresolved_material_incident=incident, stay=stay,
                               unresolved_material_objection=objection)
                self.assertEqual(eligible_for_review(r, live), all(values) and not (incident or stay or objection))

    def test_invalid_ticks_and_identifiers(self):
        for live in [replace(self.live, now=True), replace(self.live, incident_epoch=-1),
                     replace(self.live, target=replace(self.target, artifact=" "))]:
            with self.assertRaises(ValueError):
                assess(self.review, live)
