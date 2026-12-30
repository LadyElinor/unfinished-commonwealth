from dataclasses import replace
from itertools import product
from unittest import TestCase
from commonwealth.durable_delivery import PHASES
from commonwealth.scoped_receipt import Claim, Evidence
from commonwealth.outcome_review import Review
from commonwealth.semiotic_constitution import Item, Kind, owed

q = Claim(1, 2, 'child-a', 'monday', 'arrived-before-bell')
r = Review(1, 2, True, True, True, True, False, False, True)
proof = Evidence(q, 'school', 'roll-7', True)
receipt = Item(Kind.RECEIPT, proof)


class ConstitutionTests(TestCase):
    def test_grid(self):
        total = closed = 0
        for phase, kind, bits in product(PHASES, Kind, product((False, True), repeat=7)):
            current = Review(1, 2, *bits)
            actual = owed(phase, q, current, [Item(kind, proof)])
            expected = (phase in ('delivered', 'repaired') and kind is Kind.RECEIPT
                        and bits[:6] == (True, True, True, True, False, False))
            self.assertEqual(actual, not expected, (phase, kind, bits))
            total += 1
            closed += not actual
        self.assertEqual((total, closed), (3840, 4))

    def test_laundering(self):
        paper = [Item(k, proof) for k in Kind if k is not Kind.RECEIPT] * 250
        self.assertTrue(owed('delivered', q, r, paper))
        self.assertFalse(owed('delivered', q, r, paper + [receipt]))
        self.assertTrue(owed('delivered', q, replace(r, harm_open=True), paper + [receipt]))
        self.assertTrue(owed('delivered', q, r, [Item('receipt', proof), proof, None]))
        self.assertTrue(owed('delivered', q, r, None))

    def test_wrong_target_or_time(self):
        for change in (dict(person='class'), dict(event='tuesday'), dict(outcome='crossed'),
                       dict(key=True), dict(revision=3)):
            wrong = replace(proof, claim=replace(q, **change))
            self.assertTrue(owed('delivered', q, r, [Item(Kind.RECEIPT, wrong)]))
        latest = replace(q, revision=3)
        fresh = Item(Kind.RECEIPT, replace(proof, claim=latest))
        self.assertTrue(owed('delivered', latest, r, [fresh]))
        self.assertTrue(owed('delivered', latest, replace(r, revision=3), [receipt]))
        self.assertFalse(owed('delivered', latest, replace(r, revision=3), [fresh]))
