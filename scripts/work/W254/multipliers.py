"""Exact affine slope relations from registered action on ordered pairs."""

import itertools
import json
import time
from collections import Counter, defaultdict, deque

from orbits import parse_maps, scan as triple_scan
from study import CAP, MENUS, OUTPUT, read_archived, save, signed_maps

REVERSE = 36
PRIMES = (2, 41)


def undo(word):
    return tuple(letter ^ 1 for letter in reversed(word))


class RowSpace:
    """Keep row provenance so a span claim can be checked without elimination."""

    def __init__(self, prime):
        self.prime = prime
        self.rows = {}

    def reduce(self, vector):
        p = self.prime
        residual = [value % p for value in vector]
        used = {}
        for pivot, (row, provenance) in sorted(self.rows.items()):
            scale = residual[pivot]
            if scale:
                residual = [(a - scale * b) % p for a, b in zip(residual, row)]
                for source, value in provenance.items():
                    used[source] = (used.get(source, 0) + scale * value) % p
        return tuple(residual), used

    def add(self, vector, source):
        residual, used = self.reduce(vector)
        pivot = next((i for i, value in enumerate(residual) if value), None)
        if pivot is None:
            return
        p = self.prime
        scale = pow(residual[pivot], -1, p)
        provenance = {index: -scale * value % p for index, value in used.items() if value}
        provenance[source] = scale
        self.rows[pivot] = (tuple(scale * value % p for value in residual), provenance)


def graph_relations(alphabet, maps, deadline, reverse_order=False):
    signed = signed_maps(maps)
    ids = (*sorted(maps), REVERSE // 2)
    slots = {i: offset for offset, i in enumerate(ids)}
    positive = tuple(signed)
    letters = (*positive, REVERSE, REVERSE ^ 1)
    if reverse_order:
        letters = letters[::-1]

    def outgoing(pair):
        x, y = pair
        for letter in letters:
            if letter >= REVERSE:
                yield letter, (y, x)
            else:
                arrows = signed[letter]
                if x in arrows and y in arrows:
                    yield letter, (arrows[x], arrows[y])

    potentials = {}
    paths = {}
    components = []
    zero = (0,) * len(ids)
    reversal_relation = (*zero[:-1], 2)
    relations = {reversal_relation: ((0, 1), (REVERSE, REVERSE))}
    arcs = 0
    order = range(alphabet - 1, -1, -1) if reverse_order else range(alphabet)
    for root in itertools.permutations(order, 2):
        if root in paths:
            continue
        paths[root] = ()
        potentials[root] = zero
        pending = deque([root])
        members = []
        while pending:
            pair = pending.pop() if reverse_order else pending.popleft()
            members.append(pair)
            for letter, target in outgoing(pair):
                arcs += 1
                if arcs % 2048 == 0 and time.process_time() >= deadline:
                    raise TimeoutError
                next_vector = list(potentials[pair])
                next_vector[slots[letter // 2]] += 1 if letter % 2 == 0 else -1
                next_vector = tuple(next_vector)
                if target not in paths:
                    potentials[target] = next_vector
                    paths[target] = (*paths[pair], letter)
                    pending.append(target)
                else:
                    loop = tuple(a - b for a, b in zip(next_vector, potentials[target]))
                    if any(loop) and loop not in relations:
                        relations[loop] = (root, (*paths[pair], letter, *undo(paths[target])))
        components.append(tuple(sorted(members)))
    assert arcs == (
        2 * sum(len(edges) * (len(edges) - 1) for edges in maps.values())
        + 2 * alphabet * (alphabet - 1)
    )
    return ids, sorted(components), potentials, paths, relations, arcs


def analyze(data, deadline):
    ids, components, potentials, paths, relations, _ = data
    spaces = [RowSpace(prime) for prime in PRIMES]
    vectors = list(relations)
    for i, vector in enumerate(vectors):
        for space in spaces:
            space.add(vector, i)

    def residue(vector):
        return tuple(space.reduce(vector)[0] for space in spaces)

    collisions = set()
    for component in components:
        groups = defaultdict(list)
        for pair in component:
            remainder = residue(potentials[pair])
            groups[(0, pair[0], remainder)].append(pair)
            groups[(1, pair[1], remainder)].append(pair)
        for members in groups.values():
            collisions.update(itertools.combinations(members, 2))
        if time.process_time() >= deadline:
            raise TimeoutError

    reversal = (0,) * (len(ids) - 1) + (1,)
    unexpected_sign = not any(itertools.chain.from_iterable(residue(reversal)))
    proof = None
    if unexpected_sign:
        proof = {"kind": "reversal", "vector": reversal}
    elif collisions:
        source, target = min(collisions)
        path = (*undo(paths[source]), *paths[target])
        exponent = tuple(a - b for a, b in zip(potentials[target], potentials[source]))
        proof = {"kind": "equal_differences", "source": source, "target": target,
                 "word": path, "vector": exponent}

    if proof is not None:
        proof["modular_proofs"] = span_proofs(spaces, relations, proof["vector"])
    return spaces, collisions, unexpected_sign, proof


def span_proofs(spaces, relations, target):
    vectors = list(relations)
    out = []
    for space in spaces:
        residual, used = space.reduce(target)
        assert not any(residual)
        terms = []
        for i, coefficient in sorted(used.items()):
            if coefficient:
                vector = vectors[i]
                root, word = relations[vector]
                terms.append({"coefficient": coefficient, "root": root, "word": word, "vector": vector})
        out.append({"modulus": space.prime, "terms": terms})
    return out


def confirm_certificate(maps, ids, proof):
    """Replay physical pair paths and modular identities without graph state."""
    forward = {2 * i: arrows for i, arrows in maps.items()}

    def route(pair, word):
        count = Counter()
        x, y = pair
        for letter in word:
            sign = 1 if letter % 2 == 0 else -1
            count[letter // 2] += sign
            if letter in (REVERSE, REVERSE ^ 1):
                x, y = y, x
            elif sign == 1:
                arrows = forward[letter]
                x, y = arrows[x], arrows[y]
            else:
                arrows = forward[letter ^ 1]
                x = next(source for source, target in arrows.items() if target == x)
                y = next(source for source, target in arrows.items() if target == y)
        return (x, y), tuple(count[i] for i in ids)

    if proof["kind"] == "reversal":
        assert proof["vector"] == (0,) * (len(ids) - 1) + (1,)
    else:
        source, target = proof["source"], proof["target"]
        end, vector = route(source, proof["word"])
        assert end == target and vector == proof["vector"] and source != target
        if proof["kind"] == "equal_differences":
            assert source[0] == target[0] or source[1] == target[1]
        else:
            assert proof["kind"] == "pair_equality"
    assert tuple(record["modulus"] for record in proof["modular_proofs"]) == PRIMES
    for record in proof["modular_proofs"]:
        sum_vector = [0] * len(ids)
        for term in record["terms"]:
            end, vector = route(term["root"], term["word"])
            assert end == term["root"] and vector == term["vector"]
            for i, value in enumerate(vector):
                sum_vector[i] += term["coefficient"] * value
        p = record["modulus"]
        assert all((a - b) % p == 0 for a, b in zip(sum_vector, proof["vector"]))


def scan(alphabet, maps, replay=True):
    start = time.process_time()
    deadline = start + CAP
    try:
        data = graph_relations(alphabet, maps, deadline)
        spaces, collisions, sign, proof = analyze(data, deadline)
        ids, components, _, _, relations, arcs = data
        if proof is not None:
            confirm_certificate(maps, ids, proof)
        if replay:
            other = graph_relations(alphabet, maps, deadline, reverse_order=True)
            other_spaces, other_collisions, other_sign, other_proof = analyze(other, deadline)
            assert components == other[1] and arcs == other[-1]
            assert collisions == other_collisions and sign == other_sign
            for left, right in zip(spaces, other_spaces):
                assert len(left.rows) == len(right.rows)
                assert all(not any(right.reduce(row)[0]) for row, _ in left.rows.values())
            if other_proof is not None:
                confirm_certificate(maps, ids, other_proof)
        if time.process_time() >= deadline:
            raise TimeoutError
    except TimeoutError:
        return {"complete": False, "cpu_seconds": time.process_time() - start}
    return {
        "complete": True,
        "pair_vertices": alphabet * (alphabet - 1),
        "directed_arcs": arcs,
        "components": len(components),
        "largest_component": max(map(len, components)),
        "nonzero_tree_relation_vectors": len(relations),
        "modular_ranks": {space.prime: len(space.rows) for space in spaces},
        "reversal_forced_to_one": sign,
        "equal_difference_collisions": len(collisions),
        "certificate": proof,
        "independent_tree_equality": replay,
        "cpu_seconds": time.process_time() - start,
    }


def main():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    assert qualification["qualified"]
    plants = []
    for case in qualification["plants"]:
        output = {"menu": case["menu"], "case": case["case"]}
        for kind in ("clean", "mutant"):
            result = scan(83, parse_maps(case[kind]), replay=False)
            assert result["complete"] and (result["certificate"] is not None) == (kind == "mutant")
            output[kind] = result
        plants.append(output)

    cycle_controls = []
    for length in (3, 5, 7, 2, 41):
        maps = {0: {0: 0, **{x: x % length + 1 for x in range(1, length + 1)}}}
        triple, _ = triple_scan(83, maps)
        assert triple["complete"] and triple["witness"] is None
        slope = scan(83, maps)
        assert slope["complete"] and (slope["certificate"] is not None) == (length in (3, 5, 7))
        cycle_controls.append({"cycle_length": length, "triple": triple, "multiplier": slope})

    maps = read_archived()
    results = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        results[menu] = {"ids": ids, "result": scan(83, {i: maps[i] for i in ids})}
    save("multipliers.json", {
        "results": results, "plants": plants, "cycle_controls": cycle_controls,
        "reversal_signed_indices": [REVERSE, REVERSE ^ 1], "cpu_cap": CAP,
    })


if __name__ == "__main__":
    main()
