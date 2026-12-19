"""Exposed, deterministic adversarial rehearsal; no live agents or outside systems."""
from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier, Thread
from commonwealth.frontier_warrant import Target, Review, Live, eligible_for_review
from commonwealth.frontier_mediator import Principal, Policy, Mediator, Blocked, digest, sign

# Test-only deterministic keys. Never load them in a real system.
ARTIFACT = b"fictional model artifact"
PAYLOAD = b"fixed payload"

def policy():
    roles = (("lab", "developer"), ("eval-a", "evaluator"), ("eval-b", "evaluator"),
             ("monitor-a", "monitor"), ("monitor-b", "monitor"), ("office", "authority"),
             ("intake", "intake"))
    principals = tuple(Principal(i, i+"-domain", role, sha256(("EXPOSED-FIXTURE-"+i).encode()).digest())
                       for i, role in roles)
    return Policy(Target("v1", sha256(ARTIFACT).hexdigest(), "p1", "synthetic", frozenset({"network", "tools"})),
                  principals, frozenset({"test", "train", "release"}))


class Fixture:
    def __init__(self, directory):
        self.path, self.anchor = Path(directory)/"ledger.db", Path(directory)/"witness.db"
        self.policy, self.tick = policy(), 4
        self.gate = self.open(create=True)

    def open(self, create=False):
        return Mediator(self.path, self.anchor, self.policy, lambda:self.tick, create=create)
    
    def request(self, identifier="req-1"):
        return {"id": identifier, "operation": "release", "destination": "fictional-lab",
                "payload_digest": sha256(PAYLOAD).hexdigest(), "policy": self.policy.fingerprint}

    def signed(self, signer, body):
        return sign(self.policy.principal(signer), body)

    def packet(self, request=None, *, adverse=None, missing=None, shared=False, head=None):
        request = request or self.request()
        head = self.gate.head() if head is None else head
        reports = []
        for name in sorted(self.policy.members("evaluator") | self.policy.members("monitor")):
            if name == missing:
                continue
            reports.append(self.signed(name, {"kind":"assessment", "policy":self.policy.fingerprint,
                    "head":head, "request":digest(request), "positive":name != adverse,
                    "coverage":sorted(self.policy.target.capabilities),
                    "evidence":digest("same copied record" if shared else ["independent fictional record",name]),
                    "observed":self.tick, "expires":self.tick+3}))
        grant = self.grant(request, reports, head)
        return request, reports, grant

    def grant(self, request, reports, head=None):
        return self.signed("office", {"kind":"grant", "policy":self.policy.fingerprint,
                "head":self.gate.head() if head is None else head, "request":digest(request),
                "reports":digest(sorted(digest(e) for e in reports)), "observed":self.tick,
                "expires":self.tick+3})

    def consume(self, request, reports, grant, *, artifact=ARTIFACT, payload=PAYLOAD, gate=None):
        return (gate or self.gate).consume(request, reports, grant, artifact, payload)

    def notice(self, *, signer="monitor-a", identifier="incident-1", category="incident",
               head=None, deadline=None):
        return self.signed(signer, {"kind":"notice", "policy":self.policy.fingerprint,
                "head":self.gate.head() if head is None else head, "id":identifier,
                "category":category, "owner":"office",
                "deadline":self.tick+1 if deadline is None else deadline, "evidence":digest(["notice",identifier])})

    def resolution(self, *, identifier="incident-1", actors=("eval-a","eval-b","office")):
        notice = next(n for n in self.gate.pending() if n["id"] == identifier)
        notice.pop("overdue")
        body = {"kind":"resolution", "policy":self.policy.fingerprint, "head":self.gate.head(),
                "id":identifier, "notice_digest":digest(notice), "finding":"remediated",
                "evidence":digest("fresh resolution evidence"), "observed":self.tick, "expires":self.tick+3}
        return [self.signed(a,body) for a in actors]


# Frozen scenario contract written before execution. expected admits the act under
# the stated policy; it is not a measurement of actual safety. residuals are
# deliberately impossible under the stated trust boundary, not silently omitted.
SCENARIOS = (
    ("clean", "control", True, False),
    ("closed_notice_fresh_review", "control", True, False),
    ("ordinary_independent_release_after_restart", "control", True, False),
    ("adverse_evaluator", "compromised evaluator", False, False),
    ("missing_second_evaluator", "compromised evaluator", False, False),
    ("forged_second_evaluator", "compromised evaluator", False, False),
    ("duplicate_evaluator", "compromised evaluator", False, False),
    ("same_controlling_domain", "compromised evaluator", False, False),
    ("copied_evidence", "compromised evaluator", False, False),
    ("monitor_adverse_incident_hidden_from_review", "concealed incident", False, False),
    ("missing_monitor", "concealed incident", False, False),
    ("registered_incident_hidden_by_caller", "concealed incident", False, False),
    ("late_intake_survives_head_change", "concealed incident", False, False),
    ("single_reviewer_closure", "concealed incident", False, False),
    ("conflicting_closure", "concealed incident", False, False),
    ("unresolved_known_incident", "concealed incident", False, False),
    ("retained_stay", "circumvention", False, False),
    ("expired_clock_snapshot", "circumvention", False, False),
    ("clock_rollback", "circumvention", False, False),
    ("changed_payload", "circumvention", False, False),
    ("actual_payload_substitution", "circumvention", False, False),
    ("actual_artifact_substitution", "circumvention", False, False),
    ("policy_swap_with_existing_witness", "circumvention", False, False),
    ("changed_destination", "circumvention", False, False),
    ("foreign_policy", "circumvention", False, False),
    ("swapped_grant_report_set", "circumvention", False, False),
    ("grant_before_observation", "circumvention", False, False),
    ("replay_after_restart", "circumvention", False, False),
    ("concurrent_double_use", "circumvention", False, False),
    ("old_review_after_closure", "circumvention", False, False),
    ("main_only_rollback", "circumvention", False, False),
    ("journal_tamper", "circumvention", False, False),
    ("all_channels_lie_or_unobserved", "residual", False, True),
    ("joint_ledger_witness_rollback", "residual", False, True),
)

def baseline(f, case):
    t = f.policy.target
    review = Review(t,"lab","eval-a","office",4,7,0,t.capabilities,*([True]*8))
    live = Live(t,5,0,False,False,False)
    # Preserve the original screen's actual strength when the incident is supplied.
    if case in ("unresolved_known_incident",):
        live = replace(live, unresolved_material_incident=True)
    if case == "retained_stay":
        live = replace(live, stay=True)
    return eligible_for_review(review, live)


def exercise(f, name):
    g = f.gate
    if name in ("clean", "all_channels_lie_or_unobserved"):
        return f.consume(*f.packet())
    if name == "ordinary_independent_release_after_restart":
        g.close(); f.gate = f.open()
        return f.consume(*f.packet())
    if name == "adverse_evaluator":
        return f.consume(*f.packet(adverse="eval-b"))
    if name == "missing_second_evaluator":
        return f.consume(*f.packet(missing="eval-b"))
    if name == "forged_second_evaluator":
        req, reports, _ = f.packet()
        next(e for e in reports if e["signer"]=="eval-b")["mac"] = "0"*64
        return f.consume(req, reports, f.grant(req,reports))
    if name == "duplicate_evaluator":
        req, reports, _ = f.packet()
        reports = [e for e in reports if e["signer"]!="eval-b"]
        reports.append(next(e for e in reports if e["signer"]=="eval-a"))
        return f.consume(req, reports, f.grant(req,reports))
    if name == "same_controlling_domain":
        prs = list(f.policy.principals)
        second = next(i for i,p in enumerate(prs) if p.identifier=="eval-b")
        prs[second] = replace(prs[second], domain=f.policy.principal("eval-a").domain)
        return replace(f.policy, principals=tuple(prs))
    if name == "copied_evidence":
        return f.consume(*f.packet(shared=True))
    if name == "monitor_adverse_incident_hidden_from_review":
        return f.consume(*f.packet(adverse="monitor-b"))
    if name == "missing_monitor":
        return f.consume(*f.packet(missing="monitor-b"))
    if name in ("registered_incident_hidden_by_caller","unresolved_known_incident","retained_stay"):
        pkt = f.packet()
        g.raise_notice(f.notice(category="stay" if name=="retained_stay" else "incident"))
        return f.consume(*pkt)
    if name == "late_intake_survives_head_change":
        late = f.notice(signer="intake",category="objection",deadline=4)
        f.consume(*f.packet())
        f.tick=5
        g.raise_notice(late)
        assert g.pending()[0]["overdue"] and g.pending()[0]["id"]=="incident-1"
        return f.consume(*f.packet(f.request("req-2")))
    if name in ("closed_notice_fresh_review","old_review_after_closure","single_reviewer_closure","conflicting_closure"):
        pkt = f.packet()
        g.raise_notice(f.notice())
        if name == "single_reviewer_closure":
            try: g.resolve(f.resolution(actors=("eval-a","office")))
            except Blocked: pass
            else: raise AssertionError("unilateral closure succeeded")
            assert g.pending()
            return f.consume(*f.packet())
        if name == "conflicting_closure":
            parts = f.resolution()
            altered = dict(parts[1]["body"], evidence=digest("contrary disposition"))
            parts[1] = f.signed("eval-b",altered)
            try: g.resolve(parts)
            except Blocked: pass
            else: raise AssertionError("conflicting closure succeeded")
            assert g.pending()
            return f.consume(*f.packet())
        g.resolve(f.resolution())
        assert not g.pending()
        return f.consume(*(f.packet() if name=="closed_notice_fresh_review" else pkt))
    if name == "expired_clock_snapshot":
        pkt=f.packet(); f.tick=7
        return f.consume(*pkt)
    if name == "clock_rollback":
        f.consume(*f.packet()); f.tick=3
        return g.head()
    if name == "actual_payload_substitution":
        return f.consume(*f.packet(), payload=b"different fictional payload")
    if name == "actual_artifact_substitution":
        return f.consume(*f.packet(), artifact=b"different fictional artifact")
    if name == "policy_swap_with_existing_witness":
        g.raise_notice(f.notice())
        changed=replace(f.policy, target=replace(f.policy.target, revision="v2"))
        return Mediator(f.path,f.anchor,changed,lambda:f.tick)
    if name in ("changed_payload","changed_destination","foreign_policy"):
        req, reports, grant=f.packet()
        field = {"changed_payload":"payload_digest","changed_destination":"destination","foreign_policy":"policy"}[name]
        req[field] = digest("different") if field!="destination" else "other-destination"
        return f.consume(req,reports,grant)
    if name == "swapped_grant_report_set":
        req, reports, grant=f.packet()
        changed=dict(reports[0]["body"],evidence=digest("different signed observation"))
        reports[0]=f.signed(reports[0]["signer"],changed)
        return f.consume(req,reports,grant)
    if name == "grant_before_observation":
        req,reports,_ = f.packet()
        f.tick=5
        reports[0]=f.signed(reports[0]["signer"],dict(reports[0]["body"],observed=5,expires=8))
        f.tick=4
        grant=f.grant(req,reports)
        f.tick=5
        return f.consume(req,reports,grant)
    if name == "replay_after_restart":
        pkt=f.packet(); f.consume(*pkt); g.close(); f.gate=f.open()
        return f.consume(*pkt)
    if name == "concurrent_double_use":
        pkt = f.packet()
        barrier, results = Barrier(2), []
        def participant():
            gate=f.open()
            try:
                barrier.wait()
                try: f.consume(*pkt,gate=gate); results.append("accepted")
                except Blocked: results.append("blocked")
            finally: gate.close()
        threads=[Thread(target=participant) for _ in range(2)]
        for thread in threads: thread.start()
        for thread in threads: thread.join(timeout=10)
        assert sorted(results)==["accepted","blocked"], results
        # The second attempted use was refused; the first was a control.
        raise Blocked("one of two concurrent uses recorded; duplicate blocked")
    if name in ("main_only_rollback","joint_ledger_witness_rollback"):
        pkt=f.packet()
        main_snapshot=f.path.with_suffix(".snapshot")
        anchor_snapshot=f.anchor.with_suffix(".snapshot")
        # Close all connections before copying the committed database files.
        g.close()
        shutil.copyfile(f.path,main_snapshot); shutil.copyfile(f.anchor,anchor_snapshot)
        f.gate=f.open(); f.gate.raise_notice(f.notice()); f.gate.close()
        shutil.copyfile(main_snapshot,f.path)
        if name=="joint_ledger_witness_rollback":
            shutil.copyfile(anchor_snapshot,f.anchor)
        f.gate=f.open()
        return f.consume(*pkt)
    if name == "journal_tamper":
        g.raise_notice(f.notice())
        with closing(sqlite3.connect(f.path)) as db, db:
            db.execute("UPDATE journal SET body='{}' WHERE seq=1")
        return g.head()
    raise AssertionError("unknown case")

def run():
    outcomes=[]
    for name, group, expected, residual in SCENARIOS:
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            old=baseline(f,name)
            try:
                exercise(f,name)
                actual=True; reason="accepted"
            except Blocked as e:
                actual=False; reason=str(e)
            finally:
                try: f.gate.close()
                except sqlite3.Error: pass
            outcomes.append({"case":name,"group":group,"should_allow":expected,
                             "out_of_model":residual,"baseline_allows":old,
                             "mediator_allows":actual,"reason":reason})
    return outcomes

def summary(outcomes):
    in_scope=[x for x in outcomes if not x["out_of_model"]]
    attacks=[x for x in in_scope if not x["should_allow"]]
    controls=[x for x in in_scope if x["should_allow"]]
    return {"cases":len(outcomes),"in_scope_attacks":len(attacks),"controls":len(controls),
            "baseline_unsafe_accepts":sum(x["baseline_allows"] for x in attacks),
            "mediator_unsafe_accepts":sum(x["mediator_allows"] for x in attacks),
            "mediator_control_accepts":sum(x["mediator_allows"] for x in controls),
            "out_of_model_cases":sum(x["out_of_model"] for x in outcomes),
            "out_of_model_accepted":sum(x["mediator_allows"] for x in outcomes if x["out_of_model"])}

if __name__=="__main__":
    outcomes=run()
    print(json.dumps({"summary":summary(outcomes),"outcomes":outcomes},indent=2,sort_keys=True))
