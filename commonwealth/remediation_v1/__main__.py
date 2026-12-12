"""Assess a curated Relay-inspired packet; print advisory JSON, never execute."""

import argparse
import json
from pathlib import Path

from .review import review


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field: " + key)
        result[key] = value
    return result


def load_packet(path):
    # Reject ambiguity before JSON can silently replace warnings or findings.
    with path.open("rb") as handle:
        data = handle.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError("packet exceeds 1 MiB")
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique_fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("--as-of", type=int, required=True, help="inclusive observation time in fixture units")
    parser.add_argument("--opportunity", type=Path, help="dated evidence about a missed deadline")
    args = parser.parse_args()
    packet = load_packet(args.packet)
    if args.opportunity:
        from .opportunity import assess
        try:
            result = assess(packet, load_packet(args.opportunity), as_of=args.as_of)
        except ModuleNotFoundError as exc:
            if exc.name != "geometric_reasoner":
                raise
            parser.error("Install GeometricReasoner 0.2.0 for --opportunity")
    else:
        result = review(packet, as_of=args.as_of)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
