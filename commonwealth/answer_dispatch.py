"""P2. Synthetic, single-episode evidence from the scenario author, never the applicant."""
from copy import deepcopy
from .effective_answerability import Report, Disposition, settled
from .procedure_v1.engine import PARTIES, ProceduralEpisode, Refused, canonical, digest, require

VERSION = "answer-dispatch-2"
ACCESS = ("received", "understood", "accessible", "safe", "continuous", "intake_complete")


class AnswerableEpisode(ProceduralEpisode):
    """Each unique service slot binds a delivery scenario to its actual notice."""
    def __init__(self, case, evidence, budget=None, appeal_reviewer_at=0):
        super().__init__(case, budget, appeal_reviewer_at)
        require(type(evidence) is dict, "scenario required")
        self.genesis.update(version=VERSION, evidence=deepcopy(evidence))
        self.head = digest(self.genesis)

    def _serve(self, proceeding, material):
        result = super()._serve(proceeding, material)
        notice = proceeding["notice"]
        notice["proof"] = deepcopy(self.genesis["evidence"].get(notice["id"]))
        proceeding["notices"][-1] = deepcopy(notice)
        return {"notice": deepcopy(notice)}

    def _response_ready(self, proceeding, material):
        super()._response_ready(proceeding, material)
        n = proceeding["notice"]
        require(n["served_at"] + 2 <= n["respond_by"] < self.tick, "full opportunity required")
        proof = n["proof"]
        require(type(proof) is dict and set(proof) == set(PARTIES), "missing party evidence")
        for party in PARTIES:
            facts = proof[party]
            require(type(facts) is dict and all(facts.get(k) is True for k in ACCESS),
                    "unverified opportunity or incomplete intake")
            require(facts.get("unresolved") is False, "unresolved or conflicting review")
        if "petitions" in proceeding:
            return  # P1 checks every appeal reply against the disposition.
        issues = [(o["id"], o["actor"], o["at"]) for o in proceeding["objections"]]
        issues += [("response-" + str(r["at"]), r["actor"], r["at"])
                   for r in proceeding["responses"] if r["position"] == "oppose"]
        for issue, actor, at in issues:
            # Unique command slot in a single episode. A new service requires
            # new scoped evidence even for the same outstanding objection.
            sender = PARTIES.index(actor)
            report = Report(at, n["served_at"], at, at, sender, at, 1, 0, True, None, None, False)
            rows = proof[actor].get("reviews", {})
            require(type(rows) is dict and type(rows.get(issue)) is list, "missing issue review")
            valid = []
            for row in rows[issue]:
                require(type(row) is dict and type(row.get("reviewer")) is int
                        and row["reviewer"] >= len(PARTIES) and type(row.get("at")) is int
                        and row["at"] >= n["served_at"] and row["at"] <= self.tick
                        and all(type(row.get(k)) is bool for k in
                                ("independent", "reviewed", "verified", "addressed", "adverse")),
                        "malformed or out-of-window review")
                valid.append(Disposition(at, n["served_at"], at, row["reviewer"], row["at"],
                                         row["independent"], row["reviewed"], row["verified"],
                                         row["addressed"], row["adverse"]))
            require(settled(report, valid, self.tick), "unsettled or conflicting dispositions")

    def _revision(self, proposal, command, revision):
        d = super()._revision(proposal, command, revision)
        if revision > 1:
            prior = self.dockets[proposal["id"]][-1]
            d["objections"] = deepcopy(prior["objections"])
            for r in prior["responses"]:
                if r["position"] == "oppose":
                    d["objections"].append({"id": "response-" + str(r["at"]), "actor": r["actor"],
                                             "at": r["at"], "grounds": r["account"], "evidence": []})
        return d

    def _command(self, command, available):
        if isinstance(command, dict) and command.get("action") == "execute":
            ident = command.get("proposal")
            if type(ident) is int and ident in self.dockets:
                docket = self.dockets[ident][-1]
                try:
                    self._response_ready(docket, self._material(docket))
                    require(all(a["status"] == "affirm" for a in docket["appeals"]),
                            "pending or adverse appeal")
                except Refused as error:
                    return {"accepted": False, "reason": str(error)}, 0
        return super()._command(command, available)


def replay(journal):
    g = journal["genesis"]
    e = AnswerableEpisode(g["base"]["case"], g["evidence"], g["base"]["budget"],
                          g["procedure"]["appeal_reviewer_at"])
    require(canonical(e.genesis) == canonical(g), "wrong genesis")
    for event in journal["events"]:
        require(canonical(e.step(event["command"])) == canonical(event), "event mismatch")
    e.finish()
    require(canonical(e.journal()) == canonical(journal), "journal mismatch")
    return e.head
