"""Exact touch minima and independently checked certificates for Noita pair clauses."""
from collections import defaultdict

from tr1611_clauses import edge_ids

MAX_PROOF_NODES = 30_000
MAX_PROOF_BYTES = 24_000


def group_paths(pairs):
    families = defaultdict(list)
    for glyph, _, path, _ in pairs:
        families[glyph].append(path)
    return families


def reduce_paths(paths):
    """A shorter included path implies every same-glyph superset."""
    reduced = []
    for path in sorted(set(paths), key=lambda p: (p.bit_count(), p)):
        if path <= 0 or path & 1:
            raise ValueError("A path must contain positive edge IDs")
        if all(prior & path != prior for prior in reduced):
            reduced.append(path)
    return reduced


def disjoint_pack(paths, active):
    used, pack = 0, []
    for index in active:
        if not used & paths[index]:
            pack.append(index)
            used |= paths[index]
    return pack


def exact_bound(families, check):
    """Return min witnesses and refutations at one fewer touch, per glyph."""
    records = []
    nodes = 0

    def find(paths, active, left):
        nonlocal nodes
        check()
        nodes += 1
        if nodes > MAX_PROOF_NODES:
            raise TimeoutError("Frozen certificate search node limit")
        if not active:
            return [], None
        pack = disjoint_pack(paths, active)
        if len(pack) > left:
            return None, {"pack": pack}
        branch = active[0]
        children = []
        for edge in edge_ids(paths[branch]):
            bit = 1 << edge
            witness, proof = find(paths, [i for i in active if not paths[i] & bit], left - 1)
            if witness is not None:
                return [edge, *witness], None
            children.append(proof)
        return None, {"branch": branch, "children": children}

    for glyph, raw in sorted(families.items()):
        paths = reduce_paths(raw)
        if not paths:
            continue
        active = list(range(len(paths)))
        pack = disjoint_pack(paths, active)
        lower = {"pack": pack}
        for size in range(len(pack), len(paths) + 1):
            witness, failed = find(paths, active, size)
            if witness is not None:
                assert len(witness) == size
                records.append(dict(glyph=glyph, paths=[list(edge_ids(p)) for p in paths],
                                    witness=sorted(witness), lower=lower))
                break
            lower = failed
        else:
            raise AssertionError("Selecting an edge from every path must be feasible")
    return records, nodes


def verify(records, raw=None, check=lambda: None):
    """Replay with sets. Raw families, when supplied, also verify clause reduction."""
    glyphs = [r["glyph"] for r in records]
    assert glyphs == sorted(set(glyphs))
    if raw is not None:
        assert set(glyphs) == {glyph for glyph, paths in raw.items() if paths}
    bound, proof_nodes, branches = 0, 0, 0

    def refute(paths, proof, active, left):
        nonlocal proof_nodes, branches
        check()
        proof_nodes += 1
        assert active and left >= 0
        if set(proof) == {"pack"}:
            pack = proof["pack"]
            assert len(pack) > left and set(pack) <= active
            occupied = set()
            for index in pack:
                assert occupied.isdisjoint(paths[index])
                occupied.update(paths[index])
        else:
            assert set(proof) == {"branch", "children"}
            branch = proof["branch"]
            assert branch in active and left > 0
            branches += 1
            for edge, child in zip(sorted(paths[branch]), proof["children"], strict=True):
                refute(paths, child, {i for i in active if edge not in paths[i]}, left - 1)

    for record in records:
        paths = [frozenset(p) for p in record["paths"]]
        assert paths
        for ordered, path in zip(record["paths"], paths, strict=True):
            assert ordered == sorted(path) and path and min(path) > 0
            assert sum(other <= path for other in paths) == 1
        if raw is not None:
            original = raw[record["glyph"]]
            assert set(paths) <= original
            assert all(any(kept <= candidate for kept in paths) for candidate in original)
        witness = set(record["witness"])
        assert record["witness"] == sorted(witness)
        assert witness <= set.union(set(), *paths)
        assert all(witness & path for path in paths)
        bound += len(witness)
        refute(paths, record["lower"], set(range(len(paths))), len(witness) - 1)
    return dict(bound=bound, proof_nodes=proof_nodes, branch_nodes=branches)


def true_counts(records, support):
    """Count true touches over the contributing literals and over the whole trie."""
    contributing = 0
    for record in records:
        glyph = record["glyph"]
        scope = set()
        for path in record["paths"]:
            assert any(glyph in support[e] for e in path)
            scope.update(path)
        actual = sum(glyph in support[e] for e in scope)
        assert actual >= len(record["witness"])
        contributing += actual
    total = sum(map(len, support.values()))
    assert total >= contributing
    return dict(true_contributing_touches=contributing, true_total_touches=total)
