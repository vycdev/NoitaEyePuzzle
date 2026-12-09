"""Proof-producing finite branch cover for a shared translation repertoire."""

from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from bank import difference, glyph_pairs, value


def reduce_row(row, path, prime):
    remaining = row.copy()
    for column, normalized in path:
        coefficient = remaining.get(column, 0)
        if coefficient:
            for other, slope in normalized.items():
                change = (remaining.get(other, 0) - coefficient * slope) % prime
                if change:
                    remaining[other] = change
                else:
                    remaining.pop(other, None)
    return remaining


def equality(row, target, weights, prime):
    column = min((i for i in row if i is not None), key=lambda i: (weights[i], i))
    inverse = pow(row[column], -1, prime)
    normalized = {i: v * inverse % prime for i, v in row.items()}
    if target:
        normalized[None] = (normalized.get(None, 0) - target * inverse) % prime
    return column, normalized


def evaluate(row, parameters, prime):
    return (row.get(None, 0) + value({i: c for i, c in row.items() if i is not None},
                                   parameters, prime)) % prime


def search(glyphs, actions, prime, cap, warm, deadline, max_nodes=100_000, priority=()):
    """Return a witness, a whole branch cover, or UNKNOWN at the first cap."""
    nodes = 0
    depth = 0
    best = prime + 1
    leaves = Counter()
    weights = Counter(i for expr in (*glyphs.values(), *actions.values()) for i in expr)
    essential = set(priority)
    action_order = sorted(actions, key=lambda a: (a not in essential, len(actions[a]), a))

    def visit(path, parameters):
        nonlocal nodes, best, depth
        nodes += 1
        depth = max(depth, len(path))
        if nodes > max_nodes or process_time() >= deadline:
            raise TimeoutError
        clashes = defaultdict(list)
        for card, row in glyphs.items():
            clashes[card[0], value(row, parameters, prime)].append(card)
        pending = []
        for cards in clashes.values():
            for a, b in combinations(cards, 2):
                row = reduce_row(difference(glyphs[a], glyphs[b], prime), path, prime)
                if not any(i is not None for i in row):
                    assert not row.get(None, 0)
                    leaves["collision"] += 1
                    return None, ["collision", a, b]
                pending.append((len(row), a, b, row))

        def branch(row, target):
            column, normalized = equality(row, target, weights, prime)
            changed = parameters.copy()
            changed[column] = (changed.get(column, 0) - evaluate(normalized, changed, prime)) % prime
            for dependent, old in reversed(path):
                changed[dependent] = (changed.get(dependent, 0) - evaluate(old, changed, prime)) % prime
            return visit((*path, (column, normalized)), changed)

        if pending:
            _, a, b, row = min(pending)
            children = []
            for target in range(1, prime):
                found, proof = branch(row, target)
                if found is not None:
                    return found, None
                children.append(proof)
            return None, ["separate", a, b, children]

        used = {}
        for action in action_order:
            used.setdefault(value(actions[action], parameters, prime), action)
        best = min(best, len(used))
        if len(used) <= cap:
            return parameters, None
        selected = sorted(list(used.values())[:cap + 1])
        children = []
        for a, b in combinations(selected, 2):
            row = reduce_row(difference(actions[a], actions[b], prime), path, prime)
            if not any(i is not None for i in row):
                assert row.get(None, 0)
                leaves["unequal_constant"] += 1
                children.append(None)
                continue
            found, proof = branch(row, 0)
            if found is not None:
                return found, None
            children.append(proof)
        return None, ["merge", selected, children]

    try:
        parameters, proof = visit((), dict(warm))
    except (TimeoutError, RecursionError):
        return {"status": "UNKNOWN", "nodes": nodes, "depth": depth, "leaves": dict(leaves),
                "smallest_legal_repertoire": None if best > prime else best}
    return {"status": "FEASIBLE" if parameters is not None else "EXHAUSTED",
            "nodes": nodes, "depth": depth, "leaves": dict(leaves), "parameters": parameters, "proof": proof,
            "smallest_legal_repertoire": None if best > prime else best}


def verify(proof, glyphs, actions, prime, cap, deadline):
    """Check all branches from independent prefix forms, with different pivots."""
    nodes = 0
    weights = Counter()

    def walk(node, path):
        nonlocal nodes
        nodes += 1
        assert process_time() < deadline
        label = node[0]
        if label in ("collision", "separate"):
            a, b = tuple(node[1]), tuple(node[2])
            assert a != b and a[0] == b[0]
            row = reduce_row(difference(glyphs[a], glyphs[b], prime), path, prime)
            if label == "collision":
                assert not row and len(node) == 3
                return
            assert len(node) == 4 and len(node[3]) == prime - 1
            assert any(i is not None for i in row)
            for target, child in enumerate(node[3], 1):
                walk(child, (*path, equality(row, target, weights, prime)))
            return
        assert label == "merge" and len(node) == 3
        selected, children = node[1:]
        assert len(set(selected)) == len(selected) == cap + 1
        assert len(children) == len(selected) * (len(selected) - 1) // 2
        for (a, b), child in zip(combinations(selected, 2), children):
            row = reduce_row(difference(actions[a], actions[b], prime), path, prime)
            if any(i is not None for i in row):
                assert child is not None
                walk(child, (*path, equality(row, 0, weights, prime)))
            else:
                assert row.get(None, 0) and child is None

    walk(proof, ())
    return nodes


def forced_pairs(glyphs):
    return [(a, b) for a, b in glyph_pairs(glyphs) if glyphs[a] == glyphs[b]]
