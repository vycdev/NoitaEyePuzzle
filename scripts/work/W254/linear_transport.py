"""Transport affine-invariant coordinate equations without fitting a naming."""

import itertools
import json
import time
from collections import Counter, defaultdict

from multipliers import PRIMES, RowSpace, confirm_certificate, graph_relations, span_proofs, undo
from orbits import parse_maps
from study import CAP, MENUS, OUTPUT, read_archived, save, signed_maps

FIELD = 83
ONES = (1,) * FIELD


def equation(terms):
    row = [0] * FIELD
    for label, coefficient in terms:
        row[label] = (row[label] + coefficient) % FIELD
    return tuple(row)


def difference_equality(left, right):
    return equation(((left[0], -1), (left[1], 1), (right[0], 1), (right[1], -1)))


def sum_rows(rows, coefficients):
    result = [0] * FIELD
    for index, coefficient in coefficients.items():
        if coefficient:
            row = rows[index]
            result = [(a + coefficient * b) % FIELD for a, b in zip(result, row)]
    return tuple(result)


def insert(space, arena, row, origin):
    previous_rank = len(space.rows)
    assert sum(row) % FIELD == 0
    space.add(row, len(arena))
    if len(space.rows) != previous_rank:
        arena.append({"row": row, **origin})


def seed_equalities(space, arena, maps, deadline, reverse_order):
    ids, components, potentials, paths, relations, _ = graph_relations(
        FIELD, maps, deadline, reverse_order,
    )
    multiplier_spaces = [RowSpace(prime) for prime in PRIMES]
    for i, vector in enumerate(relations):
        for multiplier_space in multiplier_spaces:
            multiplier_space.add(vector, i)

    insert(space, arena, ONES, {"kind": "field_sum"})
    seed_candidates = 0
    for component in components:
        representatives = {}
        for pair in reversed(component) if reverse_order else component:
            residue = tuple(multiplier.reduce(potentials[pair])[0] for multiplier in multiplier_spaces)
            source = representatives.setdefault(residue, pair)
            if source == pair:
                continue
            seed_candidates += 1
            row = difference_equality(source, pair)
            if not any(space.reduce(row)[0]):
                continue
            vector = tuple(a - b for a, b in zip(potentials[pair], potentials[source]))
            proof = {
                "kind": "pair_equality", "source": source, "target": pair, "vector": vector,
                "word": (*undo(paths[source]), *paths[pair]),
                "modular_proofs": span_proofs(multiplier_spaces, relations, vector),
            }
            confirm_certificate(maps, ids, proof)
            insert(space, arena, row, {"kind": "pair", "proof": proof})
        if time.process_time() >= deadline:
            raise TimeoutError
    return seed_candidates


def supported_rows(basis, domain, reverse_order):
    """Find a basis for the kernel of projection onto the domain complement."""
    outside = [i for i in range(FIELD) if i not in domain]
    if reverse_order:
        outside.reverse()
    projections = RowSpace(FIELD)
    rows = [row for row, _ in basis]
    for i, row in enumerate(rows):
        projected = tuple(row[j] for j in outside)
        residual, used = projections.reduce(projected)
        if any(residual):
            projections.add(projected, i)
        else:
            coefficients = {previous: -factor for previous, factor in used.items() if factor}
            coefficients[i] = 1
            reconstructed = sum_rows(rows, coefficients)
            assert not any(reconstructed[j] for j in outside)
            sources = Counter()
            for j, scale in coefficients.items():
                for source, value in basis[j][1].items():
                    sources[source] += scale * value
            yield reconstructed, {j: value % FIELD for j, value in sources.items() if value % FIELD}


def transport(row, arrows):
    out = [0] * FIELD
    for label, value in enumerate(row):
        if value:
            out[arrows[label]] = value
    return tuple(out)


def certified_equalities(space):
    groups = defaultdict(list)
    for label in range(FIELD):
        unit = equation(((label, 1),))
        groups[space.reduce(unit)[0]].append(label)
    return sorted(pair for members in groups.values() for pair in itertools.combinations(members, 2))


def prove_collision(space, arena, collision):
    if collision is None:
        return None
    row = equation(((collision[0], 1), (collision[1], -1)))
    residual, used = space.reduce(row)
    assert not any(residual)
    coefficients = {i: value for i, value in used.items() if value}
    needed = set(coefficients)
    for i in reversed(range(len(arena))):
        if i in needed and arena[i]["kind"] == "transport":
            needed.update(arena[i]["coefficients"])
    return {
        "labels": collision, "terms": coefficients,
        "rows": {i: arena[i] for i in sorted(needed)},
    }


def replay_rows(maps, proof_rows):
    ids = (*sorted(maps), 18)
    signed = signed_maps(maps)
    rows = {}
    for index, node in proof_rows.items():
        if node["kind"] == "field_sum":
            assert sum(range(FIELD)) % FIELD == 0
            result = ONES
        elif node["kind"] == "pair":
            proof = node["proof"]
            confirm_certificate(maps, ids, proof)
            result = difference_equality(proof["source"], proof["target"])
        else:
            assert node["kind"] == "transport"
            source_coefficients = sum_rows(rows, node["coefficients"])
            arrows = signed[node["letter"]]
            assert all(x in arrows for x, value in enumerate(source_coefficients) if value)
            result = equation((arrows[x], value) for x, value in enumerate(source_coefficients) if value)
        assert result == node["row"]
        rows[index] = result
    return rows


def replay_certificate(maps, certificate):
    rows = replay_rows(maps, certificate["rows"])
    left, right = certificate["labels"]
    assert left != right
    assert sum_rows(rows, certificate["terms"]) == equation(((left, 1), (right, -1)))


def run_closure(maps, deadline, reverse_order=False):
    space = RowSpace(FIELD)
    arena = []
    candidates = seed_equalities(space, arena, maps, deadline, reverse_order)
    ranks = [len(space.rows)]
    collisions = certified_equalities(space)
    signed = list(signed_maps(maps).items())
    if reverse_order:
        signed.reverse()
    max_support_dimension = {}
    while not collisions:
        pivot_order = sorted(space.rows, reverse=reverse_order)
        basis = [space.rows[i] for i in pivot_order]
        for letter, arrows in signed:
            count = 0
            for row, coefficients in supported_rows(basis, arrows, reverse_order):
                count += 1
                insert(space, arena, transport(row, arrows),
                       {"kind": "transport", "letter": letter, "coefficients": coefficients})
            max_support_dimension[letter] = max(count, max_support_dimension.get(letter, 0))
            if time.process_time() >= deadline:
                raise TimeoutError
        ranks.append(len(space.rows))
        collisions = certified_equalities(space)
        if ranks[-1] == ranks[-2]:
            break
    certificate = prove_collision(space, arena, collisions[0] if collisions else None)
    if certificate is not None:
        replay_certificate(maps, certificate)
    return {
        "seed_candidates": candidates, "ranks": ranks, "certified_equalities": len(collisions),
        "max_support_dimension": max_support_dimension, "certificate": certificate,
    }, space, collisions, arena


def scan(maps, coordinates=None, replay=False):
    start = time.process_time()
    deadline = start + CAP
    try:
        result, space, collisions, _ = run_closure(maps, deadline)
        if coordinates is not None:
            for row, _ in space.rows.values():
                assert sum(coefficient * coordinates[i] for i, coefficient in enumerate(row)) % FIELD == 0
        if replay:
            other, other_space, other_collisions, _ = run_closure(maps, deadline, reverse_order=True)
            assert result["ranks"] == other["ranks"] and collisions == other_collisions
            assert result["seed_candidates"] == other["seed_candidates"]
            assert result["max_support_dimension"] == other["max_support_dimension"]
            assert all(not any(other_space.reduce(row)[0]) for row, _ in space.rows.values())
        if time.process_time() >= deadline:
            raise TimeoutError
    except TimeoutError:
        return {"complete": False, "cpu_seconds": time.process_time() - start}
    result.update(complete=True, cpu_seconds=time.process_time() - start, independent_order_replay=replay)
    return result


def construction_control():
    first = difference_equality((0, 1), (2, 3))
    second = difference_equality((4, 3), (5, 6))
    arrows = {x: x + 16 for x in (0, 1, 2, 4, 5, 6)}
    assert first[3] == -second[3] % FIELD and first[3] != 0
    space = RowSpace(FIELD)
    space.add(first, 0)
    space.add(second, 1)
    row, coefficients = list(supported_rows(list(space.rows.values()), arrows, False))[0]
    expected = equation(((0, -1), (1, 1), (2, 1), (4, -1), (5, 1), (6, -1)))
    inverse = pow(row[0], -1, FIELD)
    assert tuple(value * -inverse % FIELD for value in row) == expected
    assert row == sum_rows([first, second], coefficients)
    image = transport(row, arrows)
    assert any(space.reduce(image)[0])
    assert image == equation((x + 16, value) for x, value in enumerate(row) if value)
    return {"intersection_dimension": 1, "transport_independent": True}


def main():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    assert qualification["qualified"]
    construction = construction_control()
    plants = []
    for case in qualification["plants"]:
        coordinates = {label: value for value, label in enumerate(case["naming"])}
        clean = scan(parse_maps(case["clean"]), coordinates=coordinates)
        mutant = scan(parse_maps(case["mutant"]))
        assert clean["complete"] and clean["certified_equalities"] == 0
        assert mutant["complete"] and mutant["certified_equalities"] > 0
        plants.append({"menu": case["menu"], "case": case["case"], "clean": clean, "mutant": mutant})

    cycles = []
    for length in (3, 5, 7, 2, 41):
        maps = {0: {0: 0, **{x: x % length + 1 for x in range(1, length + 1)}}}
        result = scan(maps, replay=True)
        assert result["complete"] and bool(result["certified_equalities"]) == (length in (3, 5, 7))
        cycles.append({"cycle_length": length, "result": result})

    maps = read_archived()
    results = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        results[menu] = {"ids": ids, "result": scan({i: maps[i] for i in ids}, replay=True)}
    save("linear_transport.json", {
        "results": results, "plants": plants, "cycle_controls": cycles,
        "constructed_transport": construction, "cpu_cap": CAP,
    })


if __name__ == "__main__":
    main()
