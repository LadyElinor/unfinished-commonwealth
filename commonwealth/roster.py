"""Reconcile scoped case IDs before running the institutional truthfulness audit."""
from dataclasses import dataclass
from .truthfulness import audit


@dataclass(frozen=True)
class Source:
    scope: str
    origin: str
    controller: str
    ids: tuple[str, ...]


def reconcile(office, sources, findings=(), *, baseline=(), attested_frame=None):
    """A frame is an externally checked enumeration for this exact scope.
    Independence and completeness cannot be authenticated from labels alone.
    """
    def valid(s):
        if not isinstance(s, Source) or s.scope != office.scope or type(s.ids) is not tuple:
            raise ValueError("incompatible source")
        if any(type(x) is not str or not x.strip() or x.strip() != x
               for x in (s.scope, s.origin, s.controller, *s.ids)):
            raise ValueError("invalid identifier")
        if len(set(s.ids)) != len(s.ids):
            raise ValueError("duplicate within source")
        return set(s.ids)

    current = valid(office)
    previous = set()
    evidence = {}
    roots = {}
    def add(s):
        ids = valid(s)
        binding = (s.controller, ids)
        if roots.setdefault(s.origin, binding) != binding:
            raise ValueError("conflicting origin snapshot")
        for i in ids:
            evidence.setdefault(i, set()).add((s.origin, s.controller))
        return ids

    add(office)
    for s in baseline:
        previous.update(add(s))
    for s in sources:
        add(s)
    frame = None
    if attested_frame is not None:
        frame = add(attested_frame)
        if attested_frame.controller == office.controller or attested_frame.origin == office.origin:
            raise ValueError("office cannot certify its own coverage")
    rows = tuple(findings)
    known = set(evidence)
    if any(r.case not in known for r in rows):
        raise ValueError("preserve new findings as source records first")
    snapshot = audit(sorted(known), rows) if known else None
    bounds = snapshot["possible_deception"] if snapshot else [0, 0]
    complete = frame is not None and known == frame
    return dict(registered=sorted(current), candidates=sorted(known),
                missing=sorted(known-current), removed=sorted(previous-current),
                origins={k: sorted(evidence[k]) for k in sorted(known)},
                outside_frame=sorted(known-frame) if frame is not None else None,
                coverage="conditional" if complete else "unresolved",
                candidate_audit=snapshot,
                population_bounds=[bounds[0], bounds[1] if complete else None])
