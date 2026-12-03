"""Certify rank-chart obstructions on the fixed exact-copy registrations."""

import json
import random
import time
from collections import defaultdict
from itertools import combinations, permutations, product

import replay
from trial import (
    ATLAS, CSV, GEAR, JSON, LENGTHS, NOTE, RESULTS, SEED, SHORT, WIDTH,
    atlas_rows, load_eyes, pin, shifts, utc, write_json,
)

DIRECTIONS = ("forward", "reverse")
PHASES = range(len(GEAR))


def zero_set(coefficient, constant, modulus):
    a, b = coefficient % modulus, constant % modulus
    if a:
        return 1 << (-b * pow(a, -1, modulus) % modulus)
    return 0 if b else (1 << modulus) - 1


def symbolic(edges, modulus):
    """Return displacement masks for consistency and componentwise injectivity."""
    graph = defaultdict(list)
    for a, b, delta in edges:
        graph[a].append((b, 1, delta))
        graph[b].append((a, -1, -delta))
    components = []
    forms = {}
    for root in graph:
        if root in forms:
            continue
        pending = [root]
        forms[root] = (0, 0)
        nodes = []
        while pending:
            node = pending.pop()
            nodes.append(node)
            a, b = forms[node]
            for other, sign, weight in graph[node]:
                if other not in forms:
                    forms[other] = ((a + sign) % modulus, (b + weight) % modulus)
                    pending.append(other)
        components.append(nodes)
    cycles = (1 << modulus) - 1
    for a, b, delta in edges:
        x, y = forms[a]
        v, w = forms[b]
        cycles &= zero_set(v - x - 1, w - y - delta, modulus)
        if not cycles:
            return 0, 0
    injective = cycles
    for nodes in components:
        for a, b in combinations(nodes, 2):
            x, y = forms[a]
            v, w = forms[b]
            injective &= ~zero_set(v - x, w - y, modulus)
            if not injective:
                return cycles, 0
    return cycles, injective


def numerical_one(edges, modulus, offset):
    # Compute only chart differences. Each separate component has a free origin.
    by_label = defaultdict(list)
    for i, j, difference in edges:
        expected = (difference + offset) % modulus
        by_label[i].append((j, expected))
        by_label[j].append((i, -expected))
    seen = set()
    all_injective = True
    for first in by_label:
        if first in seen:
            continue
        positions = {first: 0}
        pending = [first]
        for current in pending:
            for glyph, difference in by_label[current]:
                implied = (positions[current] + difference) % modulus
                if glyph in positions:
                    if positions[glyph] != implied:
                        return False, False
                else:
                    positions[glyph] = implied
                    pending.append(glyph)
        seen.update(positions)
        all_injective &= len(positions) == len(set(positions.values()))
    return True, all_injective


def numerical(edges, modulus):
    repeat_deltas = {}
    for a, b, delta in edges:
        if repeat_deltas.setdefault((a, b), delta % modulus) != delta % modulus:
            # An equal arrow cannot carry two distinct differences for any common offset.
            return 0, 0
    consistent, allowed = 0, 0
    for offset in range(modulus):
        passes, injective = numerical_one(edges, modulus, offset)
        consistent |= passes << offset
        allowed |= injective << offset
    return consistent, allowed


def exact_small(edges, modulus):
    found = 0
    a, b, delta = edges[0]
    for chart in permutations(range(modulus)):
        offset = (chart[b] - chart[a] - delta) % modulus
        if all((chart[j] - chart[i] - weight) % modulus == offset for i, j, weight in edges):
            found |= 1 << offset
    return found


def calibrate():
    rng = random.Random(SEED)
    true_tiny = 0
    local_gap = 0
    permutations_checked = 0
    for k in range(128):
        modulus = 5 if k % 2 == 0 else 7
        chart = rng.sample(range(modulus), modulus)
        relative = rng.randrange(modulus)
        labels = [tuple(rng.choices(range(modulus), k=2)) for _ in range(1 + k % 12)]
        edges = [(a, b, (chart[b] - chart[a] - relative) % modulus) for a, b in labels]
        if k % 4 >= 2:
            a, b, delta = edges[-1]
            edges[-1] = (a, b, (delta + 1) % modulus)
        allowed = symbolic(edges, modulus)
        assert allowed == numerical(edges, modulus)
        exact = exact_small(edges, modulus)
        assert exact & ~allowed[1] == 0
        if k % 4 < 2:
            assert exact & (1 << relative)
        true_tiny += bool(exact)
        local_gap += allowed[1] != exact
        permutations_checked += 120 if modulus == 5 else 5040
    collision = [(0, 0, 0), (0, 1, 0)]
    disconnected = [(0, 0, 0), (0, 1, 1), (0, 2, 2), (3, 4, 2)]
    assert symbolic(collision, 5) == numerical(collision, 5) == (1, 0)
    assert symbolic(disconnected, 5) == numerical(disconnected, 5) == (1, 1)
    assert exact_small(collision, 5) == exact_small(disconnected, 5) == 0
    for direction, _ in product(DIRECTIONS, range(8)):
        phase_a, phase_b = rng.randrange(17), rng.randrange(17)
        start_a, start_b = rng.randrange(WIDTH), rng.randrange(WIDTH)
        display = rng.sample(range(WIDTH), WIDTH)
        source = rng.choices(range(WIDTH), k=34)
        a = [replay.shift_at(i, phase_a, direction) for i in range(len(source))]
        b = [replay.shift_at(i, phase_b, direction) for i in range(len(source))]
        left = [display[(s + t + start_a) % WIDTH] for s, t in zip(source, a)]
        right = [display[(s + t + start_b) % WIDTH] for s, t in zip(source, b)]
        edges = [(x, y, (v - u) % WIDTH) for x, y, u, v in zip(left, right, a, b)]
        observed = symbolic(edges, WIDTH)
        assert observed == numerical(edges, WIDTH)
        assert observed[1] & (1 << ((start_b - start_a) % WIDTH))
    return {
        "seeded_small_graphs": 128, "exact_nonempty": true_tiny, "relaxation_more_permissive": local_gap,
        "seeded_permutations_checked": permutations_checked, "explicit_collision_and_disjoint_cases": 2,
        "supplied_chart_copy_plants": 16,
    }


def observation(rows, book):
    return [
        (left + i, right + i, rows[a][left + i + 1], rows[b][right + i + 1])
        for _, a, left, b, right, length in book for i in range(length)
    ]


def physical_observation(physical, book):
    results = []
    for _, a, left, b, right, length in book:
        projected_a = enumerate(physical[a][left + 1:left + length + 1], left)
        projected_b = enumerate(physical[b][right + 1:right + length + 1], right)
        results.extend((i, j, va, vb) for (i, va), (j, vb) in zip(projected_a, projected_b))
    return results


def count(mask):
    return bin(mask).count("1")


def grade(raw, physical, book):
    """Count surviving necessary conditions without exporting candidate placements."""
    descendants = defaultdict(list)
    for row in book:
        _, a, _, b, _, _ = row
        descendants[a, b].append(row)
    batches = [("individual", [row]) for row in book] + [
        ("same-body-pair", assigned) for assigned in descendants.values()
    ]
    report = []
    for direction in DIRECTIONS:
        gear = GEAR if direction == "forward" else GEAR[::-1]
        streaming = [shifts(max(LENGTHS), p, gear) for p in PHASES]
        direct = [[replay.shift_at(i, p, direction) for i in range(max(LENGTHS))] for p in PHASES]
        for kind, rows in batches:
            arrow = observation(raw, rows)
            physical_arrow = physical_observation(physical, rows)
            assert arrow == physical_arrow
            cycle_params = 0
            params = 0
            with_offsets = 0
            for a, b in product(PHASES, repeat=2):
                edges = [(u, v, (streaming[b][y] - streaming[a][x]) % WIDTH) for x, y, u, v in arrow]
                check = [(u, v, (direct[b][y] - direct[a][x]) % WIDTH) for x, y, u, v in physical_arrow]
                cycles, mask = symbolic(edges, WIDTH)
                assert (cycles, mask) == numerical(check, WIDTH)
                cycle_params += count(cycles)
                params += count(mask)
                with_offsets += bool(mask)
            report.append({
                "direction": direction, "scope": kind, "ids": [row[0] for row in rows],
                "bodies": [SHORT[rows[0][1]], SHORT[rows[0][3]]],
                "aligned_cells": len(arrow), "phase_and_offset_cells": len(PHASES) ** 2 * WIDTH,
                "cycle_consistent_settings": cycle_params, "cycle_and_injectivity_settings": params,
                "phase_pairs_with_any_offsets": with_offsets,
            })
    return report


if __name__ == "__main__":
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up 6 protocol\n", 1)[1]
    protocol = protocol.split(b"\n### Follow-up 5 protocol\n", 1)[0].strip()
    calibration = calibrate()
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    eyes, panels, _ = load_eyes(csv_bytes, json_bytes)
    physical = [replay.extract_geometry(replay.rendered_rows(panel)) for panel in panels]
    results = grade(eyes, physical, atlas_rows(atlas_bytes.decode()))
    receipt = {
        "command": "python3 -B scripts/work/W135/wheel_cycles.py",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "protocol": pin(protocol), "controls": calibration, "results": results,
    }
    print(json.dumps(write_json(RESULTS / "wheel_cycles.json", receipt), indent=2))
