from dataclasses import replace
from itertools import product
import unittest

from commonwealth.freedom import Plan, review
from commonwealth.incidence import Lot

base = Plan("June", 42, (Lot("wage", 42, ("desk", "June"), "receipt", "ack"),),
            "auditor", ("manager",), ("recipient", "bank"), False,
            (True, False), (False, True), 3, 2, 3, True, True, True,
            True, "tea", "tea", True, True, 5, 4, 1)
bits = (False, True)


class FreedomTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(review(base), dict(closed=True, hours=(0, 1),
                                           owner="successor", optional=True))

    def test_receipt(self):
        for attack in (dict(roots=()), dict(roots=("desk",)*8), dict(conflict=True),
                       dict(reviewer="manager"), dict(reviewer="desk"),
                       dict(lots=(replace(base.lots[0], evidence=" "),)),
                       dict(lots=(Lot("wage",42,("desk",),"custody","drawer"),)),
                       dict(lots=(Lot("wage",42,("fines",),"other","sanction"),))):
            with self.subTest(attack=attack):
                self.assertFalse(review(replace(base, **attack))["closed"])

    def test_schedule(self):
        for a,b,c,d in product(bits, repeat=4):
            for x,y,r in product(range(4), repeat=3):
                result = review(replace(base, first=(a,b), second=(c,d),
                                        before=x, after=y, relief=r))
                possible = ((a and d) or (b and c)) and y<=x and y<r
                self.assertEqual(result["hours"] is not None, possible)
                if possible:
                    i,j = result["hours"]
                    self.assertTrue(i!=j and (a,b)[i] and (c,d)[j])
                self.assertTrue(result["closed"])

    def test_no_bundling(self):
        for live,same,yes,permit in product(bits, repeat=4):
            for s,f,l in product(range(4),repeat=3):
                result = review(replace(base, live=live, purpose="tea" if same else "roster",
                                        assent=yes, permit=permit, stock=s, floor=f, loss=l))
                self.assertEqual(result.pop("optional"), all((live,same,yes,permit,f+l<=s)))
                self.assertEqual(result, dict(closed=True, hours=(0,1), owner="successor"))

    def test_succession(self):
        for a,b,c in product(bits,repeat=3):
            result = review(replace(base, accepted=a, ready=b, incumbent=c,
                                    purpose="roster", roots=()))
            self.assertEqual(result["owner"]=="successor",a and b)
            self.assertEqual(result["owner"]=="escalate",not c and not (a and b))
            self.assertFalse(result["optional"] or result["closed"])

    def test_bad_data(self):
        for p in (dict(assent=1),dict(stock=-1),dict(first=(True,)),dict(due=0),
                  dict(roots=("copy","copy ")),dict(lots=base.lots*2)):
            with self.assertRaises(ValueError):
                review(replace(base, **p))
