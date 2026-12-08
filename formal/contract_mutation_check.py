"""Exercise the source audit on single-field changes in disposable copies."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from source_audit import HERE, audit


def substitute(original, target, field, replacement):
    with original.open(encoding="utf-8", newline="") as src:
        reader = csv.DictReader(src, delimiter="\t", quoting=csv.QUOTE_NONE)
        rows = list(reader)
    row, = [r for r in rows if r["id"] == "A1"]
    row[field] = replacement
    with target.open("w", encoding="utf-8", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=reader.fieldnames, delimiter="\t",
                                quotechar=None, quoting=csv.QUOTE_NONE, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    cases = [
        ("map", "lean", "Commonwealth.Method.zeroFill", "Changed reviewed lean for A1"),
        ("map", "reference", "commonwealth/engine.py#transition", "Changed reviewed reference for A1"),
        ("contract", "proposition", "False", "type mismatch"),
    ]
    original_map, original_contracts = HERE / "source_map.tsv", HERE / "source_contracts.tsv"
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for source, field, value, diagnostic in cases:
            mapped, contracts = original_map, original_contracts
            if source == "map":
                mapped = root / "map.tsv"
                substitute(original_map, mapped, field, value)
            else:
                contracts = root / "contracts.tsv"
                substitute(original_contracts, contracts, field, value)
            try:
                audit(mapped, contracts, root / "build")
            except (ValueError, RuntimeError) as exc:
                if diagnostic not in str(exc):
                    raise
            else:
                raise AssertionError(f"Source audit accepted changed A1 {field}")
            print(f"Rejected changed A1 {field}", flush=True)


if __name__ == "__main__":
    main()
