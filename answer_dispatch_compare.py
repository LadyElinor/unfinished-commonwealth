"""Emit a Lean witness for each Python access outcome, with other guards satisfied."""
from itertools import product
from pathlib import Path
import sys


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent / "tests"))
    from test_answer_dispatch import ACCESS, setup, decide, execute

    print("import Commonwealth.AnswerDispatch\nopen Commonwealth.AnswerDispatch")
    for bits in product((False, True), repeat=len(ACCESS)):
        episode = setup(**dict(zip(ACCESS, bits)))
        decide(episode)
        outcome = execute(episode)
        flags = ", ".join(str(x).lower() for x in bits)
        print("example : (step ⟨1, some 1, false, false, 2, 6, some ⟨1,2,4,"
              + flags + ",false⟩⟩ .dispatch).sent = " + str(outcome).lower() + " := by decide")


if __name__ == "__main__":
    main()
