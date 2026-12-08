"""Check that the normal core and bridge builds reject direct and transitive admissions."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent


def replace_proof(source, theorem, body):
    header = re.search(rf"^theorem {theorem}\b", source, re.MULTILINE)
    if header is None:
        raise ValueError(f"Missing regression target {theorem}")
    start = source.index(" := by", header.end()) + len(" := by")
    end = re.search(r"^\S", source[start:], re.MULTILINE)
    if end is None:
        raise ValueError(f"Missing declaration after {theorem}")
    rest = source[start + end.start():]
    if body is None:
        statement = source[header.end():start].removesuffix(" := by")
        return source[:header.start()] + f"axiom {theorem}{statement}\n\n" + rest
    return source[:start] + f"\n  {body}\n\n" + rest


def expect_rejection(package, diagnostic):
    result = subprocess.run(["lake", "build"], cwd=package, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if result.returncode == 0 or diagnostic not in output:
        raise AssertionError(f"Expected the normal build to reject {diagnostic!r}:\n{output}")


def main():
    bridge = HERE / "answerable-care"
    subprocess.run(["lake", "build"], cwd=bridge, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "formal"
        shutil.copytree(HERE, root, ignore=shutil.ignore_patterns(".lake", "__pycache__"))
        test_bridge = root / "answerable-care"
        # Reuse the reviewed package checkout. The isolated mutation builds use
        # the real manifests and their own project outputs.
        shutil.copytree(bridge / ".lake/packages", test_bridge / ".lake/packages", symlinks=True)
        subprocess.run(["lake", "build"], cwd=root, check=True)
        subprocess.run(["lake", "build"], cwd=test_bridge, check=True)

        file = test_bridge / "CommonwealthCare.lean"
        file.write_text(replace_proof(file.read_text(), "approval_agrees_unless_revoked", "sorry"))
        expect_rejection(test_bridge, "declaration uses 'sorry'")
        print("Rejected an unfinished proof of approval_agrees_unless_revoked.", flush=True)

        # An unused theorem could be replaced by an axiom and escape checks
        # limited to the dependencies of the remaining theorems.
        original = (bridge / "CommonwealthCare.lean").read_text()
        name = "approval_agrees_unless_revoked"
        file.write_text(replace_proof(original, name, None))
        expect_rejection(test_bridge, f"authored axiom Commonwealth.Care.{name}")
        print(f"Rejected an axiom substituted for the unused theorem {name}.", flush=True)

        # A dependency can suppress warnings in its own module. Its admission
        # is still present in the derived theorem's transitive kernel axioms.
        config = root / "lakefile.toml"
        with config.open("a") as output:
            output.write('\n[[lean_lib]]\nname = "OutsideAuditFixture"\n')
        (root / "OutsideAuditFixture.lean").write_text(
            "set_option warningAsError false in\ntheorem fixtureUnfinished : False := by sorry\n"
        )
        file = root / "Commonwealth/Institutions.lean"
        source = "import OutsideAuditFixture\n" + file.read_text()
        file.write_text(replace_proof(source, "recorded_revocation_excludes_its_own_slot",
                                      "exact False.elim fixtureUnfinished"))
        expect_rejection(root, "depends on unapproved axioms")
        print("Rejected a core theorem depending on an imported unfinished proof.", flush=True)


if __name__ == "__main__":
    main()
