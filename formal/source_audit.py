"""Index source structure and resolve the curated rules against Python, prose and Lean."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def declarations(nodes, prefix=""):
    for node in nodes:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            name = prefix + node.name
            yield {"name": name, "line": node.lineno, "end": node.end_lineno}
            if isinstance(node, ast.ClassDef):
                yield from declarations(node.body, name + ".")


def headings(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        line = line.lstrip()
        marker = re.match(r"^(`{3,}|~{3,})(.*)$", line)
        if marker:
            token, rest = marker.groups()
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not rest.strip():
                fence = None
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if fence is None and match:
            yield {"name": match[2], "level": len(match[1]), "line": number}


def audit():
    out = HERE / ".lake"
    out.mkdir(exist_ok=True)
    python = sorted((ROOT / "commonwealth").rglob("*.py"))
    docs = sorted((ROOT / "docs").glob("*.md")) + sorted(ROOT.glob("*.md"))
    inventory = {}
    for path in python + docs:
        content = path.read_bytes()
        source = content.decode("utf-8")
        kind = "declarations" if path.suffix == ".py" else "headings"
        entries = list(declarations(ast.parse(source).body) if kind == "declarations" else headings(source))
        inventory[path.relative_to(ROOT).as_posix()] = {
            "sha256": hashlib.sha256(content).hexdigest(), kind: entries}
    with (HERE / "source_map.tsv").open(encoding="utf-8") as file:
        rules = list(csv.DictReader(file, delimiter="\t"))
    if len({r["id"] for r in rules}) != len(rules):
        raise ValueError("Duplicate source-map identifier")
    def locator(path, kind, point):
        return f"⟨{json.dumps(path)}, .{kind}, {json.dumps(point['name'], ensure_ascii=False)}, {point['line']}⟩"

    lines = ["import Commonwealth", "open Commonwealth.Corpus", "namespace SourceBindings",
             "set_option maxRecDepth 10000", "set_option maxHeartbeats 5000000"]
    groups = []
    for i, (path, record) in enumerate(inventory.items()):
        key, kind = ("declarations", "declaration") if "declarations" in record else ("headings", "heading")
        groups.append(f"file{i}")
        entries = ",\n".join(locator(path, kind, point) for point in record[key])
        lines.append(f"def file{i} : List Locator := [{entries}]")
    lines.append(f"def index : List Locator := [{', '.join(groups)}].flatten")
    mapped = []
    for r in rules:
        path, symbol = r["reference"].split("#")
        positions = [d for d in inventory[path]["declarations"] if d["name"] == symbol]
        sections = inventory[r["document"]]["headings"]
        matches = [h for h in sections if h["name"] == r["section"] or
                   (r["section"] == "@title" and h["level"] == 1)]
        if len(positions) != 1 or len(matches) != 1:
            raise ValueError(f"Missing or ambiguous locator for {r['id']}")
        if not re.fullmatch(r"Commonwealth(?:\.[A-Za-z_][A-Za-z_0-9]*)+", r["lean"]):
            raise ValueError(f"Malformed Lean declaration for {r['id']}")
        r.update(source_line=positions[0]["line"], source_end=positions[0]["end"],
                 document_line=matches[0]["line"])
        lines.append("#check " + r["lean"])
        mapped.append(f"⟨{json.dumps(r['id'])}, {locator(path, 'declaration', positions[0])}, "
                      f"{locator(r['document'], 'heading', matches[0])}⟩")
    lines.append(f"def rules : List Rule := [{', '.join(mapped)}]")
    lines.append("theorem all_mapped_references_resolve : linked index rules = true := by decide")
    lines.append("end SourceBindings")
    check = out / "SourceBindings.lean"
    check.write_text("\n".join(lines) + "\n", encoding="utf-8")
    subprocess.run(["lake", "build"], cwd=HERE, check=True)
    result = subprocess.run(["lake", "env", "lean", str(check)], cwd=HERE, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    report = {"baseline": "ae5037b0dcf1e51a6f30614996ffcd0bbb01f584",
              "indexed": "commonwealth/**/*.py; docs/*.md; root *.md",
              "source_files": inventory, "rules": rules}
    (out / "source-index.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(python)} Python files, {len(docs)} documents, {len(rules)} rule mappings resolved.")


if __name__ == "__main__":
    audit()
