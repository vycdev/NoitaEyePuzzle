"""Necessary touch clauses for common-reset Noita practice decks."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations

from tr1611_clauses import edge_ids, export, oracle, scan, signatures


@dataclass(frozen=True)
class Layout:
    parents: tuple
    labels: tuple
    paths: tuple

    @property
    def histories(self):
        histories = [()]
        for parent, glyph in zip(self.parents[1:], self.labels[1:], strict=True):
            histories.append(histories[parent] + (glyph,))
        return histories


def layout(cipher):
    """Assign first-encounter edge IDs, with each edge named by its child."""
    parents, labels, paths, children = [-1], [None], [], {}
    for row in cipher:
        node, path = 0, []
        for glyph in row:
            edge = children.get((node, glyph))
            if edge is None:
                edge = children[node, glyph] = len(parents)
                parents.append(node)
                labels.append(glyph)
            path.append(edge)
            node = edge
        paths.append(tuple(path))
    return Layout(tuple(parents), tuple(labels), tuple(paths))


def scope_after_forks(tree, length):
    """Select a fixed topology-only union before inspecting any pair clauses."""
    degree = [0] * len(tree.parents)
    for parent in tree.parents[1:]:
        degree[parent] += 1
    chosen = set()
    for path in tree.paths:
        for i, edge in enumerate(path):
            if degree[tree.parents[edge]] > 1:
                chosen.update(path[i:i + length])
    return tuple(sorted(chosen))


@dataclass(frozen=True)
class PairFilters:
    within: tuple
    fork: tuple
    subsumed: tuple
    comparable_cross_body: tuple
    raw: int

    @property
    def glyph_count(self):
        return len({c[0] for c in self.fork})


def partition(result):
    """Deduplicate disjunctions and identify the fork extension to baseline A."""
    groups = {"within": {}, "fork": {}, "comparable_cross_body": {}}
    parents, labels, depths = (result[k] for k in ("parents", "labels", "depths"))
    for clause in result["pairs"]:
        glyph, (a, b), path, _ = clause
        if depths[a] > depths[b]:
            a, b = b, a
        gap = depths[b] - depths[a]
        if path.bit_count() != gap:
            group = "fork"
        else:
            child = b
            while parents[child] != a:
                child = parents[child]
                assert child > 0
            group = "within" if labels[child] == glyph else "comparable_cross_body"
        groups[group].setdefault((glyph, path), clause)

    within_paths = defaultdict(set)
    for glyph, path in groups["within"]:
        within_paths[glyph].add(path)
    strict, subsumed = [], []
    for (glyph, path), clause in groups["fork"].items():
        target = subsumed if any(p & path == p for p in within_paths[glyph]) else strict
        target.append(clause)
    return PairFilters(tuple(groups["within"].values()), tuple(strict), tuple(subsumed),
                       tuple(groups["comparable_cross_body"].values()), len(result["pairs"]))


def audit(cipher, n, readers, cutoff, result, tree, filters):
    """Check the pinned export, edge numbering and classification with prefix tuples."""
    histories = tree.histories
    assert (tree.parents, tree.labels) == (tuple(result["parents"]), tuple(result["labels"]))
    assert all(result["terminals"][b] == path[-1] for b, path in enumerate(tree.paths))
    for edge, (body, depth) in enumerate(result["references"][1:], 1):
        assert tree.paths[body][depth] == edge
        assert histories[edge] == tuple(cipher[body][:depth + 1])

    expected = oracle(cipher, n, readers, cutoff)
    assert signatures(result) == expected
    sightings = [
        {(glyph, tuple(row[:depth])) for depth, glyph in enumerate(row)} for row in cipher
    ]
    groups = [set(), set(), set()]
    for glyph, (a, b), edges, _ in (item for item in expected if len(item[1]) == 2):
        if any({(glyph, a), (glyph, b)} <= s for s in sightings):
            groups[0].add((glyph, edges))
        elif a[:len(b)] != b and b[:len(a)] != a:
            groups[1].add((glyph, edges))
        else:
            groups[2].add((glyph, edges))

    def key(clause):
        record = export(result, clause)
        for obs in record["observations"]:
            row = cipher[obs["body"]]
            assert obs["depth"] == len(histories[obs["node"]])
            assert tuple(row[:obs["depth"]]) == histories[obs["node"]]
            assert row[obs["depth"]] == record["glyph"]
        return record["glyph"], frozenset(histories[e] for e in record["edges"])

    def keyed(clauses):
        found = {key(c) for c in clauses}
        assert len(found) == len(clauses)
        return found

    subsumed = {(g, f) for g, f in groups[1] if any(a == g and p <= f for a, p in groups[0])}
    assert keyed(filters.within) == groups[0]
    assert keyed(filters.fork) == groups[1] - subsumed
    assert keyed(filters.subsumed) == subsumed
    assert keyed(filters.comparable_cross_body) == groups[2]
    # A uniquely labeled path determines both endpoints. A different class
    # therefore cannot contribute another disjunction for the same path/glyph.
    assert all(a.isdisjoint(b) for a, b in combinations(groups, 2))


def touch_index(mask, n):
    """An omitted edge is unrestricted. An empty value forbids every glyph."""
    if any(edge <= 0 for edge in mask):
        raise ValueError("Touch masks use positive child-prefix edge IDs")
    specified = 0
    allowed = [0] * n
    for edge, glyphs in mask.items():
        edge_bit = 1 << edge
        specified |= edge_bit
        for glyph in glyphs:
            if not 0 <= glyph < n:
                raise ValueError("Glyph outside deck")
            allowed[glyph] |= edge_bit
    return specified, allowed


def first_violation(clauses, indexed_mask):
    """Return a witness only if every path edge forbids its glyph."""
    specified, allowed = indexed_mask
    for clause in clauses:
        glyph, _, path, _ = clause
        if path & (allowed[glyph] | ~specified) == 0:
            return clause
    return None


def first_violation_literal(clauses, mask):
    """Set-based reference for the partial-mask guard."""
    for clause in clauses:
        glyph, _, path, _ = clause
        if all(e in mask and glyph not in mask[e] for e in edge_ids(path)):
            return clause
    return None
