"""Build valid, deliberately changed versions in temporary directories.
Each original witness must pass, and its identical proof must then be rejected.
"""
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
MUTATIONS = (
    ("proposal expiry", "Workshop", "s.tick < b.expires", "s.tick ≤ b.expires",
     'current {fixture := ⟨[],0,0⟩, tick := 3} ⟨1,0,0,3⟩ = false'),
    ("fresh successor observation", "Workshop", "guard (worker && fresh s)", "guard worker",
     'step {fixture := ⟨[.valid 1], 2, 1⟩, generation := 2} (.worker 2) (.propose .qualityStream) = none'),
    ("retained counterstory", "Workshop", "method := .zeroFill, proposals := retired",
     "method := .zeroFill, proposals := retired, challenges := []",
     '((step {fixture := ⟨[.valid 1],2,1⟩, challenges := [("counterstory-3","observe-1")]} '
     '.keeper (.handoff ⟨[.valid 2],2,1⟩)).map State.challenges) = some [("counterstory-3","observe-1")]'),
    ("post-budget review limit", "Workshop", "s.reviews < 32", "s.reviews ≤ 32",
     'debit {fixture := ⟨[],0,0⟩, count := 288, reviews := 32} .neighbor (.counterstory "observe-1") = none'),
    ("positive-only discharge", "PublicCommitment",
     "if hasDisposition c records now false then .conflict else .settled", ".settled",
     "PublicCommitment.concernStatus ⟨1,2,1,2⟩ "
     "[⟨1,2,2,true,some true⟩,⟨1,2,2,true,some false⟩] 2 = .conflict"),
    ("override denominator", "Institutions", "3*v.yes ≥ 2*v.seats", "3*v.yes ≥ 2*(v.yes + v.no)",
     "Assembly.passes true ⟨5,2,1,0⟩ = false"),
)


def run(root, *args, good=True):
    result = subprocess.run(args, cwd=root, text=True, capture_output=True)
    if good and result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result


def main():
    for name, module, before, after, proposition in MUTATIONS:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Commonwealth").mkdir()
            for filename in ("lean-toolchain", "lakefile.toml"):
                shutil.copy(HERE / filename, root)
            # Compile definitions alone. A mutant must typecheck before its proof is judged.
            for dependency in dict.fromkeys(["Workshop", module]):
                text = (HERE / "Commonwealth" / f"{dependency}.lean").read_text(encoding="utf-8")
                if dependency == "Institutions":
                    # Only Assembly definitions are needed here. Remove tested theorems by
                    # selecting their exact declaration boundaries in the original module.
                    start, stop = text.index("namespace Assembly"), text.index("theorem passage_requires_quorum")
                    text = ("import Commonwealth.Workshop\nnamespace Commonwealth\n" + text[start:stop]
                            + "end Assembly\nend Commonwealth\n")
                if dependency == "PublicCommitment":
                    # Extract just the actual disposition definitions; the mutation
                    # must compile before checking the unchanged conflict witness.
                    start = text.index("structure Concern")
                    split = text.index("theorem hasDisposition_iff")
                    resume = text.index("inductive ConcernStatus")
                    stop = text.index("theorem settled_iff")
                    text = ("import Std\nnamespace Commonwealth.PublicCommitment\n"
                            + text[start:split] + text[resume:stop]
                            + "end Commonwealth.PublicCommitment\n")
                (root / "Commonwealth" / f"{dependency}.lean").write_text(text, encoding="utf-8")
            file = root / "Commonwealth" / f"{module}.lean"
            source = file.read_text(encoding="utf-8")
            if source.count(before) != 1:
                raise ValueError(f"Ambiguous mutation site for {name}")
            witness = root / "Witness.lean"
            witness.write_text(f"import Commonwealth.{module}\nopen Commonwealth\n"
                               f"example : {proposition} := by decide\n", encoding="utf-8")
            target = "Commonwealth." + module
            run(root, "lake", "build", target)
            run(root, "lake", "env", "lean", str(witness))
            file.write_text(source.replace(before, after), encoding="utf-8")
            run(root, "lake", "build", target)
            verdict = run(root, "lake", "env", "lean", str(witness), good=False)
            if verdict.returncode == 0 or "is false" not in (verdict.stdout + verdict.stderr):
                raise AssertionError(f"{name}: expected a false proposition\n{verdict.stdout}{verdict.stderr}")
            print("Rejected:", name, flush=True)


if __name__ == "__main__":
    main()
