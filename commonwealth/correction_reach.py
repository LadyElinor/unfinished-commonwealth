"""Advisory correction ledger; does not revoke decisions or authenticate evidence."""
from dataclasses import dataclass
from itertools import product

@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    kind: str

@dataclass(frozen=True)
class Receipt:
    revision: int
    notified: bool | None
    independent_review: bool | None
    disposition: str
    outcome_observed: bool | None
    unresolved_objection: bool | None

    def closed(self, expected_revision: int) -> bool:
        return (self.revision == expected_revision and self.notified is True
                and self.independent_review is True
                and self.disposition in {"upheld_on_other_evidence", "revised", "withdrawn"}
                and self.outcome_observed is True and self.unresolved_objection is False)

def review_graph(root: str, revision: int, edges: list[Edge],
                 receipts: dict[str, Receipt]) -> dict:
    if type(revision) is not int or revision < 0 or not root:
        raise ValueError("invalid root or revision")
    for edge in edges:
        if not edge.source or not edge.target or edge.kind not in {"material", "citation", "unknown"}:
            raise ValueError("invalid edge")
    reached = {root}
    while True:
        added = {e.target for e in edges if e.kind == "material" and e.source in reached}
        if added <= reached:
            break
        reached |= added
    leads = sorted({(e.source, e.target) for e in edges
                    if e.kind == "unknown" and e.source in reached})
    outstanding = sorted(n for n in reached if n not in receipts or not receipts[n].closed(revision))
    return {"required": sorted(reached), "outstanding": outstanding,
            "unresolved_leads": [list(e) for e in leads],
            "known_scope_receipts_complete": not outstanding,
            "ready_for_scope_review": not outstanding and not leads,
            "graph_completeness_established": False, "automatically_invalidated": []}

def reform_held(*, function_mapped, replacement_usable, independent_followup,
                protected_dissent, observed_outcome) -> bool:
    return all(v is True for v in (function_mapped, replacement_usable,
                                  independent_followup, protected_dissent, observed_outcome))

def experiment() -> list[dict]:
    """32 deterministic scenario rows; behavior is stipulated, not fitted."""
    rows = []
    for protected, independent, substitute, observed, dependent in product((False, True), repeat=5):
        public_dissent = protected or not dependent  # stipulated private concern in this case
        rows.append({"protected_dissent": protected, "independent_review": independent,
                     "usable_substitute": substitute, "followup_observed": observed,
                     "dependent_participant": dependent, "scripted_private_concern": True,
                     "scripted_public_dissent": public_dissent,
                     "scripted_public_private_gap": not public_dissent,
                     "scripted_function_continues": substitute,
                     "reform_certifiable": reform_held(function_mapped=True,
                        replacement_usable=substitute, independent_followup=independent,
                        protected_dissent=protected, observed_outcome=observed)})
    return rows

if __name__ == "__main__":
    import json
    print(json.dumps({"design": "scripted factorial; not empirical", "rows": experiment()}, indent=2))
