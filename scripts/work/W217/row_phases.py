"""Bound row-local phase freedoms using only within-row ciphertext history."""

import json
import random
from collections import defaultdict
from dataclasses import replace
from itertools import product
from pathlib import Path
from time import perf_counter

import replay
from trial import (
    ALPHABET_HEAD, ENGLISH, FINNISH, PREFIX, RANK, RESULTS, Panel, glyph_rows,
    identity, load_inputs, protocol_hash, toy_geometry,
)
from walks import (
    BANDS, SIGNS, Arm, accept_masks, direct_costs, expand, failure_planes,
    physical_plan, stream_plan, walks,
)


def retained_steps(panel, arm, build):
    offset = int(arm.indicator)
    retained = []
    for i, (lane, tick, driver, prior) in enumerate(build(panel, arm)):
        if prior is None or prior + offset < PREFIX or i + offset < PREFIX:
            continue
        row = panel.sites[i + offset][0]
        if row == panel.sites[prior + offset][0]:
            retained.append((i + offset, prior + offset, row, lane, tick, driver))
    return tuple(retained)


def verify_frames(panel, arm, reference):
    required = [(t, prev, row, lane) for t, prev, row, lane, _, _ in reference]
    for indicator, reset, clock in product((False, True), (False, True), ("row", "body")):
        alternate = replace(arm, indicator=indicator, reset=reset, clock=clock)
        other = retained_steps(panel, alternate, stream_plan)
        assert [(t, prev, row, lane) for t, prev, row, lane, _, _ in other] == required
        differences = defaultdict(set)
        for (_, _, row, lane, a, _), (_, _, _, _, b, _) in zip(reference, other):
            differences[row, lane].add(a - b)
        assert all(len(offsets) == 1 for offsets in differences.values())


def row_observations(panel, retained, arm, chart_rank):
    rows = defaultdict(list)
    lengths = tuple(map(len, arm.words))
    for t, previous, row, lane, tick, driver in retained:
        cipher = chart_rank[panel.raw[t + 1]]
        history = chart_rank[panel.raw[previous + 1]]
        rows[row, lane].append((lane, tick % lengths[lane], history % lengths[driver], cipher))
    return rows


def minimum_for_feed(vector, lane, sizes):
    n, m = sizes
    assert len(vector) == n * m
    if lane == 0:
        return [min(vector[i:m * n:m]) for i in range(m)]
    return [min(vector[j:j + m]) for j in range(0, n * m, m)]


def assess(panels, chart, arm, signs):
    chart_rank = {label: rank for rank, label in enumerate(chart)}
    variants = tuple(walks(word) for word in arm.words)
    sizes = tuple(map(len, variants))
    width, accepts = accept_masks(variants, signs)
    common = [[None, None], [None, None]]
    independent = [0, 0]
    retained, checked, groups, forced_groups = 0, 0, 0, [0, 0]
    for panel in panels:
        geometry = retained_steps(panel, arm, physical_plan)
        serialized = retained_steps(panel, arm, stream_plan)
        assert geometry == serialized
        verify_frames(panel, arm, geometry)
        geo_rows = row_observations(panel, geometry, arm, chart_rank)
        csv_rows = row_observations(panel, serialized, arm, chart_rank)
        assert geo_rows == csv_rows
        retained += len(geometry)
        groups += len(geo_rows)
        for identity, cells in geo_rows.items():
            lane = identity[1]
            flags = [accepts(*cell) for cell in cells]
            forward = direct_costs(csv_rows[identity], variants, signs, 0)
            for alphabet in (0, 1):
                counts = expand(failure_planes((pair[alphabet] for pair in flags), width), width)
                assert counts == forward[alphabet]
                checked += width
                floor = min(counts)
                independent[alphabet] += floor
                forced_groups[alphabet] += floor > 0
                cost = minimum_for_feed(counts, lane, sizes)
                previous = common[alphabet][lane]
                common[alphabet][lane] = cost if previous is None else [a + b for a, b in zip(previous, cost)]
    fixed_feed = [sum(min(cost) if cost else 0 for cost in costs) for costs in common]
    assert all(local <= shared for local, shared in zip(independent, fixed_feed))
    return {"shared_feed": fixed_feed, "local_feed": independent, "cells": retained,
            "groups": groups, "forced_groups_with_local_feed": forced_groups, "costs_replayed": checked}


def plants():
    rng = random.Random(217009)
    controls = []
    for index, (band, order, mode) in enumerate(product(BANDS, (False, True), ("serial", "paired"))):
        arm = Arm(band, order, mode, False, "row", False)
        signs = SIGNS[index % len(SIGNS)]
        variants = tuple(walks(word) for word in arm.words)
        rows, vertices = toy_geometry((29, 26, 19, 26, 17))
        physical = replay.rebuild(rows, vertices)
        sites = tuple(tri.site for tri in physical[1:])
        zeroed = replace(arm, reset=True)
        plan = stream_plan(Panel("plant", (), sites, physical), zeroed)
        chart = tuple(range(16, 99))
        source = (ENGLISH if order else FINNISH).replace(".", " ")[:len(plan)]
        assert len(source) == len(plan) and set(source) <= set(ALPHABET_HEAD)
        if index % 2:
            local = [tuple(rng.choice(word) for word in variants) for _ in range(5)]
        else:
            local = [tuple(rng.choice(word) for word in variants)] * 5
        clock = [tuple(rng.choice(word) for word in variants) for _ in range(5)]
        seeds = [[rng.randrange(1, 83), rng.randrange(1, 83)] for _ in range(5)]
        observed = []
        for i, ((lane, tick, driver, prior), letter) in enumerate(zip(plan, source)):
            row = sites[i][0]
            own, opposing = clock[row][lane], local[row][driver]
            rank = seeds[row][driver] if prior is None else observed[prior]
            observed.append((RANK[letter] + signs[0] * own[tick % len(own)]
                             + signs[1] * opposing[rank % len(opposing)]) % 83)
        raw = (117, *(chart[rank] for rank in observed))
        filled = replay.rebuild(glyph_rows(rows, vertices, raw), vertices)
        assert tuple(tri.value for tri in filled) == raw
        result = assess((Panel("plant", raw, sites, filled),), chart, arm, signs)
        assert result["local_feed"] == [0, 0]
        if not index % 2:
            assert result["shared_feed"] == [0, 0]
        controls.append({"arm": arm.label, "signs": signs, "feedback": "local" if index % 2 else "shared",
                         "counts": result})
    return controls


def main():
    start = perf_counter()
    controls = plants()
    panels, chart = load_inputs()
    declarations = []
    for band, swapped, mode, signs in product(BANDS, (False, True), ("serial", "paired"), SIGNS):
        arm = Arm(band, swapped, mode, False, "row", False)
        result = assess(panels, chart, arm, signs)
        declarations.append({"band": band, "assignment": "swapped" if swapped else "recorded",
                             "mode": mode, "signs": signs, **result})
    payload = {"protocol_sha256": protocol_hash(
                   "### Follow-up 9 — Let every row pair choose its own clock phase"),
               "files": [identity(Path(__file__))], "control_cases": controls, "declarations": declarations}
    path = RESULTS / "row_phases.json"
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({"wall_seconds": perf_counter() - start, "declarations": len(declarations),
                      "shared_minima": [min(row["shared_feed"][i] for row in declarations) for i in range(2)],
                      "local_minima": [min(row["local_feed"][i] for row in declarations) for i in range(2)]}))


if __name__ == "__main__":
    main()
