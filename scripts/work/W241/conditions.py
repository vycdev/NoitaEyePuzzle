"""Replayable copy and alphabet constraints, without selecting Eye shifts."""

import random
from collections import Counter, defaultdict, deque
from itertools import combinations, product
from time import perf_counter

from followup import transpose
from screen import (
    BASE, LETTERS, OUTPUT, SEED, aligned_atlas, as_json, compile_setting,
    no_double, read_atlas, read_eyes, setting_menu,
)

DESTINATION = OUTPUT.with_name("phase_conditions.json")
INVENTORIES = {
    "uppercase_space": LETTERS | {" "},
    "scorer_supported": frozenset(ch for ch in BASE if ch.casefold() in " abcdefghijklmnopqrstuvwxyzåäö"),
}
MOD = 83
CONDITION_SEED = f"{SEED}:phase-conditions"


def forest_path(forest, left, right):
    queue = deque([(left, [])])
    visited = {left}
    while queue:
        node, path = queue.popleft()
        if node == right:
            return path
        for neighbor, index, sign in forest[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, [*path, (index, sign)]))
    return None


def first_bad_cycle(equations, modulus):
    forest = defaultdict(list)
    for i, (left, right, delta) in enumerate(equations):
        path = forest_path(forest, left, right)
        if path is None:
            forest[left].append((right, i, 1))
            forest[right].append((left, i, -1))
        elif sum(sign * equations[index][2] for index, sign in path) % modulus != delta:
            return [*path, (i, -1)]
    return []


def replay_cycle(equations, cycle, modulus):
    coefficients = Counter()
    residue = 0
    for index, sign in cycle:
        left, right, delta = equations[index]
        coefficients[left] += sign
        coefficients[right] -= sign
        residue += sign * delta
    assert coefficients and not any(coefficients.values()) and residue % modulus != 0
    return residue % modulus


def consistent_by_elimination(equations, period, modulus):
    rows = []
    for left, right, delta in equations:
        row = [0] * period + [delta]
        row[left] = (row[left] + 1) % modulus
        row[right] = (row[right] - 1) % modulus
        rows.append(row)
    pivot = 0
    for col in range(period):
        chosen = next((i for i in range(pivot, len(rows)) if rows[i][col]), None)
        if chosen is None:
            continue
        rows[pivot], rows[chosen] = rows[chosen], rows[pivot]
        inverse = pow(rows[pivot][col], -1, modulus)
        normalized = [value * inverse % modulus for value in rows[pivot]]
        for i in range(pivot + 1, len(rows)):
            multiplier = rows[i][col]
            if multiplier:
                rows[i] = [(x - multiplier * y) % modulus for x, y in zip(rows[i], normalized)]
        pivot += 1
    return not any(row[-1] for row in rows[pivot:])


def grouped_conflicts(equations, modulus):
    groups = defaultdict(Counter)
    forced_loop_conflicts = 0
    for left, right, delta in equations:
        if left == right:
            forced_loop_conflicts += delta != 0
        elif left < right:
            groups[left, right][delta] += 1
        else:
            groups[right, left][-delta % modulus] += 1
    return forced_loop_conflicts + sum(sum(counts.values()) - max(counts.values()) for counts in groups.values())


def copy_measures(equations, period, modulus=MOD):
    cycle = first_bad_cycle(equations, modulus)
    assert bool(cycle) != consistent_by_elimination(equations, period, modulus)
    return {"minimum_discarded_by_pair_counts": grouped_conflicts(equations, modulus),
            "first_bad_cycle": cycle,
            "bad_cycle_residue": replay_cycle(equations, cycle, modulus) if cycle else 0}


def position_rows(bodies, coords, period):
    return [(x % period, y % period, bodies[a][x], bodies[b][y]) for a, x, b, y in coords]


def difference_rows(rows, wire_rank):
    return [(u, v, (wire_rank[g] - wire_rank[h]) % MOD) for u, v, g, h in rows]


def any_chart_witness(rows):
    pairs = defaultdict(list)
    for i, (u, v, g, h) in enumerate(rows):
        if u == v:
            if g != h:
                return {"indices": [i], "reason": "same phase requires equal glyphs"}
        else:
            if u > v:
                u, v, g, h = v, u, h, g
            for j, a, b in pairs[u, v]:
                if (g == h) != (a == b):
                    return {"indices": [j, i], "reason": "equal and unequal glyphs demand the same rank difference"}
                if (g == a) != (h == b):
                    return {"indices": [j, i], "reason": "one common glyph forces the other two glyphs to collide"}
                if (g, h) == (b, a) and g != h:
                    return {"indices": [j, i], "reason": "the same nonzero rank difference cannot equal its negative"}
            pairs[u, v].append((i, g, h))
    return None


def histogram_bound(histograms, permitted, modulus):
    """Return only the unavoidable counts. No shifts are selected or saved."""
    out = []
    for counts in histograms:
        weights = [0] * modulus
        for glyph, count in counts.items():
            for rank in permitted:
                weights[(glyph - rank) % modulus] += count
        maximum = max(weights)
        independent = max(sum(counts.get((rank + shift) % modulus, 0) for rank in permitted)
                          for shift in range(modulus))
        assert maximum == independent
        out.append(sum(counts.values()) - maximum)
    return out


def phase_histograms(bodies, wire, period):
    histograms = [Counter() for _ in range(period)]
    for body in bodies:
        for t, glyph in enumerate(body):
            histograms[t % period][wire[glyph]] += 1
    return histograms


def validate_tiny(rng):
    copy_count = support_count = 0
    for modulus in (3, 5, 7):
        for _ in range(80):
            period = rng.randrange(1, 5)
            equations = [(rng.randrange(period), rng.randrange(period), rng.randrange(modulus))
                         for _ in range(rng.randrange(9))]
            info = copy_measures(equations, period, modulus)
            minimum = min(sum((key[u] - key[v]) % modulus != d for u, v, d in equations)
                          for key in product(range(modulus), repeat=period))
            assert bool(info["first_bad_cycle"]) == bool(minimum)
            assert info["minimum_discarded_by_pair_counts"] <= minimum
            copy_count += 1
        for _ in range(32):
            period = rng.randrange(1, 5)
            permitted = set(rng.sample(range(modulus), rng.randrange(1, modulus + 1)))
            words = [[rng.randrange(modulus) for _ in range(rng.randrange(1, 7))]
                     for _ in range(period)]
            bound = histogram_bound([Counter(word) for word in words], permitted, modulus)
            minimum = min(sum((g - shift) % modulus not in permitted
                              for word, shift in zip(words, key) for g in word)
                          for key in product(range(modulus), repeat=period))
            assert sum(bound) == minimum
            support_count += 1
    return {"phase_graphs": copy_count, "weighted_supports": support_count}


def fresh_plant(setting, rng, glyphs):
    primary, inverse, key_ranks = compile_setting(setting, glyphs)
    period = len(key_ranks)
    wire = {v: k for k, v in inverse.items()}
    key = [rng.randrange(MOD) for _ in range(period)]
    permitted = {primary.index(ch) for ch in INVENTORIES["uppercase_space"]}
    starts = [rng.randrange(period) for _ in range(2)]
    bodies = []
    for start in starts:
        body = []
        for t in range(start):
            emissions = [wire[(rank + key[t % period]) % MOD] for rank in sorted(permitted)]
            body.append(rng.choice([glyph for glyph in emissions if not body or glyph != body[-1]]))
        bodies.append(body)
    copy_plain = []
    for i in range(72):
        candidates = []
        for rank in sorted(permitted):
            glyph_pair = tuple(wire[(rank + key[(i + start) % period]) % MOD] for start in starts)
            if all(not body or body[-1] != glyph for body, glyph in zip(bodies, glyph_pair)):
                candidates.append((rank, glyph_pair))
        rank, glyph_pair = rng.choice(candidates)
        copy_plain.append(rank)
        for body, glyph in zip(bodies, glyph_pair):
            body.append(glyph)
    for body, start in zip(bodies, starts):
        assert [(inverse[g] - key[t % period]) % MOD for t, g in enumerate(body)][start:] == copy_plain
    coords = [(0, starts[0] + j, 1, starts[1] + j) for j in range(len(copy_plain))]
    clean = position_rows(bodies, coords, period)
    info = copy_measures(difference_rows(clean, inverse), period)
    assert not info["first_bad_cycle"] and not any_chart_witness(clean)
    histograms = phase_histograms(bodies, inverse, period)
    for allowed in INVENTORIES.values():
        assert sum(histogram_bound(histograms, {primary.index(ch) for ch in allowed}, MOD)) == 0

    right = bodies[1]
    indices = list(combinations(range(starts[1], len(right)), 2))
    rng.shuffle(indices)
    for i, j in indices:
        if right[i] != right[j]:
            edited = right.copy()
            edited[i], edited[j] = edited[j], edited[i]
            if no_double(edited):
                break
    else:
        raise RuntimeError("No histogram-preserving, no-double copy edit")
    assert no_double(right) and Counter(right) == Counter(edited)
    assert sum(a != b for a, b in zip(right, edited)) == 2
    edited_plain = [(inverse[g] - key[t % period]) % MOD for t, g in enumerate(edited)]
    assert sum(a != b for a, b in zip(edited_plain[starts[1]:], copy_plain)) == 2
    changed = position_rows([bodies[0], edited], coords, period)
    changed_info = copy_measures(difference_rows(changed, inverse), period)
    # Separate inventory plant with newly drawn shifts and unpaired panels.
    inventory_key = [rng.randrange(MOD) for _ in range(period)]
    inventory_bodies = [[wire[(rng.choice(sorted(permitted)) + inventory_key[t % period]) % MOD]
                         for t in range(length)] for length in (98, 102)]
    inventory_histograms = phase_histograms(inventory_bodies, inverse, period)
    for allowed in INVENTORIES.values():
        assert sum(histogram_bound(inventory_histograms, {primary.index(ch) for ch in allowed}, MOD)) == 0
    return {"id": setting["id"], "starts": starts, "copy_cells": len(coords), "swap": [i, j],
            "original": info, "edited": changed_info, "any_chart_edited": any_chart_witness(changed),
            "inventory_cells": sum(map(len, inventory_bodies))}


def measured_eye(setting, bodies, glyphs, coordinates):
    primary, wire_rank, phases = compile_setting(setting, glyphs)
    period = len(phases)
    histograms = phase_histograms(bodies, wire_rank, period)
    bounds = {name: histogram_bound(histograms, {primary.index(ch) for ch in characters}, MOD)
              for name, characters in INVENTORIES.items()}
    windows = {}
    for name, coords in coordinates.items():
        rows = position_rows(bodies, coords, period)
        equations = difference_rows(rows, wire_rank)
        result = copy_measures(equations, period)
        witness = any_chart_witness(rows)
        if witness:
            assert result["first_bad_cycle"]
            witness["coordinates"] = [coords[i] for i in witness["indices"]]
            witness["observations"] = [rows[i] for i in witness["indices"]]
        result.update(
            chart_independent_witness=witness,
            first_bad_cycle_edges=[{"coordinates": coords[i], "observation": rows[i], "delta": equations[i][2],
                                    "sign": sign} for i, sign in result["first_bad_cycle"]],
            cells=len(coords),
        )
        windows[name] = result
    return {"id": setting["id"], "period": period, "inventory_phase_lower_bounds": bounds,
            "inventory_total_lower_bounds": {n: sum(v) for n, v in bounds.items()}, "copy_scopes": windows}


def main():
    started = perf_counter()
    originals = [setting for setting in setting_menu() if setting["id"].endswith("-forward")]
    settings = originals + [transpose(setting) for setting in originals]
    rng = random.Random(CONDITION_SEED)
    tiny = validate_tiny(rng)
    plant_glyphs = [x for x in range(125) if x % 3 != 1]
    plants = [fresh_plant(setting, rng, plant_glyphs) for setting in settings]
    bodies, glyphs, _, _ = read_eyes()
    coords = aligned_atlas(read_atlas())
    coords["union"] = sorted(set().union(*coords.values()))
    eye = [measured_eye(setting, bodies, glyphs, coords) for setting in settings]
    as_json(DESTINATION, {"seed": CONDITION_SEED, "tiny_controls": tiny, "plants": plants,
                          "inventory_sizes": {n: len(v) for n, v in INVENTORIES.items()},
                          "eye": eye, "wall_seconds": perf_counter() - started})
    print(DESTINATION)


if __name__ == "__main__":
    main()
