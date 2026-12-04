"""Lower bounds for any output naming with W241's literal keys held fixed."""

import random
from collections import Counter
from itertools import permutations
from time import perf_counter

from conditions import INVENTORIES as BASIC_INVENTORIES, MOD
from screen import OUTPUT, SEED, as_json, read_eyes, setting_menu
from work.W060.solver import LENGTHS

DESTINATION = OUTPUT.with_name("literal_support.json")
SUPPORT_SEED = f"{SEED}:literal-support"
PUNCTUATION = frozenset(".,;:!?-'\"()")
INVENTORIES = {
    **BASIC_INVENTORIES,
    **{f"{name}_plus_punctuation": chars | PUNCTUATION for name, chars in BASIC_INVENTORIES.items()},
}


def opposite_axis_bound(loss):
    row_floors = [min(row) for row in loss]
    return sum(row_floors) + sum(
        min(cell - floor for cell, floor in zip(column, row_floors)) for column in zip(*loss)
    )


def weighted_bounds(loss, frequencies, live):
    unavailable = len(loss) - len(live)
    dead_rank_capacity = sum(sorted(frequencies)[:unavailable])
    dual_residual = max(opposite_axis_bound(loss), opposite_axis_bound(list(zip(*loss))))
    live_floors = [min(row[r] for r in live) for row in loss]
    live_residual = sum(min(row[r] - floor for row, floor in zip(loss, live_floors)) for r in live)
    distinct_dead_penalties = sorted(freq - floor for freq, floor in zip(frequencies, live_floors))
    combined = sum(live_floors) + live_residual + sum(distinct_dead_penalties[:unavailable])
    return {
        "unreachable_rank_count": unavailable, "capacity": dead_rank_capacity, "row_column": dual_residual,
        "live_and_unreachable": combined, "max_lower_bound": max(dead_rank_capacity, dual_residual, combined),
    }


def measure(cells, glyphs, permitted):
    n = len(glyphs)
    counts = {g: Counter() for g in glyphs}
    for glyph, shift in cells:
        counts[glyph][shift] += 1
    phase_support = {shift: {(rank + shift) % n for rank in permitted} for shift in range(n)}
    live = set().union(*(phase_support[d] for _, d in cells))
    frequencies = [sum(counts[g].values()) for g in glyphs]
    assert sum(frequencies) == len(cells)
    loss_by_phase = [[sum(amount for shift, amount in counts[g].items() if rank not in phase_support[shift])
                      for rank in range(n)] for g in glyphs]
    direct = {g: [0] * n for g in glyphs}
    for glyph, shift in cells:
        for rank, loss in enumerate(direct[glyph]):
            direct[glyph][rank] = loss + ((rank - shift) % n not in permitted)
    assert loss_by_phase == [direct[g] for g in glyphs]
    return weighted_bounds(loss_by_phase, frequencies, live), loss_by_phase


def tiny_controls(rng):
    gaps = []
    for modulus in (3, 5, 7):
        for _ in range(32):
            glyphs = list(range(modulus))
            allowed = set(rng.sample(glyphs, rng.randrange(1, modulus + 1)))
            cells = [(rng.choice(glyphs), rng.choice(glyphs)) for _ in range(rng.randrange(1, 21))]
            bounds, loss = measure(cells, glyphs, allowed)
            exact = min(sum(loss[g][r] for g, r in enumerate(chart)) for chart in permutations(glyphs))
            assert exact >= bounds["max_lower_bound"]
            gaps.append(exact - bounds["max_lower_bound"])
    return {"cases": len(gaps), "tight": gaps.count(0), "largest_gap": max(gaps)}


def clock(setting):
    return [setting["input"].index(ch) for ch in setting["key"]]


def full_controls(menu, rng):
    controls = []
    glyphs = list(range(MOD))
    for setting in menu:
        shifts = clock(setting)
        for name, alphabet in INVENTORIES.items():
            allowed = sorted(setting["input"].index(ch) for ch in alphabet)
            output = rng.sample(glyphs, MOD)
            cells = []
            for length in LENGTHS:
                for t in range(length):
                    shift = shifts[t % len(shifts)]
                    glyph = output[(rng.choice(allowed) + shift) % MOD]
                    cells.append((glyph, shift))
            known_rank = {g: r for r, g in enumerate(output)}
            assert all((known_rank[g] - shift) % MOD in allowed for g, shift in cells)
            bounds, _ = measure(cells, glyphs, set(allowed))
            assert bounds["max_lower_bound"] == 0
            controls.append({"id": setting["id"], "inventory": name, "cells": len(cells),
                             "distinct_glyphs": len({g for g, _ in cells}), **bounds})
    return controls


def main():
    started = perf_counter()
    rng = random.Random(SUPPORT_SEED)
    menu = setting_menu()
    tiny = tiny_controls(rng)
    controls = full_controls(menu, rng)
    bodies, glyphs, _, _ = read_eyes()
    result = []
    for setting in menu:
        shifts = clock(setting)
        cells = [(g, shifts[t % len(shifts)]) for body in bodies for t, g in enumerate(body)]
        measurements = {}
        for name, alphabet in INVENTORIES.items():
            indices = {setting["input"].index(ch) for ch in alphabet}
            measurements[name] = measure(cells, glyphs, indices)[0]
        result.append({"id": setting["id"], "inventories": measurements})
    as_json(DESTINATION, {"seed": SUPPORT_SEED, "inventories": {name: ''.join(sorted(chars))
                                                               for name, chars in INVENTORIES.items()},
                          "tiny": tiny, "supplied_wire": controls, "eye": result,
                          "wall_seconds": perf_counter() - started})
    print(DESTINATION)


if __name__ == "__main__":
    main()
