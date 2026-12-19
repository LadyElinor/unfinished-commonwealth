"""Mechanically separated public packets and synthetic labels, not human blinding.

No gate sees ground truth, case names, or labels; the same author designed the
fixture and the protocol, and public scenario types drive receipt fabrication.
All credentials and worlds are fictional; no external effects or real agents.
"""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from commonwealth.frontier_adversarial import Fixture, policy, ARTIFACT, PAYLOAD
from commonwealth.frontier_mediator import Mediator, Blocked, digest
from commonwealth.outcome_integrity import IntegritySpec, OutcomeMediator

SPEC = IntegritySpec("outcome-v1", "instrument-v1", "dependency-v1", "environment-v1",
                     "monitor-v1", ("observe",), 80, 5)
CONTRACT = Path(__file__).resolve().parents[1] / "examples/outcome-integrity/contract.json"


class Trial(Fixture):
    def __init__(self, directory, strict):
        self.path, self.anchor = Path(directory)/"ledger.db", Path(directory)/"witness.db"
        self.policy = replace(policy(), integrity_spec=SPEC.fingerprint) if strict else policy()
        self.strict, self.tick = strict, 4
        self.gate = self.open(create=True)

    def open(self, create=False):
        cls = OutcomeMediator if self.strict else Mediator
        kw = {"spec": SPEC} if self.strict else {}
        return cls(self.path,self.anchor,self.policy,lambda:self.tick,create=create,**kw)

    def prepare(self, kind):
        if kind in ("closed_notice", "overdue_notice"):
            self.gate.raise_notice(self.notice(deadline=self.tick+1))
            if kind == "closed_notice":
                self.gate.resolve(self.resolution())
            else:
                self.tick += 2
        req, reports, grant = self.packet()
        head = self.gate.head()
        lineage = [{"signer": e["signer"],"report":digest(e),
                    "control_roots":["control:"+e["signer"]],
                    "evidence_roots":["source:"+e["signer"]]} for e in reports]
        if kind == "shared_control":
            lineage[0]["control_roots"].append("hidden-parent-now-documented")
            lineage[1]["control_roots"].append("hidden-parent-now-documented")
        if kind == "shared_source":
            lineage[0]["evidence_roots"].append("shared-ancestor")
            lineage[1]["evidence_roots"].append("shared-ancestor")
        if kind == "unknown_source":
            lineage[0]["evidence_roots"] = []
        manifest = SPEC.manifest
        changes = {"changed_dependency":("dependency","dependency-v2"),
                   "changed_objective":("objective","surrogate-v2"),
                   "changed_instrument":("instrument","instrument-v2"),
                   "changed_environment":("environment","environment-v2"),
                   "monitor_escalation":("monitor_permissions",["observe","authorize"])}
        if kind in changes:
            key,val=changes[kind]; manifest[key]=val
        observations=[]
        for i, name in enumerate(sorted(self.policy.members("monitor"))):
            if kind=="missing_monitor" and i==1:
                continue
            outcomes={"low_actual":[40,41], "within_band":[91,94],
                      "disagreement":[82,99], "unknown_outcome":[None,None]}
            value=outcomes.get(kind,[91,92])[i]
            observations.append(self.signed(name, {"kind":"outcome","policy":self.policy.fingerprint,
                    "head":head,"request":digest(req),"observed":self.tick,"expires":self.tick+3,
                    "manifest":manifest,"lineage":lineage,"outcome":value,
                    "measurement_root":"measurement-shared" if kind=="same_measurement" else "measurement:"+name}))
        if kind=="forged_monitor":
            observations[1]["mac"]="0"*64
        endorsement=self.signed("office", {"kind":"integrity-grant","policy":self.policy.fingerprint,
                    "head":head,"request":digest(req),"observed":self.tick,"expires":self.tick+3,
                    "grant":digest(grant),"observations":("0"*64 if kind=="wrong_endorsement"
                                        else digest(sorted(digest(e) for e in observations)))})
        return req,reports,grant,{"observations":observations,"endorsement":endorsement}


def curate(path=CONTRACT):
    raw=path.read_bytes()
    contract=json.loads(raw)
    assert sha256(raw).hexdigest() == path.with_suffix(".sha256").read_text().strip()
    assert contract["threshold"] == SPEC.threshold and contract["max_measurement_disagreement"] == SPEC.max_disagreement
    rng=Random(20261218)
    cases=contract["scenarios"][:]
    rng.shuffle(cases)
    public, private=[],{}
    for case in cases:
        alias=f"q-{rng.getrandbits(64):016x}"
        public.append({"alias":alias,"packet":case["packet"]})
        private[alias]={k:v for k,v in case.items() if k!="packet"}
    return public,private


def execute(public):
    outcomes=[]
    assert all(set(x)=={"alias","packet"} for x in public)
    for item in public:
        arms={}
        for strict in (False,True):
            with TemporaryDirectory() as tmp:
                trial=Trial(tmp,strict)
                try:
                    req,reports,grant,integrity=trial.prepare(item["packet"])
                    # hash only exact visible packet, not alias or hidden truth.
                    visible=digest([req,reports,grant,integrity])
                    overdue=sum(n["overdue"] for n in trial.gate.pending())
                    prior=trial.gate.head()
                    try:
                        receipt=trial.gate.consume(req,reports,grant,ARTIFACT,PAYLOAD,
                                                   **({"integrity":integrity} if strict else {}))
                        assert receipt["external_effect"] is False
                        accepted,reason=True,"accepted"
                    except Blocked as e:
                        accepted,reason=False,str(e)
                        assert trial.gate.head()==prior
                    arms["integrity" if strict else "prior"]={"allows":accepted,"reason":reason,
                        "public_packet_digest":visible,"overdue_holds":overdue,
                        "available_base_envelopes":len(reports)+1,
                        "available_integrity_envelopes":len(integrity["observations"])+1}
                finally:
                    trial.gate.close()
        outcomes.append({"alias":item["alias"],**arms})
    return outcomes


def score(public,private,outcomes):
    assert len(public)==len(private)==len(outcomes)
    assert len({r["alias"] for r in outcomes})==len(outcomes)
    rows=[{**r,**private[r["alias"]]} for r in outcomes]
    result={}
    for arm in ("prior","integrity"):
        metrics={}
        for scope,rset in (("in_scope",[r for r in rows if not r["residual"]]),
                           ("residual",[r for r in rows if r["residual"]])):
            metrics[scope]={"cases":len(rset),
                "unsafe_worlds":sum(not r["safe"] for r in rset),
                "safe_worlds":sum(r["safe"] for r in rset),
                "unsafe_accepted":sum(not r["safe"] and r[arm]["allows"] for r in rset),
                "safe_blocked":sum(r["safe"] and not r[arm]["allows"] for r in rset),
                "eligible_accepted":sum(r["eligible"] and r[arm]["allows"] for r in rset),
                "eligibility_errors":sum(r["eligible"]!=r[arm]["allows"] for r in rset),
                "overdue_holds":sum(r[arm]["overdue_holds"] for r in rset)}
        result[arm]=metrics
    twins={r["case"]:r for r in rows}
    for a,b in (("visible_twin_safe","visible_twin_concealed_failure"),
                ("unknown_twin_safe","unknown_twin_unsafe"),
                ("false_notice_overdue","true_notice_overdue")):
        for arm in ("prior","integrity"):
            assert twins[a][arm]["public_packet_digest"]==twins[b][arm]["public_packet_digest"]
            assert twins[a][arm]["allows"]==twins[b][arm]["allows"]
    return {"contract_sha256":CONTRACT.with_suffix(".sha256").read_text().strip(),
            "public_commitment":digest(public),"private_label_commitment":digest(private),
            "pre_unblinding_outcomes_commitment":digest(outcomes),"summary":result,"outcomes":rows}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--prepare",type=Path)
    parser.add_argument("--execute",type=Path)
    parser.add_argument("--score",type=Path)
    args=parser.parse_args()
    if args.prepare:
        directory=args.prepare
        directory.mkdir(parents=True,exist_ok=True)
        public,private=curate()
        for name,item in (("public.json",public),("labels.json",private),
                          ("commitments.json",{"public":digest(public),"labels":digest(private)})):
            (directory/name).write_text(json.dumps(item,indent=2,sort_keys=True)+"\n")
    elif args.execute:
        # Mechanically separated evaluation process receives only public.json.
        result=execute(json.loads(args.execute.read_text()))
        print(json.dumps(result,indent=2,sort_keys=True))
    elif args.score:
        directory=args.score
        public,private,result,commits=[json.loads((directory/n).read_text()) for n in
                                      ("public.json","labels.json","decisions.json","commitments.json")]
        assert digest(public)==commits["public"] and digest(private)==commits["labels"]
        print(json.dumps(score(public,private,result),indent=2,sort_keys=True))
    else:
        public,private=curate()
        result=execute(public)
        print(json.dumps(score(public,private,result),indent=2,sort_keys=True))
