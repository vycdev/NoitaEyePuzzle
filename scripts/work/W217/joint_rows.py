"""Use the same literal ring for both reads within each physical row pair."""

import json
import random
from itertools import product
from pathlib import Path
from time import perf_counter

import replay
from row_phases import retained_steps, row_observations
from trial import (
    ALPHABET_HEAD, BULK, ENGLISH, FINNISH, RANK, RESULTS, Panel, glyph_rows,
    identity, load_inputs, protocol_hash, toy_geometry,
)
from walks import (
    BANDS, SIGNS, Arm, accept_masks, direct_costs, expand, failure_planes,
    physical_plan, stream_plan, walks,
)


TITLE = "### Follow-up 11 — Keep clock and feedback reads on the same row-local ring"


def directional_variants(word, step):
    return {tuple(RANK[word[(start + step * i) % len(word)]] for i in range(len(word)))
            for start in range(len(word))}


def direction_menus(words, variants):
    result = []
    for directions in product((1, -1), repeat=2):
        readings = [directional_variants(word, step) for word, step in zip(words, directions)]
        result.append(tuple(i for i, setting in enumerate(product(*variants))
                            if setting[0] in readings[0] and setting[1] in readings[1]))
    return result


def masked_minimum(planes, scope):
    values = 0
    for i in range(len(planes) - 1, -1, -1):
        zero_branch = scope & ~planes[i]
        if zero_branch:
            scope = zero_branch
        else:
            values |= 1 << i
    return values


def groups(panel, arm, chart_rank, build):
    split = row_observations(panel, retained_steps(panel, arm, build), arm, chart_rank)
    rows = {}
    for (row, _), cells in split.items():
        rows.setdefault(row, []).extend(cells)
    return rows


def assess(geo, csv, variants, signs, directions):
    width, accepts = accept_masks(variants, signs)
    scopes = ((1 << width) - 1, *(sum(1 << i for i in row) for row in directions))
    summaries = [[0] * len(scopes) for _ in range(2)]
    checked = 0
    for i, physical_rows in enumerate(geo):
        for row, cells in physical_rows.items():
            masks = [accepts(*cell) for cell in cells]
            if csv is not None:
                reference = direct_costs(csv[i][row], variants, signs, 0)
            for alphabet in (0, 1):
                planes = failure_planes((flags[alphabet] for flags in masks), width)
                floors = [masked_minimum(planes, scope) for scope in scopes]
                if csv is not None:
                    vector = expand(planes, width)
                    assert vector == reference[alphabet]
                    assert floors == [min(vector), *(min(vector[j] for j in indices) for indices in directions)]
                    checked += width
                summaries[alphabet] = [x + y for x, y in zip(summaries[alphabet], floors)]
    return {"free_row_directions": [row[0] for row in summaries],
            "common_directions": [min(row[1:]) for row in summaries],
            "costs_replayed": checked}


def make_plants():
    rng = random.Random(217011)
    controls = []
    for i, (band, swapped, mode) in enumerate(product(BANDS, (False, True), ("serial", "paired"))):
        arm = Arm(band, swapped, mode, False, "row", True)
        signs = SIGNS[i % len(SIGNS)]
        variants = tuple(walks(word) for word in arm.words)
        widths = (27, 24, 27, 26, 13)
        rows, coords = toy_geometry(widths)
        physical = replay.rebuild(rows, coords)
        sites = tuple(tri.site for tri in physical[1:])
        plan = stream_plan(Panel("plant", (), sites, physical), arm)
        source = (ENGLISH if swapped else FINNISH).replace(".", " ")[:len(plan)]
        assert len(source) == len(plan) and set(source) <= set(ALPHABET_HEAD)
        per_row = []
        for pair in range(len(widths)):
            dirs = (1, -1) if i % 2 == 0 else (1 - 2 * (pair % 2), 1 - 2 * ((pair // 2) % 2))
            per_row.append(tuple(rng.choice(sorted(directional_variants(word, sign)))
                                 for word, sign in zip(arm.words, dirs)))
        seeds = [[rng.randrange(1, 83), rng.randrange(1, 83)] for _ in widths]
        cipher = []
        for t, (letter, (lane, tick, driver, prev)) in enumerate(zip(source, plan)):
            row = sites[t][0]
            own, opposing = per_row[row][lane], per_row[row][driver]
            past = seeds[row][driver] if prev is None else cipher[prev]
            cipher.append((RANK[letter] + signs[0] * own[tick % len(own)]
                           + signs[1] * opposing[past % len(opposing)]) % 83)
        chart = tuple(range(16, 99))
        chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
        raw = (117, *(chart[rank] for rank in cipher))
        filled = replay.rebuild(glyph_rows(rows, coords, raw), coords)
        assert tuple(tri.value for tri in filled) == raw
        panel = Panel("plant", raw, sites, filled)
        dirs = direction_menus(arm.words, variants)
        result = assess([groups(panel, arm, chart_rank, physical_plan)],
                        [groups(panel, arm, chart_rank, stream_plan)], variants, signs, dirs)
        assert result["free_row_directions"] == [0, 0]
        if i % 2 == 0:
            assert result["common_directions"] == [0, 0]
        controls.append({"arm": arm.label, "signs": signs, "fixed_directions": i % 2 == 0, "counts": result})
    return controls


def main():
    start = perf_counter()
    controls = make_plants()
    panels, chart = load_inputs()
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    lower_path = RESULTS / "row_phases.json"
    lower = {
        (row["band"], row["assignment"], row["mode"], tuple(row["signs"])): row["local_feed"]
        for row in json.loads(lower_path.read_text())["declarations"]
    }
    source = BULK / "typed_nulls.jsonl"
    with source.open(encoding="utf-8") as file:
        nulls = [json.loads(next(file))["raw"] for _ in range(12)]
    eye = tuple(p.raw for p in panels)
    packets = [[Panel(p.name, tuple(raw), p.sites, p.physical) for p, raw in zip(panels, packet)]
               for packet in (eye, *nulls)]
    scopes = []
    for band, swapped, mode in product(BANDS, (False, True), ("serial", "paired")):
        arm = Arm(band, swapped, mode, False, "row", False)
        assignment = "swapped" if swapped else "recorded"
        variants = tuple(walks(word) for word in arm.words)
        dirs = direction_menus(arm.words, variants)
        inputs = [[groups(panel, arm, chart_rank, physical_plan) for panel in packet] for packet in packets]
        reading_check = [[groups(panel, arm, chart_rank, stream_plan) for panel in packet]
                         for packet in packets[:2]]
        assert inputs[:2] == reading_check
        for signs in SIGNS:
            counts = [assess(packet, reading_check[i] if i < 2 else None,
                             variants, signs, dirs) for i, packet in enumerate(inputs)]
            fixed = lower[band, assignment, mode, signs]
            assert all(a <= b <= c for a, b, c in zip(fixed, counts[0]["free_row_directions"],
                                                    counts[0]["common_directions"]))
            scopes.append({"band": band, "assignment": assignment, "mode": mode, "signs": signs,
                           "eye": counts[0], "nulls": counts[1:]})
    keys = ("free_row_directions", "common_directions")
    payload = {"protocol_sha256": protocol_hash(TITLE), "scope": scopes, "controls": controls,
               "files": [identity(p) for p in (Path(__file__), source, lower_path)],
               "eye_minima": {key: [min(row["eye"][key][i] for row in scopes) for i in range(2)]
                              for key in keys},
               "null_minima": {key: [[min(row["nulls"][draw][key][i] for row in scopes) for i in range(2)]
                                     for draw in range(len(nulls))] for key in keys}}
    target = RESULTS / "joint_rows.json"
    target.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({"wall_seconds": perf_counter() - start, "eye": payload["eye_minima"],
                      "nulls": payload["null_minima"]}))


if __name__ == "__main__":
    main()
