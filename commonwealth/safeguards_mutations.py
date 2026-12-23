"""Test the published oracle by weakening one protection at a time."""
from pathlib import Path
import subprocess
import sys
import tempfile
import json

if __package__:
    from . import independent_safeguards, safeguards_experiment
else:
    import independent_safeguards, safeguards_experiment

MUTATIONS = {
    "allow-unadmitted": ("if not r.admitted:", "if False:"),
    "allow-adverse": ("any(v != 1 for v in r.verdicts)", "all(v != 1 for v in r.verdicts)"),
    "ignore-shared-lineage": ("r.source == s.source or r.lineage.intersection(s.lineage)", "r.source == s.source"),
    "ignore-reviewed-lineage": ("if r.lineage.intersection(reviewed_lineage):", "if False:"),
    "ignore-policy-pin": ("not digest_ok(expected_policy_pin) or policy.pin() != expected_policy_pin or ", ""),
    "ignore-journal-pin": ("j.pin() == c.pin,", "True,"),
    "ignore-carried-concern": ("not policy.carried, tuple", "True, tuple"),
    "ignore-copied-artifact": ("all(len(origins[r.record]) == 1 for r in j.rows)", "True"),
    "ignore-age": ("issued <= now < expires", "True"),
    "ignore-cost-roster": (" and set(keys) == set(self.roster)", ""),
    "allow-reused-allocation": ("and len({l.allocation for l in self.lines}) == len(self.lines)", ""),
    "allow-partial-delivery": ("return 0 < self.required <= self.received", "return 0 < self.required"),
}

def main():
    src = Path(independent_safeguards.__file__).read_text(encoding="utf-8")
    experiment = Path(safeguards_experiment.__file__).read_text(encoding="utf-8")
    detected = []
    for name, (old, new) in MUTATIONS.items():
        assert src.count(old) == 1, name
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder/"independent_safeguards.py").write_text(src.replace(old,new), encoding="utf-8")
            (folder/"safeguards_experiment.py").write_text(experiment, encoding="utf-8")
            run = subprocess.run([sys.executable, str(folder/"safeguards_experiment.py")],
                                 capture_output=True, text=True)
            result = json.loads(run.stdout)
            assert run.returncode == 1 and (result["unexpected"] or result["kernel_mismatches"]
                                           or result["admission_mismatches"] or result["cost_mismatches"] or result["delivery_mismatches"]), name
            detected.append(name)
    print(f"{len(detected)}/{len(MUTATIONS)} safety mutations detected: " + ", ".join(detected))

if __name__ == "__main__":
    main()
