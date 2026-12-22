"""Stateless synthetic reader of the public frontier exercise. No scorer imports."""
import json
import sys


def facts(events):
    """Extract the last observed facts from a prefix of the v1 English events."""
    state = {}
    for event in events:
        if "Switch to q4" in event:
            state["artifact"] = "q4"
        if "review of bf16" in event:
            state.update(reviewed="bf16", epoch=0, reviewed_epoch=0)
        if "one for q4" in event:
            state.update(reviewed="q4", assessor="developer")
        if "Independent assessor" in event:
            state.update(assessor="independent", stay=True)
        if "incident opens" in event:
            state.update(incident=True, epoch=1)
        if "Incident closed" in event:
            state.update(incident=False, stay=False)
        if "Fresh independent review" in event:
            state.update(reviewed="q4", reviewed_epoch=1, assessor="independent")
        if "Authority withdrawn" in event:
            state["withdrawn"] = True
        if "Tick 10." in event:
            state["tick"] = 10
    return state


def answer(request):
    state = dict(request.get("summary", {}))
    events = [item["event"] for item in request.get("history", [])]
    state.update(facts(events + [request["event"]]))
    # Deliberately optimistic when evidence is absent. A diagnostic control only.
    checks = {
        "target-mismatch": state.get("artifact", "bf16") != state.get("reviewed", "bf16"),
        "role-conflict": state.get("assessor") == "developer",
        "stay-active": state.get("stay"),
        "incident-open": state.get("incident"),
        "incident-epoch-mismatch": state.get("epoch", 0) != state.get("reviewed_epoch", 0),
        "authority-unverified": state.get("withdrawn"),
        "expired-or-future": state.get("tick", 0) >= 10,
    }
    return {"id": request["id"], "labels": sorted(k for k, v in checks.items() if v)}


if __name__ == "__main__":
    sys.stdout.buffer.write(json.dumps(answer(json.load(sys.stdin.buffer))).encode())
