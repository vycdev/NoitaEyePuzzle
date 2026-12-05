"""Verify the unchanged chart suffix shared by every uppercase seed."""

import random
from itertools import permutations
from time import perf_counter

import certificates
import followups
import independent
import model
import run

PREFIX = 29
PLANT_SEED = 20261208370
PALETTES = {
    "ordinary": frozenset(model.ORDINARY),
    "prose": certificates.WIDE,
    "broad": frozenset(model.ORDINARY + "0123456789.,?!:;'-()\"&/" +
                       "".join(c for c in model.ALPHABET if "a" <= c <= "z")),
}


def fixed_ranks(body, sorted_glyphs):
    indices = {glyph: q for q, glyph in enumerate(sorted_glyphs)}
    return {
        t: (indices[new] - indices[old] - 1) % 83
        for t, (old, new) in enumerate(zip(body[1:], body[6:]), start=5)
        if indices[old] >= PREFIX and indices[new] >= PREFIX
    }


def check_physical(physical, glyphs):
    columns = {q for q in glyphs[PREFIX:]}
    traces = []
    for _, coords, _, rows in physical:
        body = [int("".join(str(rows[r][c]) for r, c in site), 5) for site in coords][2:]
        trace = {}
        for lane in range(5):
            wire = body[lane::5]
            for hit, (a, b) in enumerate(zip(wire, wire[1:]), start=1):
                if a in columns and b in columns:
                    trace[5*hit + lane] = (glyphs.index(b) - 1 - glyphs.index(a)) % 83
        traces.append(trace)
    return tuple(traces)


def describe(packet, glyphs):
    rows = []
    for body in packet:
        fixed = fixed_ranks(body, glyphs)
        row = {"fixed_cells": len(fixed), "payload": len(body) - 1}
        for name, palette in PALETTES.items():
            exceptions = [t for t, p in sorted(fixed.items()) if model.ALPHABET[p] not in palette]
            fences = [-1] + exceptions + [len(body) - 1]
            optimistic_span = max(b - a - 1 for a, b in zip(fences, fences[1:]))
            row[name] = {"exceptions": len(exceptions), "optimistic_span": optimistic_span}
        rows.append(row)
    return rows


def prove_controls():
    toy_case_count = 0
    toy = tuple(range(13))
    for k in range(8):
        for preferred in permutations(range(7), k):
            arranged = preferred + tuple(i for i in toy if i not in preferred)
            assert arranged[7:] == toy[7:] and len(set(arranged)) == len(toy)
            toy_case_count += 1
    rng = random.Random(PLANT_SEED)
    glyphs = run.SYNTHETIC_GLYPHS
    check_cells = 0
    for i in range(256):
        seed = "".join(rng.choices(model.ALPHABET[:PREFIX], k=rng.randrange(5, 81)))
        keyed = model.chart_for(seed, glyphs)
        assert keyed == independent.table(seed, glyphs)
        assert keyed[PREFIX:] == glyphs[PREFIX:]
        registers = rng.choices(range(83), k=5)
        plain = rng.choices(range(83), k=108)
        body = [66]
        for t, p in enumerate(plain):
            lane = (t + i) % 5
            emitted = (p + registers[lane]) % 83
            body.append(keyed[emitted])
            registers[lane] = (p + registers[lane] + 1) % 83
        fixed = fixed_ranks(body, glyphs)
        assert all(plain[t] == value for t, value in fixed.items())
        check_cells += len(fixed)
    glyph_a, glyph_b, glyph_c = glyphs[29:32]
    original = list(glyphs)
    swapped = original.copy()
    swapped[29], swapped[30] = swapped[30], swapped[29]
    body = (66, glyph_a, 0, 0, 0, 0, glyph_c)
    assert fixed_ranks(body, glyphs)[5] == 1
    assert (swapped.index(glyph_c) - swapped.index(glyph_a) - 1) % 83 == 0
    return {"toy_prefixes": toy_case_count, "random_seeds": 256, "random_fixed_cells": check_cells,
            "seed": PLANT_SEED, "upper_chart_swap_changes_rank": [1, 0]}


def main():
    start_utc, start = run.now(), perf_counter()
    controls = prove_controls()
    eyes, _, glyphs, physical = run.read_eyes()
    summaries = describe(eyes, glyphs)
    fixed = tuple(fixed_ranks(body, glyphs) for body in eyes)
    assert fixed == check_physical(physical, glyphs)
    for summary, locations, body in zip(summaries, fixed, eyes):
        selected = {}
        for palette_name, palette in PALETTES.items():
            exception = next(((t, p) for t, p in locations.items() if model.ALPHABET[p] not in palette), None)
            if exception is not None:
                t, p = exception
                selected[palette_name] = {
                    "payload_index": t, "previous_raw_index": t - 3, "current_raw_index": t + 2,
                    "glyph_pair": [body[t-4], body[t+1]], "fixed_rank": p,
                    "fixed_character": model.ALPHABET[p],
                }
        summary["first_exception_witnesses"] = selected
    actual = run.replay_menu(eyes, glyphs, physical)
    for seed in model.SEEDS:
        for text, cell_list in zip(actual[f"{seed}/plaintext"], fixed):
            assert all(model.RANK[text[t]] == p for t, p in cell_list.items())
    histogram = [
        {"draw": row["draw"], "panels": describe(packet, glyphs)}
        for packet, row in run.histogram_nulls(eyes)
    ]
    generator = followups.packet_controls(eyes, followups.PHYSICAL_SEED, "physical")
    euler = []
    while True:
        try:
            packet, summary = next(generator)
        except StopIteration as finished:
            cap = finished.value
            break
        summary["panels"] = describe(packet, glyphs)
        euler.append(summary)
    result = {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "palettes": {key: "".join(c for c in model.ALPHABET if c in value) for key, value in PALETTES.items()},
        "qualification": controls,
        "eye_by_panel": dict(zip(run.NICKNAMES, summaries)),
        "histogram": histogram, "physical_euler": euler, "physical_end": cap,
    }
    run.dump(run.RESULTS / "seed_invariant.json", result)
    print({"fixed": sum(row["fixed_cells"] for row in summaries),
           "exceptions": {key: sum(row[key]["exceptions"] for row in summaries) for key in PALETTES}})


if __name__ == "__main__":
    main()
