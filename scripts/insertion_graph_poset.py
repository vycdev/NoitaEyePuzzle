"""Check the fixed-insertion pairwise graph theorem; reads no cipher packet."""
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/insertion_graph_poset_v1"
PIVOT = (-1, 0)


def universe(m):
    return [PIVOT] + [(u, s) for u in range(m) for s in range(1 << m)
                      if not (s >> u) & 1]


def offset(row, bits):
    """Rank minus insertion depth, using the affine theorem independently."""
    u, s = row
    if u < 0:
        return 0
    n = s.bit_count()
    return 1 + n - (s & bits).bit_count() - (n + 2) * ((bits >> u) & 1)


def above(a, b):
    if a == PIVOT:
        return False
    if b == PIVOT:
        return True
    u, s = a
    v, t = b
    return bool((s >> v) & 1) and (t & ~s) == 0


def certificates(vertices):
    """Longest chain plus equally sized proper coloring prove exactness."""
    ordered = sorted(vertices, key=lambda r: (-1 if r == PIVOT else r[1].bit_count(), r))
    depth, parent = {}, {}
    for a in ordered:
        lower = [b for b in depth if above(a, b)]
        p = max(lower, key=lambda b: (depth[b], b)) if lower else None
        parent[a] = p
        depth[a] = 1 + (depth[p] if p is not None else 0)
    if not ordered:
        return [], depth
    a = max(ordered, key=lambda r: (depth[r], r))
    chain = []
    while a is not None:
        chain.append(a)
        a = parent[a]
    return chain, depth


def check_certificates(vertices):
    chain, color = certificates(vertices)
    assert len(chain) == max(color.values(), default=0)
    assert len(set(chain)) == len(chain) and set(chain) <= set(vertices)
    for a, b in itertools.combinations(chain, 2):
        assert above(a, b) or above(b, a)
    for a, b in itertools.combinations(vertices, 2):
        if above(a, b) or above(b, a):
            assert color[a] != color[b]
    return len(chain)


def check(protocol):
    started = time.monotonic()
    pairs = assignments = transitive_chains = subsets = 0
    heights = []
    for m in protocol["pair_owner_counts"]:
        vertices = universe(m)
        for a in vertices:
            assert not above(a, a)
            for b in vertices:
                if above(a, b):
                    for c in vertices:
                        if above(b, c):
                            assert above(a, c)
                            transitive_chains += 1
        for a, b in itertools.combinations(vertices, 2):
            ties = [offset(a, bits) == offset(b, bits) for bits in range(1 << m)]
            assert (above(a, b) or above(b, a)) == (not any(ties))
            pairs += 1
            assignments += len(ties)
        h = check_certificates(vertices)
        assert h == m + 1  # Full row universe, including the pivot row.
        heights.append({"owner_count": m, "vertices": len(vertices), "height": h})
        assert time.monotonic() - started < protocol["budget_seconds"]
    for m in protocol["all_subset_owner_counts"]:
        vertices = universe(m)
        for mask in range(1 << len(vertices)):
            check_certificates([r for i, r in enumerate(vertices) if (mask >> i) & 1])
            subsets += 1
        assert time.monotonic() - started < protocol["budget_seconds"]
    return {"status": "PASS_ABSTRACT_THEOREM_CHECKS", "row_pairs": pairs,
            "pair_assignment_checks": assignments, "transitive_chains_checked": transitive_chains,
            "induced_subsets_with_matching_clique_and_coloring": subsets,
            "full_universe_heights": heights,
            "scope": "Finite checks support the written all-N proof. No cipher packet, new calibration, key recovery or source selection."}


def main():
    raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(raw)
    for path, digest in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    result = check(protocol)
    result["protocol_sha256"] = hashlib.sha256(raw).hexdigest()
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    target = OUT / "RESULT.json"
    if target.exists():
        assert target.read_bytes() == rendered, "Preserve the existing receipt."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(rendered.decode(), end="")


if __name__ == "__main__":
    main()
