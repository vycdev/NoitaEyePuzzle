"""Certify 66-rank feasibility without constructing a glyph chart."""

import json
import operator
import random
from functools import reduce
from itertools import combinations, cycle, permutations
from time import perf_counter

from alphabet_bound import PALETTES
import replay
import trial


SEED = 20261203286
PRIMES = (1_000_000_007, 1_000_000_009)
PALETTE = PALETTES[-1]
FIELD = trial.MODULUS
FULL = (1 << FIELD) - 1
PLANT_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TRANSLATED = tuple(sum(1 << ((rank + stamp) % FIELD) for rank in PALETTE) for stamp in range(FIELD))


def site_stamps(body, setting):
    order = trial.route_indices(len(body), setting)
    return tuple((setting.sign * trial.KEY_RANKS[cell % 12]) % FIELD for cell in order)


def physical_stamps(body, setting):
    cycle_ranks = cycle(replay.KEY_RANKS)
    emitted_stamps = []
    for start in range(0, len(body), 16):
        length = min(len(body) - start, 16)
        block = [(setting.sign * next(cycle_ranks)) % FIELD for _ in range(length)]
        route = replay.block_visits(length, setting.reflected, setting.reverse_ew)
        emitted_stamps.extend(block[cell] for cell in route)
    return tuple(emitted_stamps)


def occurrences(bodies, setting, stamps):
    each_body = []
    for body in bodies:
        by_glyph = [set() for _ in range(FIELD)]
        for glyph, stamp in zip(body, stamps(body, setting)):
            by_glyph[glyph].add(stamp)
        each_body.append(by_glyph)
    return each_body


def merged_stamps(each_body, bodies):
    return tuple(set.union(*(each_body[index][glyph] for index in bodies)) for glyph in range(FIELD))


def check_allowances(events, independent_events):
    possible = tuple(reduce(operator.and_, (TRANSLATED[stamp] for stamp in stamps), FULL) for stamps in events)
    physically_possible = tuple(
        sum(1 << rank for rank in range(FIELD) if all((rank - stamp) % FIELD in PALETTE for stamp in stamps))
        for stamps in independent_events
    )
    assert possible == physically_possible
    return possible, physically_possible


def transpose(masks):
    return tuple(sum(1 << index for index, row in enumerate(masks) if row & (1 << col))
                 for col in range(len(masks)))


def indices(mask, count):
    return tuple(index for index in range(count) if (1 << index) & mask)


def first_shortage(masks):
    size = len(masks)
    total = reduce(operator.or_, masks, 0)
    if bin(total).count("1") < size:
        return tuple(range(size)), indices(total, size)
    degrees = [bin(mask).count("1") for mask in masks]
    for width in (1, 2, 3):
        # Every member of a deficient set has degree below the set size.
        candidates = [site for site, degree in enumerate(degrees) if degree < width]
        for group in combinations(candidates, width):
            union = reduce(operator.or_, (masks[site] for site in group), 0)
            if bin(union).count("1") < width:
                return group, indices(union, size)
    return None


def hall_checks(graph, independent_graph):
    row_shortage = first_shortage(graph)
    column_shortage = first_shortage(transpose(graph))
    witnesses = {}
    for name, result in (("glyph", row_shortage), ("rank", column_shortage)):
        if result is None:
            continue
        vertices, eligible = result
        if name == "glyph":
            check = tuple(rank for rank in range(len(graph))
                          if any((1 << rank) & independent_graph[glyph] for glyph in vertices))
        else:
            check = tuple(glyph for glyph, rank_domain in enumerate(independent_graph)
                          if any((1 << rank) & rank_domain for rank in vertices))
        assert check == eligible and len(check) < len(vertices)
        witnesses[name] = {"vertices": vertices, "eligible": eligible, "deficit": len(vertices) - len(check)}
    return witnesses


def row_determinant(matrix, field):
    rows = [list(row) for row in matrix]
    result = 1
    count = len(rows)
    for col in range(count):
        pivot = next((row for row in range(col, count) if rows[row][col]), None)
        if pivot is None:
            return 0
        if pivot != col:
            rows[col], rows[pivot] = rows[pivot], rows[col]
            result = -result
        lead = rows[col]
        result = result * lead[col] % field
        inverse = pow(lead[col], -1, field)
        for row in rows[col + 1:]:
            multiplier = row[col] * inverse % field
            if multiplier:
                for j in range(col + 1, count):
                    row[j] = (row[j] - multiplier * lead[j]) % field
                row[col] = 0
    return result


def column_determinant(matrix, field):
    columns = [list(column) for column in zip(*matrix)]
    result = 1
    count = len(columns)
    for row in range(count):
        pivot = next((col for col in range(row, count) if columns[col][row]), None)
        if pivot is None:
            return 0
        if pivot != row:
            columns[row], columns[pivot] = columns[pivot], columns[row]
            result = -result
        source = columns[row]
        value = source[row]
        result = result * value % field
        inverse = pow(value, -1, field)
        normalized = [(entry * inverse) % field for entry in source[row + 1:]]
        for destination in columns[row + 1:]:
            carry = destination[row]
            if carry:
                destination[row + 1:] = [(a - carry * b) % field
                                          for a, b in zip(destination[row + 1:], normalized)]
                destination[row] = 0
    return result


def algebra_check(allowed, seed, dual_check=False):
    rng = random.Random(seed)
    draws = []
    for _ in range(2):
        weights = tuple(tuple(rng.randint(1, 97) if mask & (1 << rank) else 0 for rank in range(len(allowed)))
                        for mask in allowed)
        residues = [row_determinant(weights, PRIMES[0]), column_determinant(weights, PRIMES[1])]
        if dual_check:
            assert residues == [column_determinant(weights, PRIMES[0]), row_determinant(weights, PRIMES[1])]
        draws.append(residues)
        if any(residues):
            return draws, True
    return draws, False


def assay(graph, independent_graph, seed):
    witnesses = hall_checks(graph, independent_graph)
    if witnesses:
        return {"verdict": "impossible", "witnesses": witnesses}
    residues, proved = algebra_check(graph, seed)
    return {"verdict": "compatible" if proved else "unknown", "modular_determinants": residues}


def calibrate():
    rng = random.Random(SEED)
    for i in range(96):
        size = 6
        allowed = [sum((1 << j) for j in range(size) if rng.randrange(3) == 0) for _ in range(size)]
        if i % 2 == 0:
            for glyph, rank in enumerate(rng.sample(range(size), size)):
                allowed[glyph] |= 1 << rank
        else:
            a, b = rng.sample(range(size), 2)
            allowed[a] = allowed[b] = 1 << rng.randrange(size)
        exact = any(all(allowed[glyph] & (1 << rank) for glyph, rank in enumerate(chart))
                    for chart in permutations(range(size)))
        assert exact == (i % 2 == 0)
        _, proved = algebra_check(allowed, rng.getrandbits(64), dual_check=True)
        assert proved == exact
        assert bool(hall_checks(allowed, tuple(allowed))) != exact

    for setting in trial.PRIMARY:
        chart = rng.sample(range(FIELD), FIELD)
        bodies = []
        for length in PLANT_LENGTHS:
            text = "".join(trial.ALPHABET[rank] for rank in rng.choices(sorted(PALETTE), k=length))
            bodies.append(replay.encode(text, setting, trial.ALPHABET, chart, 124)[1:])
        symbols = occurrences(bodies, setting, site_stamps)
        physical = occurrences(bodies, setting, physical_stamps)
        indices = tuple(range(len(bodies)))
        allowed, independent = check_allowances(merged_stamps(symbols, indices), merged_stamps(physical, indices))
        assert all(mask & (1 << chart.index(glyph)) for glyph, mask in enumerate(allowed))
        assert assay(allowed, independent, rng.getrandbits(64))["verdict"] == "compatible"
    return {"tiny_graphs_with_exhaustive_truth": 96, "full_size_legal_chart_plants": len(trial.PRIMARY)}


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    physical_glyphs = tuple(
        tuple(int(digits, 5) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    chart = {glyph: index for index, glyph in enumerate(sorted({glyph for body in glyphs for glyph in body}))}
    bodies = tuple(tuple(chart[glyph] for glyph in body) for body in glyphs)
    physical_bodies = tuple(tuple(chart[glyph] for glyph in body) for body in physical_glyphs)
    all_bodies = tuple(range(len(bodies)))
    scopes = (all_bodies,) + tuple(combinations(all_bodies, 2))
    rng = random.Random(SEED)
    rows = []
    for setting in trial.PRIMARY:
        first = occurrences(bodies, setting, site_stamps)
        second = occurrences(physical_bodies, setting, physical_stamps)
        for scope in scopes:
            seed = rng.getrandbits(64)
            allowed, independent = check_allowances(merged_stamps(first, scope), merged_stamps(second, scope))
            rows.append({"setting": setting.label, "bodies": [trial.NAMES[index] for index in scope],
                         "weight_seed": seed, "allowed_edges": sum(bin(row).count("1") for row in allowed),
                         "allowance_sha256": trial.digest(b"".join(mask.to_bytes(11, "little") for mask in allowed)),
                         **assay(allowed, independent, seed)})
    fields = ("compatible", "impossible", "unknown")
    summary = {
        name: {field: sum(row["verdict"] == field and len(row["bodies"]) == size for row in rows)
               for field in fields}
        for name, size in (("full_packets", 9), ("body_pairs", 2))
    }
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 5 — Ask whether an unspecified bijective rank chart alone could remove the alphabet obstruction\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("chart_capacity.py", "alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV)],
               "seed": SEED, "primes": PRIMES, "controls": controls, "profile_size": len(PALETTE),
               "summary": summary, "cases": rows}
    trial.dump(trial.RESULT / "chart_capacity.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "controls", "summary")}))


if __name__ == "__main__":
    main()
