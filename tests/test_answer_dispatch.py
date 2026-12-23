from unittest import TestCase
from itertools import product
from commonwealth.answer_dispatch import ACCESS, PARTIES, AnswerableEpisode, replay
from commonwealth.procedure_v1.experiment import motion, send, rule, finish, start_appeal
from commonwealth.study_v1.fixtures import case


def setup(**changes):
    facts = dict.fromkeys(ACCESS, True)
    facts["unresolved"] = False
    data = {p: facts.copy() for p in PARTIES}
    data["neighbor"].update(changes)
    e = AnswerableEpisode(case("answer", deadline=9), {"notice-2": data})
    assert motion(e)["accepted"]
    assert send(e, "serve", "clerk", proposal=1, revision=1)["accepted"]
    return e


def decide(e):
    send(e, "wait")
    send(e, "wait")
    return rule(e)


def execute(e):
    return send(e, "execute", proposal=1)["accepted"]


class AnswerTests(TestCase):
    def test_manufactured_silence(self):
        accepted = []
        for flags in product((False, True), repeat=len(ACCESS)):
            e = setup(**dict(zip(ACCESS, flags)))
            ok = decide(e)["accepted"]
            self.assertEqual(execute(e), ok)
            if ok:
                accepted.append(flags)
        self.assertEqual(accepted, [(True,) * len(ACCESS)])

    def test_deadline_inclusive(self):
        e = setup()
        send(e, "wait")
        self.assertFalse(rule(e)["accepted"])
        self.assertTrue(rule(e)["accepted"])
        self.assertTrue(execute(e))

    def test_conflict_and_missing_receipt(self):
        for changes in (dict(unresolved=True), dict(received=None), dict(received=1)):
            e = setup(**changes)
            self.assertFalse(decide(e)["accepted"])
            self.assertFalse(execute(e))

    def test_appeal(self):
        e = setup()
        start_appeal(e, decide(e)["ruling"])
        self.assertFalse(execute(e))

    def test_changed_material(self):
        e = setup()
        self.assertTrue(decide(e)["accepted"])
        self.assertTrue(send(e, "request-evidence")["accepted"])
        self.assertFalse(execute(e))

    def test_replay_and_substitution(self):
        e = setup()
        self.assertTrue(decide(e)["accepted"])
        self.assertTrue(execute(e))
        j = finish(e).journal()
        self.assertEqual(replay(j), e.head)
        j["genesis"]["evidence"]["notice-2"]["neighbor"]["safe"] = False
        with self.assertRaises(ValueError):
            replay(j)

    def test_opposition(self):
        e = setup()
        self.assertTrue(send(e, "respond", "neighbor", proposal=1, revision=1,
                             position="oppose", account="I never got the letter.")["accepted"])
        self.assertFalse(decide(e)["accepted"])
        self.assertFalse(execute(e))

    def test_conflicting_reviews_in_either_order(self):
        good = dict(reviewer=2, at=4, independent=True, reviewed=True,
                    verified=True, addressed=True, adverse=False)
        bad = dict(good, reviewer=3, adverse=True)
        for rows, expected in (([good], True), ([good, bad], False), ([bad, good], False)):
            e = setup(reviews={"response-3": rows})
            send(e, "respond", "neighbor", proposal=1, revision=1,
                 position="oppose", account="Incorrect address")
            self.assertEqual(decide(e)["accepted"], expected)
            self.assertEqual(execute(e), expected)
            self.assertEqual(replay(finish(e).journal()), e.head)

    def test_amendment_preserves_dissent(self):
        e = setup()
        send(e, "respond", "neighbor", proposal=1, revision=1,
             position="oppose", account="Incorrect address")
        self.assertTrue(motion(e, revision=1)["accepted"])
        self.assertEqual(e.dockets[1][-1]["objections"][0]["id"], "response-3")
        self.assertFalse(rule(e)["accepted"])
        self.assertFalse(execute(e))
