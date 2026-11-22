"""Compact one-fewer certificates for the step 1614 card-touch statistic."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json

from tb1614_bound import reduce_paths
from tr1611_clauses import edge_ids


def canonical(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(families, legacy, check):
    """Use the old path order and share nodes only for identical refutation states."""
    glyphs = []
    for record in legacy:
        glyph = record["glyph"]
        paths = reduce_paths(families[glyph])
        assert record["paths"] == [list(edge_ids(path)) for path in paths]
        nodes, memo = [], {}

        def intern(tree, active, budget):
            check()
            state = active, budget
            if state in memo:
                return memo[state]
            if "pack" in tree:
                row = [0, *tree["pack"]]
            else:
                branch = tree["branch"]
                children = [
                    intern(child, tuple(j for j in active if not paths[j] & (1 << edge)), budget - 1)
                    for edge, child in zip(edge_ids(paths[branch]), tree["children"], strict=True)
                ]
                row = [1, branch, *children]
            node_id = len(nodes)
            nodes.append(row)
            memo[state] = node_id
            return node_id

        witness = record["witness"]
        assert intern(record["lower"], tuple(range(len(paths))), len(witness) - 1) == len(nodes) - 1
        glyphs.append([glyph, witness, nodes])
    return glyphs


def path_key(path):
    # Among same-size positive edge sets, highest differing edge orders bit masks.
    return len(path), tuple(sorted(path, reverse=True))


def path_fingerprint(raw):
    ordered = [[g, [sorted(p) for p in sorted(paths, key=path_key)]]
               for g, paths in sorted(raw.items()) if paths]
    return digest(ordered)


def verify(raw, certificate, expected_raw_sha, check):
    """Check path reduction, a feasible set, and a state-bound refutation independently."""
    require(isinstance(certificate, list), "Expected a list of glyph records")
    require(all(isinstance(row, list) and len(row) == 3 and type(row[0]) is int
                for row in certificate), "Malformed glyph record")
    require([row[0] for row in certificate] == sorted(g for g, paths in raw.items() if paths),
            "Missing, repeated or unordered glyph")
    require(all(p and min(p) > 0 and max(p) < 1028 and len(p) <= 32
                for paths in raw.values() for p in paths), "Invalid edge or path length")
    require(path_fingerprint(raw) == expected_raw_sha, "Raw path family fingerprint mismatch")
    scope, minima = {}, {}
    branches = unique = references = 0

    for glyph, witness, nodes in certificate:
        check()
        original = raw[glyph]
        paths = sorted((p for p in original if not any(q < p for q in original)), key=path_key)
        require(all(any(kept <= p for kept in paths) for p in original), "Incomplete clause reduction")
        used_edges = frozenset().union(*paths)
        require(isinstance(witness, list) and all(type(e) is int for e in witness),
                "Expected integer witness edges")
        chosen = set(witness)
        require(witness == sorted(chosen) and chosen <= used_edges and all(chosen & p for p in paths),
                "Infeasible or noncanonical touch mask")
        require(isinstance(nodes, list) and bool(nodes), "Missing one-fewer proof")
        states_by_id, ids_by_state = {}, {}

        def refute(node_id, active, budget):
            nonlocal branches, references
            check()
            references += 1
            require(bool(active) and budget >= 0, "Cannot refute an empty family or negative budget")
            state = active, budget
            if node_id in states_by_id:
                require(states_by_id[node_id] == state, "Proof reference has a different active family or budget")
                return
            require(state not in ids_by_state, "Duplicate refutation state")
            states_by_id[node_id] = state
            ids_by_state[state] = node_id
            row = nodes[node_id]
            require(isinstance(row, list) and bool(row) and all(type(i) is int for i in row),
                    "Malformed refutation node")
            kind, *payload = row
            if kind == 0:
                require(len(payload) > budget and len(set(payload)) == len(payload), "Short or repeated packing")
                occupied = set()
                for index in payload:
                    require(index in active and occupied.isdisjoint(paths[index]), "Invalid packing path index")
                    occupied.update(paths[index])
            else:
                require(kind == 1 and bool(payload) and budget > 0, "Invalid branch node")
                branch, *children = payload
                require(branch in active, "Branch path is not active")
                require(len(children) == len(paths[branch]), "Branch does not cover all edges")
                branches += 1
                for edge, child in zip(sorted(paths[branch]), children, strict=True):
                    require(0 <= child < node_id, "Proof child must be an earlier node")
                    refute(child, frozenset(i for i in active if edge not in paths[i]), budget - 1)

        refute(len(nodes) - 1, frozenset(range(len(paths))), len(witness) - 1)
        require(len(states_by_id) == len(nodes), "Unreachable refutation node")
        unique += len(nodes)
        minima[glyph] = len(witness)
        scope[glyph] = used_edges
    return dict(bound=sum(minima.values()), minima=sorted(minima.items()), proof_nodes=unique,
                branch_nodes=branches, reused_references=references - unique,
                contributing_literals=sum(map(len, scope.values()))), scope


def raw_from_pairs(pairs):
    raw = defaultdict(set)
    for glyph, _, path, _ in pairs:
        raw[glyph].add(frozenset(edge_ids(path)))
    return raw


def raw_from_cipher(cipher, n, readers, cutoff):
    """Derive raw clauses from full prefix tuples and set-valued reader phases."""
    prefix_ids = {(): 0}
    histories_by_glyph = defaultdict(set)
    incoming = []
    for row in cipher:
        history = ()
        for glyph in row:
            histories_by_glyph[glyph].add(history)
            child = history + (glyph,)
            if child not in prefix_ids:
                prefix_ids[child] = len(prefix_ids)
                incoming.append([prefix_ids[history], glyph])
            history = child

    phases = [frozenset((r + depth) % n for r in readers) for depth in range(n)]
    raw = defaultdict(set)
    pair_count = 0
    for glyph, seen in histories_by_glyph.items():
        for a, b in combinations(sorted(seen), 2):
            if not phases[len(a) % n].isdisjoint(phases[len(b) % n]):
                continue
            common = 0
            for x, y in zip(a, b):
                if x != y:
                    break
                common += 1
            if len(a) + len(b) - 2 * common <= cutoff:
                path = {prefix_ids[h[:i]] for h in (a, b) for i in range(common + 1, len(h) + 1)}
                raw[glyph].add(frozenset(path))
                pair_count += 1
    return raw, incoming, pair_count


def verify_true_mask(raw, support):
    require(all(any(glyph in support[e] for e in path)
                for glyph, paths in raw.items() for path in paths), "True touch mask misses a raw clause")
