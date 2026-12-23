"""Generate Lean checks from the Python implementation, not the expectation oracle."""
from dataclasses import fields
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from commonwealth.formation import eligible, duty_status
from commonwealth.formation_experiment import profile_rows, duty_rows, trials


def b(value):
    return "true" if value else "false"


def opt(value):
    return "none" if value is None else f"(some {b(value)})"


def struct(values):
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def scope(v):
    return struct(getattr(v, f.name) for f in fields(v))


def bound(v):
    return struct((scope(v.scope), v.issued, v.expires, opt(v.checked), opt(v.live)))


def record(v):
    if v is None:
        return "none"
    return "(some " + struct((bound(v.binding), *(opt(getattr(v, f.name))
                            for f in fields(v)[1:]))) + ")"


def proposal(p):
    return struct((scope(p.scope), p.now, "." + p.kind, opt(p.public_reliance),
                   p.resource_owner, opt(p.protected_duties_preserved)))


def duty_key(r):
    return struct(r.key)


def receipt(r):
    return ("none" if r is None else "(some " + struct((duty_key(r),
            opt(r.fulfilled), opt(r.independently_verified))) + ")")


def generate():
    yield "import Commonwealth.Formation"
    yield "open Commonwealth.Formation"
    yield "set_option maxRecDepth 2048"
    for args in [*(a for a, _ in profile_rows()), *(t.args for t in trials())]:
        p, c, m, s, r = args
        yield "example : eligible " + " ".join((proposal(p), *(record(v) for v in
            (c, m, s, r)))) + f" = {b(eligible(*args))} := by decide"
    label = {"open": "open", "settled": "settled", "unresolved": "unresolved",
             "not_established": "notEstablished"}
    for d, r, _ in duty_rows():
        expr = struct((duty_key(d), opt(d.established)))
        yield f"example : dutyStatus {expr} {receipt(r)} = .{label[duty_status(d,r)]} := by decide"


def main():
    lines = list(generate())
    dst = HERE / ".lake" / "FormationComparison.lean"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(dst)],
                   cwd=HERE, check=True)
    print(f"{len(lines) - 3} formation and duty comparisons passed.")


if __name__ == "__main__":
    main()
