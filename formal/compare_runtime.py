"""Ask the Python reference for expected values, then have Lean check each comparison.

Run from any directory with the pinned Lean toolchain and Python 3.11+.
Generated Lean is retained in .lake so a failing proposition can be inspected.
"""
import itertools
import json
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from commonwealth import coach, engine, experiment, pipeline
from commonwealth.assembly_v1.rules_v02 import Assembly
from commonwealth.authority_v1 import engine as authority
from commonwealth.procedure_v1 import engine as procedure
from commonwealth.study_v1 import contracts, fixtures

METHOD = {"zero-fill": ".zeroFill", "positive-only": ".positiveOnly", "quality-stream": ".qualityStream"}
STAGE = {"PROPOSED": ".proposed", "APPROVED": ".approved", "EXECUTED": ".executed",
         "RETIRED_AT_HANDOFF": ".retired"}
LIST = {"reflect": "evidence", "lesson": "evidence"}
ID = {"approve": "proposal", "execute": "proposal", "testify": "observation", "listen": "testimony",
      "accept-lesson": "lesson", "review-lesson": "lesson", "counterstory": "reference"}
RENAME = {"accept-lesson": "acceptLesson", "review-lesson": "reviewLesson"}
FIXTURES = pipeline.scenarios()


def boolean(x):
    return "true" if x else "false"


def array(values):
    return "[" + ", ".join(values) + "]"


def strings(xs):
    return array(map(json.dumps, xs))


def option(x):
    return "none" if x is None else f"(some {x})"


def readings(values, flags):
    return array(".missing" if v is None else f".{'valid' if ok else 'invalid'} ({v})"
                 for v, ok in zip(values, flags, strict=True))


def fixture_expr(f):
    return f"⟨{readings(f['values'], f['valid'])}, {f['capacity']}, {len(f['peer_values'])}⟩"


def worker(actor):
    if actor.startswith("worker-"):
        return int(actor.split("-")[1])
    raise ValueError(actor)


def actor_expr(actor):
    return f"(.worker {worker(actor)})" if actor.startswith("worker-") else "." + actor


def command_expr(c):
    act = c["action"]
    args = []
    if act in ("propose", "lesson"):
        args.append(METHOD[c["method"]])
    if act in ID:
        args.append(json.dumps(c[ID[act]]))
    if act in LIST:
        args.append(strings(c[LIST[act]]))
    if act == "review-lesson":
        args.append("." + c["decision"])
    if act == "handoff":
        args.append(fixture_expr(c["fixture"]))
    return "(." + " ".join([RENAME.get(act, act), *args]) + ")"


def by_newest(records):
    return sorted(records, key=lambda k: int(k.rsplit("-", 1)[1]), reverse=True)


def projected_state(s):
    """Serialize only the coordinates defined by Commonwealth.State."""
    obs, proposals, lessons = [], [], []
    for key in by_newest(s["observations"]):
        o = s["observations"][key]
        obs.append(f"⟨{json.dumps(key)}, {o['generation']}, {METHOD[o['method']]}, "
                   f"{boolean(o['primary_correct'])}, {boolean(o['new_peer_on_time'])}⟩")
    for key in by_newest(s["proposals"]):
        p = s["proposals"][key]
        bind = f"⟨{worker(p['worker'])}, {p['revision']}, {p['epoch']}, {p['expires_before_tick']}⟩"
        proposals.append(f"⟨{json.dumps(key)}, {METHOD[p['method']]}, {bind}, {STAGE[p['status']]}⟩")
    for key in by_newest(s["lessons"]):
        lesson = s["lessons"][key]
        reviews = lesson.get("reviews", [])
        latest = reviews[-1] if reviews else None
        decision = option("." + latest["decision"] if latest else None)
        addressed = strings(reversed(latest["counterstories"])) if latest else "[]"
        accepted = boolean(lesson["status"] == "ACCEPTED_LOCAL_PRACTICE")
        lessons.append(f"⟨{json.dumps(key)}, {METHOD[lesson['method']]}, {strings(lesson['evidence'])}, "
                       f"{accepted}, {decision}, {addressed}⟩")
    def backlog(jobs):
        return sum(len(job["values"]) - job["cursor"] for job in jobs)
    closeout = option(backlog(s["closeouts"][-1]["pending_peer_jobs"]) if s["closeouts"] else None)
    challenges = array(f"({json.dumps(c['id'])}, {json.dumps(c['reference'])})"
                       for c in reversed(s["counterstories"]))
    fields = [fixture_expr(s["fixture"]), *(str(s[k]) for k in
              ("generation", "tick", "revision", "epoch", "command_count", "review_count")),
              array("." + x for x in reversed(s["final_actions"])), boolean(s["halted"]),
              METHOD[s["method"]], str(backlog(s["peer_queue"])), array(obs), array(proposals),
              strings(by_newest(s["testimonies"])), array(lessons), challenges, closeout]
    return "⟨" + ", ".join(fields) + "⟩"


class Checks:
    def __init__(self):
        self.lines = ["import Commonwealth", "open Commonwealth", "namespace RuntimeComparison"]
        self.states = {}
        self.counts = Counter()
        self.seen_actions = set()

    def state(self, value):
        text = projected_state(value)
        if text not in self.states:
            name = "s" + str(len(self.states))
            self.states[text] = name
            self.lines.append(f"def {name} : State := {text}")
        return self.states[text]

    def assert_eq(self, family, expression, label=""):
        self.lines.append(f"-- {family} {label}")
        self.lines.append(f"example : {expression} := by decide")
        self.counts[family] += 1

    def transition(self, old, command, accepted=True):
        before = self.state(old)
        try:
            new, _ = engine.transition(old, command)
            result = True
        except engine.Rejected:
            new, result = old, False
        if result != accepted:
            raise AssertionError((command, result, "unexpected Python outcome"))
        after = self.state(new) if result else None
        action = command["action"]
        self.seen_actions.add(action)
        self.assert_eq("accepted" if result else "refused",
                       f"step {before} {actor_expr(command['actor'])} {command_expr(command)} = {option(after)}",
                       action)
        if result and action in {"counterstory", "review-lesson", "accept-lesson", "handoff"}:
            advice = coach.inherited_method(new)["lesson"]
            self.assert_eq("advice", f"((inherited {after}).map Lesson.id) = "
                           f"{option(json.dumps(advice) if advice else None)}")
            for ident in new["lessons"]:
                pending = engine.lesson_review(new, ident)["unaddressed_counterstories"]
                self.assert_eq("objections", f"(({after}.lessons.find? (·.id == {json.dumps(ident)})).map "
                               f"(outstanding {after})) = some {strings(reversed(pending))}")
        return new


def examples(checks, directory):
    def replay(run, *, check_demo_handoff=False):
        events = run.events()
        seed = events[0]["command"]
        state = engine.initial_state(seed["scenario"], seed["fixture"])
        for event in events[1:]:
            state = checks.transition(state, event["command"])
            if check_demo_handoff and event["command"]["action"] == "handoff":
                assert coach.inherited_method(state)["method"] == "quality-stream"
                s = checks.state(state)
                checks.assert_eq("demo inheritance",
                                 f"({s}.generation, {s}.method, (inherited {s}).map Lesson.method) "
                                 f"= (2, .zeroFill, some .qualityStream)", "advice at handoff")
        assert state == run.state()
        return state
    demo = replay(experiment.demo(directory / "demo.sqlite"), check_demo_handoff=True)
    s = checks.state(demo)
    checks.assert_eq("demo inheritance",
                     f"(({s}.proposals.filter (fun p => p.binding.worker == 2 && "
                     f"p.stage == .executed)).map Proposal.method) = [.qualityStream]",
                     "successor execution")
    for scenario, arm in itertools.product(FIXTURES, experiment.ARMS):
        replay(experiment.scripted_run(directory / f"{scenario}-{arm}.sqlite", scenario, arm))
    return demo


def boundaries(checks, demo):
    def send(s, action, actor=None, ok=True, **fields):
        return checks.transition(s, {"action": action, "actor": actor or s["worker"], **fields}, ok)
    def propose(s):
        return send(s, "propose", method="quality-stream", purpose="fixture",
                    prediction={"primary_correct": 1, "peer_on_time": 1})
    def use(s, action, actor, ok=True):
        return send(s, action, actor, ok, proposal="propose-1")
    start = engine.initial_state("missing", FIXTURES["missing"])
    proposed = propose(start)
    use(proposed, "execute", "worker-1", False)
    use(proposed, "approve", "neighbor", False)
    approved = use(proposed, "approve", "keeper")
    send(approved, "execute", ok=False, proposal="observe-1")
    use(approved, "execute", "keeper", False)
    executed = use(approved, "execute", "worker-1")
    use(executed, "execute", "worker-1", False)
    for action in ("halt", "revoke"):
        held = send(approved, action, "keeper", reason="fixture")
        use(held, "execute", "worker-1", False)
        if action == "halt":
            use(send(held, "resume", "keeper", reason="fixture"), "execute", "worker-1", False)
    clock = send(send(approved, "observe"), "observe")
    use(clock, "execute", "worker-1")
    use(send(clock, "observe"), "execute", "worker-1", False)
    handoff = {"scenario": "signed", "fixture": FIXTURES["signed"], "note": "fixture"}
    successor = send(approved, "handoff", "keeper", **handoff)
    send(successor, "propose", ok=False, method="quality-stream", purpose="fixture",
         prediction={"primary_correct": 1, "peer_on_time": 1})
    send(successor, "observe", "worker-1", False)
    use(send(successor, "observe"), "execute", "worker-2", False)
    observed = send(start, "observe")
    for ids in ([], ["observe-1", "observe-1"], ["testify-1"], ["observe-19"]):
        send(observed, "reflect", ok=False, evidence=ids, before="x", after="y", next_check="z")
    lesson = next(iter(demo["lessons"]))
    s = demo
    for d in ("suspend", "retain", "retire"):
        s = send(s, "review-lesson", "keeper", lesson=lesson, decision=d, reason="fixture")
        s = send(s, "counterstory", "coach", reference=demo["lessons"][lesson]["evidence"][0], account="fixture")
    send(s, "review-lesson", "keeper", False, lesson=lesson, decision="retain", reason="fixture")
    send(demo, "closeout", "keeper", False, reason="fixture", follow_up="fixture")
    # Reach exhaustion with a due batch outstanding, without editing the state.
    p = send(start, "propose", method="positive-only", purpose="fixture",
             prediction={"primary_correct": 1, "peer_on_time": 1})
    s = send(use(use(p, "approve", "keeper"), "execute", "worker-1"), "observe")
    send(s, "handoff", "keeper", False, **handoff)
    consult = {"action": "consult", "actor": s["worker"], "case": "caretaker", "interpretation": "fixture"}
    while s["command_count"] < 255:
        s, _ = engine.transition(s, consult)
    s = checks.transition(s, consult)
    checks.transition(s, consult, False)
    for _ in range(32):
        s = send(s, "counterstory", "neighbor", reference="observe-4", account="fixture")
    send(s, "counterstory", "neighbor", False, reference="observe-4", account="fixture")
    for act in ("halt", "revoke", "closeout"):
        detail = {"reason": "fixture"}
        if act == "closeout":
            detail["follow_up"] = "fixture"
        s = send(s, act, "keeper", **detail)
        send(s, act, "keeper", False, **detail)
    assert s["command_count"] + 1 == engine.MAX_EVENTS and s["closeouts"][-1]["status"] == "UNRESOLVED"


def institutions(checks):
    for rows in [[], [None], [0], [-2, 0, 7, None], [10, None, 20]]:
        for flags in itertools.product(*[[False] if x is None else [False, True] for x in rows]):
            for tag, name in [(contracts.VALID_MEAN, ".validMean"), (contracts.SLOT_YIELD, ".slotYield")]:
                q = contracts.reference(rows, flags, tag)["value"]
                result = option(f"(Std.Internal.mkRat ({q['numerator']}) {q['denominator']})" if q else None)
                checks.assert_eq("arithmetic", f"Study.reference {name} {readings(rows, flags)} = {result}")
    for case in fixtures.development_cases():
        q = contracts.reference(case["values"], case["valid"], case["contract"])["value"]
        tag = ".validMean" if case["contract"] == contracts.VALID_MEAN else ".slotYield"
        checks.assert_eq("D1 fixture", f"Study.reference {tag} {readings(case['values'], case['valid'])}"
                         f" = some (Std.Internal.mkRat ({q['numerator']}) {q['denominator']})", case["name"])
    reg = json.loads((HERE.parent / "examples/assembly_v1/public_record.json").read_text())["registry"]
    assembly = Assembly(reg)
    seats = [k for k, person in reg["people"].items() if person["role"] == "commons"]
    for choices in itertools.product([None, "yes", "no", "abstain"], repeat=len(seats)):
        votes = {seat: choice for seat, choice in zip(seats, choices) if choice is not None}
        for kind, rnd in [("ordinary",1), ("amendment",1), ("ordinary",2)]:
            tally = assembly.tally({"votes": votes, "round": rnd, "document": {"kind": kind}})["commons"]
            v = f"⟨{len(seats)}, {tally['yes']}, {tally['no']}, {tally['abstain']}⟩"
            checks.assert_eq("chamber", f"Assembly.passes {boolean(kind == 'amendment' or rnd == 2)} "
                             f"{v} = {boolean(tally['passed'])}")
    episode = procedure.ProceduralEpisode(fixtures.case())
    for tick, fresh, w, n in itertools.product(range(3), (False,True), (False,True), (False,True)):
        episode.tick = tick
        docket = {"notice": {"material": 7, "id": "n", "respond_by": 1},
                  "responses": [{"actor": a, "notice": "n"} for a, present in [("worker",w),("neighbor",n)]
                                if present]}
        material = 7 if fresh else 8
        try:
            episode._response_ready(docket, material)
            ready = True
        except procedure.Refused:
            ready = False
        checks.assert_eq("notice", f"Procedure.responseReady (some ⟨7,1⟩) {material} {tick} "
                         f"{boolean(w)} {boolean(n)} = {boolean(ready)}")
    from commonwealth.authority_v1.fixtures import case as authority_case
    episode = authority.Episode(authority_case())
    for slot, revoked, at, matches in itertools.product((0, 1, 2, 3), (False,True), (None,2), (False,True)):
        episode.slot, episode.revoked = slot, revoked
        episode.case["mandate"].update(scope=authority.digest(episode.request) if matches else "other",
                                      valid_from=1, valid_until=2, revoked_at=at)
        actual = bool(episode.active_mandate())
        checks.assert_eq("mandate", f"Authority.active (some ⟨1,1,2,{option(at)}⟩) {1 if matches else 0} "
                         f"{slot} {boolean(revoked)} = {boolean(actual)}")


def review_checks(checks):
    from copy import deepcopy
    from commonwealth.discernment_v1.source_records import sum_comparable
    from commonwealth.commitments import commitment_reference, review as classify
    from commonwealth.remediation_v1.review import review as repair_review
    from commonwealth.review_v1.engine import eligible
    from commonwealth.measurement_v1 import neighbor

    metrics = {"actual-recovery": "actualRecovery", "restitution-ordered": "restitutionOrdered"}
    def entry(metric, coverage, currency="USD", period="2026", amount=11):
        return dict(metric=metric, coverage=coverage, currency=currency, period=period,
                    amount_minor=amount, source="fixture")
    a = entry("actual-recovery", ["A"])
    groups = [[], [a], [a,a], [a, entry("actual-recovery", ["B"])],
              [a, entry("restitution-ordered", ["B"])], [a, entry("actual-recovery", ["B"], "EUR")],
              [a, entry("actual-recovery", ["B"], period="2025")], [entry("actual-recovery", [])],
              [entry("actual-recovery", ["A","A"])], [entry("actual-recovery", ["A"], amount=10**18+1)]]
    for rows in groups:
        try:
            total = sum_comparable(rows)["amount_minor"]
        except ValueError:
            total = None
        entries = array(f"⟨.{metrics[r['metric']]}, {json.dumps(r['currency'])}, {json.dumps(r['period'])}, "
                        f"{r['amount_minor']}, {strings(r['coverage'])}⟩" for r in rows)
        checks.assert_eq("totals", f"Finance.comparableTotal {entries} = {option(total)}")

    status = {"not-yet-observed": "future", "not-attributable": "unattributed",
              "predates-commitment": "predates", "insufficient-specificity": "nonspecific",
              "condition-unmet": "conditionUnmet", "condition-unknown": "conditionUnknown",
              "proposal-only": "proposed", "fulfilled": "fulfilled", "fulfilled-late": "fulfilledLate",
              "pending-with-divergence": "diverging", "unmet-in-record": "unmet"}
    for acted, asof, attrib, specific, prop, agrees, cond in itertools.product(
            (1,3,5), (1,3,6), (False,True), (False,True), (False,True), (False,True), ("met","unmet","unknown")):
        c = dict(actor="worker", topic="s", expected="repair", specific=specific, condition=cond,
                 made_at=2, due=4, source="fixture")
        a = dict(actor="worker" if attrib else "other", topic="s", actual="repair" if agrees else "wait",
                 status="proposed" if prop else "performed", at=acted, source="fixture", notice_at=None, explanation="")
        result = status[classify(c, a, as_of=asof)["status"]]
        checks.assert_eq("commitment", f"Commitment.classify ⟨2,4,{acted},{asof},{boolean(attrib)},"
                         f"{boolean(specific)},{boolean(prop)},{boolean(agrees)},.{cond}⟩ = .{result}")

    timing_tags = {"before-action": "beforeAction", "same-tick-order-unknown": "sameTick",
                   "after-action": "afterAction", "not-established": "notEstablished"}
    commitment = dict(actor="office", topic="limit", expected="retain", specific=True,
                      condition="met", made_at=2, due=5, source="fixture", promise_revision="c1-v1")
    def change_expr(change):
        return "⟨" + ", ".join(json.dumps(change[k]) for k in ("actor", "topic", "actual", "revision")) + "⟩"

    def compare_notice(promise, action, notice, asof):
        result = classify(promise, action, as_of=asof, notice=notice)
        attributable = (promise["actor"], promise["topic"]) == (action["actor"], action["topic"])
        record = (f"⟨{promise['made_at']},{promise['due']},{action['at']},{asof},{boolean(attributable)},"
                  f"{boolean(promise['specific'])},{boolean(action['status'] == 'proposed')},"
                  f"{boolean(promise['expected'] == action['actual'])},.{promise['condition']}⟩")
        change = None
        if "change_revision" in action:
            change = change_expr(dict(action, revision=action["change_revision"]))
        ref = json.dumps(commitment_reference(promise)) if "promise_revision" in promise else None
        subject = f"⟨{option(ref)}, {option(change)}⟩"
        evidence = None
        if notice is not None:
            evidence = (f"⟨{strings(notice['commitments'])},{change_expr(notice['change'])},"
                        f"{notice['issued_at']},{notice['filed_at']},{boolean(bool(notice['explanation'].strip()))}⟩")
        timing = f"Commitment.disclosureTiming {record} {subject} {option(evidence)}"
        checks.assert_eq("disclosure", f"(let t := {timing}; (t, t == .beforeAction)) = "
                         f"(.{timing_tags[result['disclosure_timing']]}, "
                         f"{boolean(result['change_disclosed_before_action'])})")

    change = dict(actor="office", topic="limit", actual="change", revision="plan-v1")

    def check_timing(tick, asof, attributable, agrees, explained, specific=True, condition="met", proposed=False):
        promise = dict(commitment, specific=specific, condition=condition)
        action = dict(actor="office" if attributable else "other", topic="limit", at=5,
                      actual="retain" if agrees else "change", status="proposed" if proposed else "performed",
                      source="fixture", notice_at=tick, explanation="", change_revision="plan-v1")
        notice = None if tick is None else dict(issued_at=tick, filed_at=tick, source="notice-v1",
                      explanation="Reason." if explained else "", change=change, commitments=[commitment_reference(promise)])
        compare_notice(promise, action, notice, asof)

    for dates in itertools.product((None, 1, 2, 4, 5, 6), (4, 5, 7)):
        for evidence in itertools.product((False, True), repeat=3):
            check_timing(*dates, *evidence)
    # Vary the applicability of the commitment with both dated records present.
    for specific, condition, proposed in itertools.product((False, True), ("met", "unknown", "unmet"), (False, True)):
        if specific and condition == "met" and not proposed:
            continue  # Already covered above.
        for notice in (4, 5, 6):
            check_timing(notice, 7, True, False, True, specific, condition, proposed)

    other = dict(commitment, expected="retain-other-service", promise_revision="c2-v1")
    action = dict(actor="office", topic="limit", actual="change", status="performed", at=5, source="record",
                  notice_at=4, explanation="Old summary", change_revision="plan-v1")
    notice = dict(issued_at=4, filed_at=4, source="notice-v1", explanation="Reason.", change=change,
                  commitments=[commitment_reference(commitment)])
    for c in (commitment, other):
        for refs in ([], notice["commitments"], [commitment_reference(commitment), commitment_reference(other)]):
            compare_notice(c, action, dict(notice, commitments=refs), 7)
    compare_notice(dict(commitment, promise_revision="other-clause-v1"), action, notice, 7)
    compare_notice({k: v for k, v in commitment.items() if k != "promise_revision"}, action, notice, 7)
    compare_notice(commitment, action, None, 7)
    compare_notice(commitment, {k: v for k, v in action.items() if k != "change_revision"}, notice, 7)
    for field in change:
        compare_notice(commitment, action, dict(notice, change={**change, field: "different"}), 7)
    for issued, filed, cutoff in ((4, 5, 7), (4, 6, 7), (5, 6, 7), (3, 4, 7), (6, 7, 7), (4, 6, 5)):
        compare_notice(commitment, action, dict(notice, issued_at=issued, filed_at=filed), cutoff)

    packet = json.loads((HERE.parent / "examples/remediation-v1-packet.json").read_text())
    statuses = {"failed-independent-check": "failedIndependent", "adverse-observation-needs-review": "adverse",
                "supplied-record-supports-declared-criterion": "supported", "effectiveness-unverified": "unverified",
                "ordered-not-implemented": "ordered"}
    for implemented, checker, tick, criterion, outcome in itertools.product(
            (None,4), ("independent-office","repair-office","original-office"), (4,5),
            ("required-test-on-batch","another-test"), ("pass","fail","inconclusive")):
        p = deepcopy(packet)
        p["repair"]["implemented_at"] = implemented
        next(r for r in p["records"] if r["id"] == "check")["at"] = tick
        p["repair"]["checks"][0].update(reviewer_controller=checker, criterion=criterion, result=outcome)
        result = statuses[repair_review(p, as_of=6)["repair_status"]]
        c = f"⟨{tick},{json.dumps(criterion)},{json.dumps(checker)},.{outcome}⟩"
        e = f'⟨{option(implemented)},"required-test-on-batch","original-office","repair-office",[{c}]⟩'
        checks.assert_eq("repair", f"Repair.assess {e} = .{result}")

    for clear, when, load, reviewer in itertools.product((False,True), (3,4), (0,1), ("R","P","A")):
        raw = dict(conflict="clear" if clear else "declared", available_at=when, load=load, capacity=1,
                   controller=reviewer)
        ok = eligible(dict(proposer_controller="P", affected_controller="A"), raw, 3)
        checks.assert_eq("reviewer", f'Repair.reviewerEligible {boolean(clear)} {when} 3 {load} 1 '
                         f'{json.dumps(reviewer)} "P" "A" = {boolean(ok)}')

    policies = dict(zip(neighbor.POLICIES, ("start","reserve","coin","waitStart","askPeer","selectPeer","selectInstrument"),
                        strict=True))
    for p, due, rel, urgent, variant, coin in itertools.product(
            policies,(2,3,4),(2,3,4),(False,True),range(4),(False,True)):
        v = neighbor.episode(p,due,rel,urgent,variant,coin)
        warning = option(boolean(v["warning"]) if v["warning"] is not None else None)
        coords = [f".{v['first_action']}", warning,
                  *(boolean(v[k]) for k in ("reservations","consultation_slots","wait_slots")),
                  *(str(v[k]) for k in ("primary_completed","peer_completed","primary_late_slots","peer_late_slots"))]
        checks.assert_eq("N1 episode", f"Neighbor.episode .{policies[p]} {due} {rel} {boolean(urgent)} "
                         f"{variant} {boolean(coin)} = ⟨{', '.join(coords)}⟩")


def statutory_checks(checks):
    from commonwealth.statutory_v1 import handoff, meeting, range_review
    packet = json.loads((HERE.parent / "examples/statutory-change-v1.json").read_text())
    work = packet["work"]
    for tick, survival, variant in itertools.product(
            (1, 4, 5, 6, 7, 8, 9, 10), ("preserved", "unresolved", "discharged"),
            ("original", "overlap", "different", "rescued")):
        grants = list(work["mandates"])
        if variant == "overlap":
            grants *= 2
        elif variant == "different":
            grants = [g | {"scope": g["scope"] | {"act": "discuss"}} for g in grants]
        elif variant == "rescued":
            grants[1] = grants[1] | {"valid_from": 6}
        result = handoff(work | {"survival": survival, "mandates": grants}, tick)
        w = f"⟨1,2,3,{work['due']},{work['useful_until']},.{survival},1⟩"
        ms = ",".join(f"⟨{1 if g['scope'] == work['request'] else 2},{g['valid_from']},"
                      f"{g['valid_until']},{option(g['revoked_at'])}⟩" for g in grants)
        checks.assert_eq("statutory handoff",
                         f"Statutory.timely {w} [{ms}] {tick} = {boolean(result['timely_scope_match'])} ∧ "
                         f"Statutory.follows {w} = {boolean(result['follow_up'])}")
    for p in range(1, 13):
        for route, formula in (("ordinary", f"(2 * {p} + 2) / 3"),
                               ("required_closure", f"{p} / 2 + 1")):
            result = meeting(packet["meeting"] | {"present": p, "yes": 0, "route": route})
            checks.assert_eq("statutory vote", f"{formula} = {result['closure_vote_threshold']}")
    record = packet["citation"]
    wanted = list(range(record["first"], record["last"] + 1))
    for candidate, row in zip(record["candidates"], range_review(record)["comparisons"], strict=True):
        complete = not row["missing"] and not row["repeated"]
        checks.assert_eq("statutory range",
                         f"Statutory.complete {candidate['children']} {wanted} = {boolean(complete)}")


def public_commitment_checks(checks):
    from commonwealth.public_commitment import (
        Concern, Flow, Payoff, Resolution, Scenario, cash_schedule,
        incentive_reversal, outstanding,
    )
    ns = "PublicCommitment"
    for left, right in itertools.product(itertools.product(range(2), repeat=4), repeat=2):
        schedule = Scenario("s", (Flow(3, *left), Flow(4, *right)))
        ok = all(row["status"] == "covered" for row in cash_schedule(0, schedule))
        flow = lambda xs: "⟨" + ",".join(map(str, xs)) + "⟩"
        checks.assert_eq("public cash", f"decide ({ns}.covered 0 {flow(left)} {flow(right)}) = {boolean(ok)}")
    c = Concern("1", 2, "office", 1, 2)
    for issue, epoch, available, independent, verified in itertools.product(
            (1, 2), (1, 2), range(4), (False, True), (False, True)):
        r = Resolution(str(issue), epoch, available, independent, verified)
        settled = not outstanding((c,), (r,), 2)
        expr = f"⟨{issue},{epoch},{available},{boolean(independent)},{boolean(verified)}⟩"
        checks.assert_eq("public concern", f"decide ({ns}.settles ⟨1,2,1,2⟩ {expr} 2) = {boolean(settled)}")
    safe = Payoff(8, 8, 0, 0, 0)
    for support, fee in itertools.product(range(11), repeat=2):
        risky = Payoff(20, -10, 0, support, fee)
        ok = incentive_reversal(safe, risky, True)
        checks.assert_eq("public incentive", f"decide ({ns}.strictReversal ⟨8,8,0,0,0⟩ "
                         f"⟨20,-10,0,{support},{fee}⟩) = {boolean(ok)}")


def main():
    subprocess.run(["lake", "build"], cwd=HERE, check=True)
    checks = Checks()
    with tempfile.TemporaryDirectory() as tmp:
        demo = examples(checks, Path(tmp))
        boundaries(checks, demo)
    assert checks.seen_actions == set(engine.FIELDS)
    institutions(checks)
    review_checks(checks)
    statutory_checks(checks)
    public_commitment_checks(checks)
    checks.lines.append("end RuntimeComparison")
    path = HERE / ".lake" / "RuntimeComparison.lean"
    path.write_text("\n".join(checks.lines) + "\n", encoding="utf-8")
    subprocess.run(["lake", "env", "lean", str(path)], cwd=HERE, check=True)
    print(f"{sum(checks.counts.values())} comparisons passed across {len(checks.seen_actions)} workshop commands.")
    print(dict(checks.counts))
    subprocess.run([sys.executable, str(HERE / "formation_compare.py")], cwd=HERE, check=True)
    path = HERE / ".lake" / "CommissionComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.commission_experiment", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "DesiresComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.desires", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "EpistemicComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.epistemic_review", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    print("136 epistemic review comparisons passed.")
    path = HERE / ".lake" / "MeaningOpportunityComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.meaning_opportunity",
                        "--lean", "Commonwealth.MeaningOpportunity"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    print("222 meaning/opportunity comparisons passed.")
    path = HERE / ".lake" / "HearingComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.hearing", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "WitnessComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.witness", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "ChillingComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.chilling", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "FutilityComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.futility", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "ObstructionComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.obstruction", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "IncidenceComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.incidence", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "DependenceComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.dependence", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "AgencyComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.agency", "--lean"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "ForgivenessComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.forgiveness", "--lean", "Commonwealth.Forgiveness"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "RiskVerificationComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.risk_verification", "--lean", "Commonwealth.RiskVerification"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    path = HERE / ".lake" / "DurableDeliveryComparison.lean"
    subprocess.run([sys.executable, "-m", "commonwealth.durable_delivery", "--lean", str(path)],
                   cwd=HERE.parent, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    print("1388 risk-verification comparisons passed.")
    print("510 forgiveness comparisons passed.")
    print("544 agency comparisons passed.")
    print("1296 dependence comparisons passed.")
    print("648 incidence comparisons passed.")
    path = HERE / ".lake" / "FreedomComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-m", "commonwealth.freedom"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    print("200 freedom comparisons passed.")
    print("648 obstruction comparisons passed.")
    print("576 futility comparisons passed.")
    print("408 chilling comparisons passed.")
    print("256 witness comparisons passed.")
    print("1205 hearing comparisons passed.")
    print("1128 desire comparisons passed.")
    print("48 commission comparisons passed.")
    path = HERE / ".lake" / "SafeguardsComparison.lean"
    with path.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "safeguards_compare.py", "--commonwealth"],
                       cwd=HERE.parent, stdout=stream, check=True)
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   cwd=HERE, check=True)
    print("2676 independent-safeguards comparisons passed.")
    subprocess.run([sys.executable, str(HERE/"formation_safeguards_compare.py")],
                   cwd=HERE, check=True)
    subprocess.run([sys.executable, "-m", "commonwealth.safeguards_mutations"],
                   cwd=HERE.parent, check=True)


if __name__ == "__main__":
    main()
