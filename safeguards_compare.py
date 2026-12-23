"""Generate finite Lean comparisons against observed Python outcomes."""
import sys
if "--commonwealth" in sys.argv:
    from commonwealth.safeguards_experiment import kernel_profiles, admission_profiles, cost_profiles, delivery_profiles
    from commonwealth.independent_safeguards import problems, admission
    module = "Commonwealth.IndependentSafeguards"
else:
    from safeguards_experiment import kernel_profiles, admission_profiles, cost_profiles, delivery_profiles
    from independent_safeguards import problems, admission
    module = "IndependentSafeguards"

def b(v):
    return "true" if v else "false"

def seq(values):
    return "[" + ", ".join(map(str, values)) + "]"

def st(values):
    return "⟨" + ", ".join(map(str, values)) + "⟩"

def key(k):
    return f"({k[0]}, {k[1]}, {k[2]})"

def row(r):
    return st((r.source, r.role, seq(r.roots), seq(r.controllers), b(r.admitted), seq(r.verdicts)))

print("import", module)
print("open IndependentSafeguards")
for reviewed, rows, _ in kernel_profiles():
    print(f"example : gate {seq(reviewed)} {seq(map(row, rows))} = {b(not problems(reviewed, rows))} := by decide")
for args, _ in admission_profiles():
    now, issued, expires, scope, pin, sep, carried, ticks = args
    print(f"example : admission {now} {issued} {expires} {b(scope)} {b(pin)} {b(sep)} {b(carried)} {seq(ticks)} = {b(admission(*args))} := by decide")
for p, _ in cost_profiles():
    lines = seq(st((key(l.key), l.required, l.available, l.allocation)) for l in p.lines)
    print(f"example : costComplete {seq(map(key, p.roster))} {lines} = {b(p.complete())} := by decide")
for d, _ in delivery_profiles():
    print(f"example : deliveryComplete {d.required} {d.received} = {b(d.complete())} := by decide")
