"""Necessary catalogue bound when every block may choose its own row order."""

from collections import Counter
from itertools import combinations_with_replacement, permutations, product
import json
import random

import cut_model as model
import independent
import run


ORDERS = tuple(permutations(range(3)))


def orbit_table(radix):
    multisets = tuple(combinations_with_replacement(range(radix), 3))
    return tuple(multisets.index(tuple(sorted(word))) for word in independent.words(radix))


def required_layers(digits, width, phase, orbit_of):
    multiplicities = [0] * (max(orbit_of) + 1)
    for block in range(-phase, len(digits), 3 * width):
        begin = max(0, -block)
        end = min(width, len(digits) - block - 2 * width)
        distinct_by_orbit = {}
        for column in range(begin, end):
            p = block + column
            word_id = 25 * digits[p] + 5 * digits[p + width] + digits[p + 2 * width]
            orbit = orbit_of[word_id]
            distinct_by_orbit[orbit] = distinct_by_orbit.get(orbit, 0) | 1 << word_id
        for orbit, seen in distinct_by_orbit.items():
            multiplicities[orbit] = max(multiplicities[orbit], model.count_bits(seen))
    return tuple(multiplicities)


def explicit_layers(digits, width, phase, radix):
    slots = {}
    for position, digit in enumerate(digits, phase):
        block, residual = divmod(position, 3 * width)
        row, col = divmod(residual, width)
        slots.setdefault((block, col), {})[row] = digit
    triples_by_block = {}
    for (block, _), cells in slots.items():
        if len(cells) == 3:
            word = (cells[0], cells[1], cells[2])
            triples_by_block.setdefault(block, set()).add(word)
    maxima = {}
    for words in triples_by_block.values():
        grouped = Counter(tuple(sorted(word)) for word in words)
        for orbit, count in grouped.items():
            maxima[orbit] = max(maxima.get(orbit, 0), count)
    return tuple(maxima.get(orbit, 0) for orbit in combinations_with_replacement(range(radix), 3))


def mask(layers):
    return sum(((1 << count) - 1) << (6 * index) for index, count in enumerate(layers))


def orbit_width(bodies, width, budget):
    orbit_of = orbit_table(5)
    primary = []
    second = []
    minima = []
    for body in bodies:
        rows = []
        explicit = []
        for phase in range(3 * width):
            budget.check()
            layers = required_layers(body, width, phase, orbit_of)
            checked = explicit_layers(body, width, phase, 5)
            assert layers == checked
            rows.append(model.Offset(phase, 0, mask(layers), ()))
            units = frozenset((orbit, layer) for orbit, count in enumerate(checked) for layer in range(count))
            explicit.append(independent.Projection(frozenset(), units, frozenset()))
        primary.append(rows)
        second.append(explicit)
        minima.append(min(len(row.forced) for row in explicit))
    witness, counts = model.solve(primary, 30, budget)
    assert bool(witness) == independent.feasible(second, 30, budget)
    # These are orbit-multiplicity units, not candidate coordinate words.
    return {
        "width": width,
        "body_minima": minima,
        "valid_local_phases": counts["forced_survivors"],
        "offset_nodes": counts["offset_nodes"],
        "union_prunes": counts["union_prunes"],
        "survives_bound": bool(witness),
        "surviving_phases": witness["phases"] if witness else None,
        "element_count": len(witness["catalogue"]) if witness else None,
    }


def literal_best(digits, width, phase):
    track = [None] * phase + list(digits)
    track.extend([None] * (-len(track) % (3 * width)))
    alternatives = []
    for start in range(0, len(track), 3 * width):
        a = track[start:start + width]
        b = track[start + width:start + 2 * width]
        c = track[start + 2 * width:start + 3 * width]
        known = [row for row in zip(a, b, c) if None not in row]
        alternatives.append([{tuple(word[k] for k in order) for word in known} for order in ORDERS])
    return min(len(set().union(*blocks)) for blocks in product(*alternatives))


def rotate_blocks(source, width, orders):
    explicit = bytearray()
    checked = []
    all_words = independent.words(5)
    for offset, permutation in enumerate(orders):
        start = offset * width
        block = source[start:start + width]
        for axis in permutation:
            explicit.extend(all_words[word_id][axis] for word_id in block)
        for word_id in block:
            a, b, c = (all_words[word_id][axis] for axis in permutation)
            checked.append(25 * a + 5 * b + c)
    assert bytes(explicit) == bytes(run.legacy_encode(checked, width))
    return bytes(explicit)


def controls(budget):
    small = exact = 0
    for width, n in product((2, 3), (3, 6)):
        for digits, phase in product(map(bytes, product(range(2), repeat=n)), range(3 * width)):
            budget.check()
            minimum = literal_best(digits, width, phase)
            bound = sum(explicit_layers(digits, width, phase, 2))
            assert bound <= minimum
            small += 1
            exact += minimum == bound
    orbit_of = orbit_table(5)
    draws = []
    for case, width in enumerate(run.PLANTED):
        rng = random.Random(106000 + case)
        size = 27 + 3 * (case % 2)
        catalogue = rng.sample(range(125), size)
        catalogue_orbits = Counter(orbit_of[word_id] for word_id in catalogue)
        shuffle = random.Random(106100 + case)
        bodies = []
        shuffles = []
        for j, length in enumerate(run.LENGTHS):
            phase = 1 + ((11 * case + 7 * j) % (3 * width - 1))
            blocks = (phase + 3 * length + 3 * width - 1) // (3 * width)
            source = rng.choices(catalogue, k=blocks * width)
            order = rng.choices(ORDERS, k=blocks)
            encoded = rotate_blocks(source, width, order)
            body = encoded[phase:phase + 3 * length]
            observed = required_layers(body, width, phase, orbit_of)
            assert all(count <= catalogue_orbits[orbit] for orbit, count in enumerate(observed))
            mixed = list(body)
            shuffle.shuffle(mixed)
            assert Counter(mixed) == Counter(body)
            bodies.append(body)
            shuffles.append(bytes(mixed))
        planted = orbit_width(bodies, width, budget)
        null = orbit_width(shuffles, width, budget)
        assert planted["survives_bound"]
        draws.append({"case": case, "planted_catalogue_size": size, "plant": planted, "shuffle": null})
    return {"tiny_exhaustive": small, "tiny_bound_equal_to_exact": exact, "draws": draws}


def main():
    previous = json.loads((run.RESULTS / "SUBSTITUTIONS.json").read_text())
    primary = json.loads((run.RESULTS / "EYE.json").read_text())
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    validation = controls(budget)
    bodies, hashes = run.load_eyes()
    assert primary["input_sha256"] == hashes
    rows = []
    for width in run.WIDTHS:
        try:
            row = orbit_width(bodies, width, budget)
        except model.Capped:
            break
        rows.append(row)
        print(width, row["body_minima"], row["survives_bound"], flush=True)
    run.save(run.RESULTS / "BLOCK_ORDERS.json", {
        "controls": validation,
        "rows": rows,
        "unknown_widths": list(run.WIDTHS[len(rows):]),
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    })


if __name__ == "__main__":
    main()
