"""Exhaust exact copy-premise subsets, without constructing phase values."""

import random
from collections import defaultdict
from itertools import combinations, product
from time import perf_counter

from conditions import (
    MOD, any_chart_witness, consistent_by_elimination, difference_rows, first_bad_cycle, position_rows,
)
from followup import transpose
from screen import (
    OUTPUT, SEED, aligned_atlas, as_json, compile_setting, no_double, read_atlas, read_eyes, setting_menu,
)
from work.W060.solver import LENGTHS

DESTINATION = OUTPUT.with_name("atlas_subsets.json")
SUBSET_SEED = f"{SEED}:atlas-subsets"
PERIOD = 59


def coverage_masks(windows):
    indices = {cell: i for i, cell in enumerate(sorted(set().union(*map(set, windows))))}
    return [sum(1 << indices[cell] for cell in set(window)) for window in windows]


def pair_catalogue(windows, compatible):
    return [(i, j) for i, j in combinations(range(len(windows)), 2)
            if not compatible(windows[i] + windows[j])]


def pair_allowed_masks(n, bad_pairs):
    blocked = [0] * n
    for i, j in bad_pairs:
        blocked[j] |= 1 << i
        blocked[i] |= 1 << j
    return blocked


def monotone_search(windows, bad_pairs, compatible):
    n = len(windows)
    if compatible([edge for window in windows for edge in window]):
        return list(range(1 << n)), 1
    blocked = pair_allowed_masks(n, bad_pairs)
    feasible = [0]
    queries = 1

    def extend(mask, start, equations):
        nonlocal queries
        for i in range(start, n):
            if mask & blocked[i]:
                continue
            larger = equations + windows[i]
            queries += 1
            if compatible(larger):
                new_mask = mask | 1 << i
                feasible.append(new_mask)
                extend(new_mask, i + 1, larger)

    extend(0, 0, [])
    return feasible, queries


def clique_masks(n, conflicts):
    complete = (1 << n) - 1
    if not conflicts:
        return range(complete + 1)
    blocked = pair_allowed_masks(n, conflicts)
    valid = [True] * (complete + 1)
    for mask in range(1, complete + 1):
        lowest = mask & -mask
        other = mask ^ lowest
        valid[mask] = valid[other] and not (other & blocked[lowest.bit_length() - 1])
    return [mask for mask, is_valid in enumerate(valid) if is_valid]


def independent_mask_audit(windows, known, period, modulus):
    def compatible(rows):
        return consistent_by_elimination(rows, period, modulus)

    conflicts = pair_catalogue(windows, compatible)
    feasible = set()
    queries = 1
    full = [row for window in windows for row in window]
    if compatible(full):
        assert len(known) == 1 << len(windows)
        return conflicts, queries
    candidates = clique_masks(len(windows), conflicts)
    bad = set()
    for mask in candidates:
        live = [i for i in range(len(windows)) if mask & (1 << i)]
        if any((mask ^ (1 << i)) in bad for i in live):
            bad.add(mask)
            continue
        combined = list(dict.fromkeys(edge for i in live for edge in windows[i]))
        queries += 1
        if compatible(combined):
            feasible.add(mask)
        else:
            bad.add(mask)
    assert feasible == set(known)
    return conflicts, queries


def summarize(masks, coverage, names):
    optimum_windows = -1
    optimum_cells = -1
    window_masks, cell_masks = [], []
    for mask in masks:
        bits, union = mask, 0
        while bits:
            bit = bits & -bits
            union |= coverage[bit.bit_length() - 1]
            bits ^= bit
        n = bin(mask).count("1")
        n_cells = bin(union).count("1")
        if n > optimum_windows:
            optimum_windows = n
            window_masks = []
        if n == optimum_windows:
            window_masks.append(mask)
        if n_cells > optimum_cells:
            optimum_cells = n_cells
            cell_masks = []
        if n_cells == optimum_cells:
            cell_masks.append(mask)

    def render(group):
        return [[name for i, name in enumerate(names) if mask & (1 << i)] for mask in sorted(group)]

    return {"compatible_subsets": len(masks), "max_windows": optimum_windows, "window_maximizers": render(window_masks),
            "max_unique_aligned_cells": optimum_cells, "coverage_maximizers": render(cell_masks)}


def evaluate(equations, coverage, names, period, modulus=MOD):
    def compatible(rows):
        return not first_bad_cycle(rows, modulus)

    conflicts = pair_catalogue(equations, compatible)
    masks, forest_queries = monotone_search(equations, conflicts, compatible)
    independently_bad, elimination_queries = independent_mask_audit(equations, masks, period, modulus)
    assert conflicts == independently_bad
    return masks, {
        **summarize(masks, coverage, names),
        "pairwise_conflicts": [[names[i], names[j]] for i, j in conflicts],
        "forest_subset_queries": forest_queries, "independent_subset_queries": elimination_queries,
    }


def validate_tiny(rng):
    for trial in range(48):
        modulus = (3, 5)[trial % 2]
        period = rng.randrange(1, 4)
        n = rng.randrange(1, 8)
        equations = [[(rng.randrange(period), rng.randrange(period), rng.randrange(modulus))
                      for _ in range(rng.randrange(1, 6))] for _ in range(n)]
        coverage = [rng.randrange(1, 1 << 10) for _ in range(n)]
        names = list(range(n))
        observed, summary = evaluate(equations, coverage, names, period, modulus)
        exact = set()
        for shifts in product(range(modulus), repeat=period):
            admits = [i for i, window in enumerate(equations)
                      if all((shifts[u] - shifts[v]) % modulus == delta for u, v, delta in window)]
            exact.update(sum(1 << i for i in part)
                         for size in range(len(admits) + 1) for part in combinations(admits, size))
        assert set(observed) == exact
        assert summary["max_windows"] == max(bin(mask).count("1") for mask in exact)
        literal_cells = [set(i for i in range(10) if v & (1 << i)) for v in coverage]
        assert summary["max_unique_aligned_cells"] == max(
            len(set().union(*(s for i, s in enumerate(literal_cells) if mask & (1 << i)))) for mask in exact
        )


def exact_copy_source(rng, windows, shifts):
    parents = {(panel, t): (panel, t) for panel, length in enumerate(LENGTHS) for t in range(length)}

    def root(cell):
        while parents[cell] != cell:
            cell = parents[cell]
        return cell

    for window in windows:
        for a, x, b, y in window:
            parents[root((a, x))] = root((b, y))
    graph = defaultdict(set)
    for panel, length in enumerate(LENGTHS):
        for t in range(length - 1):
            u, v = root((panel, t)), root((panel, t + 1))
            delta = (shifts[(t + 1) % PERIOD] - shifts[t % PERIOD]) % MOD
            if u == v:
                assert delta
            else:
                graph[u].add((v, delta))
                graph[v].add((u, -delta % MOD))
    labels = {}
    for cell in sorted({root(cell) for cell in parents}, key=lambda v: (-len(graph[v]), v)):
        forbidden = {(labels[v] + delta) % MOD for v, delta in graph[cell] if v in labels}
        labels[cell] = rng.choice([rank for rank in range(MOD) if rank not in forbidden])
    return [[labels[root((panel, t))] for t in range(length)] for panel, length in enumerate(LENGTHS)]


def controlled_swaps(rng, bodies, windows):
    touched = set()
    editable = sorted({(panel, t) for window in windows for a, x, b, y in window for panel, t in ((a, x), (b, y))})
    pool = [(panel, x, y) for (panel, x), (other, y) in combinations(editable, 2) if panel == other]
    rng.shuffle(pool)
    corrupted = [body.copy() for body in bodies]
    swaps = []
    for panel, x, y in pool:
        row = corrupted[panel]
        if row[x] == row[y] or (panel, x) in touched or (panel, y) in touched:
            continue
        row[x], row[y] = row[y], row[x]
        if no_double(row):
            swaps.append((panel, x, y))
            touched.update(((panel, x), (panel, y)))
            if len(swaps) == 4:
                break
        else:
            row[x], row[y] = row[y], row[x]
    assert len(swaps) == 4 and len(touched) == 8
    assert all(sorted(a) == sorted(b) and no_double(b) for a, b in zip(bodies, corrupted))
    return corrupted, swaps


def full_control(rng, inverse, windows, coverage, names):
    slope, offset = rng.randrange(1, MOD), rng.randrange(MOD)
    shifts = [(slope * t + offset) % MOD for t in range(PERIOD)]
    source = exact_copy_source(rng, windows, shifts)
    wire = {v: k for k, v in inverse.items()}
    bodies = [[wire[(value + shifts[t % PERIOD]) % MOD] for t, value in enumerate(body)] for body in source]
    assert all(no_double(body) for body in bodies)
    assert all(source[a][x] == source[b][y] for window in windows for a, x, b, y in window)
    corrupted, swaps = controlled_swaps(rng, bodies, windows)
    changed_source = [[(inverse[g] - shifts[t % PERIOD]) % MOD for t, g in enumerate(body)] for body in corrupted]
    actual_bad = [name for name, window in zip(names, windows)
                  if any(changed_source[a][x] != changed_source[b][y] for a, x, b, y in window)]
    checks = [
        evaluate([difference_rows(position_rows(variant, window, PERIOD), inverse) for window in windows],
                 coverage, names, PERIOD)[1]
        for variant in (bodies, corrupted)
    ]
    assert checks[0]["max_windows"] == 18 and checks[0]["max_unique_aligned_cells"] == 365
    assert actual_bad
    return {"known_global_clock": [slope, offset], "swaps": swaps, "actually_edited_windows": actual_bad,
            "clean": checks[0], "corrupted": checks[1]}


def clock_independent_pair_bound(bodies, windows, coverage, names):
    clock_span = max(map(len, bodies))
    observed = [position_rows(bodies, window, clock_span) for window in windows]
    conflicts = []
    witnesses = []
    for i, j in combinations(range(len(windows)), 2):
        witness = any_chart_witness(observed[i] + observed[j])
        if witness:
            conflicts.append((i, j))
            coords = windows[i] + windows[j]
            witness["coordinates"] = [coords[k] for k in witness["indices"]]
            witness["windows"] = [names[i], names[j]]
            witnesses.append(witness)
    score = summarize(clique_masks(len(windows), conflicts), coverage, names)
    return {**score, "pairwise_conflict_witnesses": witnesses}


def main():
    started = perf_counter()
    forward = [setting for setting in setting_menu() if setting["id"].startswith("59-")
               and setting["id"].endswith("-forward")]
    settings = forward + [transpose(setting) for setting in forward]
    rng = random.Random(SUBSET_SEED)
    validate_tiny(rng)
    atlas = aligned_atlas(read_atlas())
    names = list(atlas)
    windows = list(atlas.values())
    coverage = coverage_masks(windows)
    plant_glyphs = [x for x in range(125) if x % 3 != 1]
    controls = []
    for setting in settings:
        _, inverse, _ = compile_setting(setting, plant_glyphs)
        controls.append({"id": setting["id"], **full_control(rng, inverse, windows, coverage, names)})

    bodies, glyphs, _, _ = read_eyes()
    eye = []
    for setting in settings:
        _, inverse, _ = compile_setting(setting, glyphs)
        equations = [difference_rows(position_rows(bodies, window, PERIOD), inverse) for window in windows]
        _, result = evaluate(equations, coverage, names, PERIOD)
        eye.append({"id": setting["id"], **result})
    exact_clock = clock_independent_pair_bound(bodies, windows, coverage, names)
    as_json(DESTINATION, {"seed": SUBSET_SEED, "tiny_controls": 48, "controls": controls, "eye": eye,
                          "arbitrary_shared_clock_pairwise_bound": exact_clock, "wall_seconds": perf_counter() - started})
    print(DESTINATION)


if __name__ == "__main__":
    main()
