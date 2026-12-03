"""Reduce the chart-cycle failures to physical aligned-comparison witnesses."""

import json
import random
import time
from itertools import combinations, product

import replay
from trial import (
    ATLAS, CSV, GEAR, JSON, LENGTHS, NOTE, RESULTS, SEED, SHORT, WIDTH,
    atlas_rows, load_eyes, pin, shifts, utc, write_json,
)
from wheel_cycles import DIRECTIONS, PHASES, count, exact_small, numerical, symbolic


def reduce_ordered(indices, rejects):
    remaining = list(indices)
    if not rejects(remaining):
        return None
    for cell in reversed(remaining.copy()):
        changed = [i for i in remaining if i != cell]
        if rejects(changed):
            remaining = changed
    return remaining


def short_controls():
    rng = random.Random(SEED)
    sizes = []
    for _ in range(16):
        a, b = rng.sample(range(7), 2)
        edges = [(a, a, 0), (a, b, 0)]
        for _ in range(7):
            p, q = rng.sample(range(7), 2)
            edges.append((p, q, rng.randrange(7)))

        def rejects(indices):
            tested = [edges[i] for i in indices]
            observed = symbolic(tested, 7)
            assert observed == numerical(tested, 7)
            return observed[1] == 0

        core = reduce_ordered(range(len(edges)), rejects)
        assert core and rejects(core) and exact_small([edges[i] for i in core], 7) == 0
        assert all(not rejects([i for i in core if i != removed]) for removed in core)
        sizes.append(len(core))
    collision = [(0, 0, 0), (0, 1, 0)]
    disconnected = [(0, 0, 0), (0, 1, 1), (0, 2, 2), (3, 4, 2)]
    core = reduce_ordered(range(2), lambda indices: not symbolic([collision[i] for i in indices], 5)[1])
    assert core == [0, 1] and not numerical(collision, 5)[1]
    assert reduce_ordered(range(4), lambda indices: not symbolic([disconnected[i] for i in indices], 5)[1]) is None
    assert numerical(disconnected, 5)[1] == 1
    return {"seeded_contradictions": 16, "core_sizes": sizes, "explicit_collision_and_disjoint_cases": 2}


def indexed_rows(assigned):
    cited_by = {}
    for name, a, left, b, right, length in assigned:
        for offset in range(length):
            cell = (a, left + offset, b, right + offset)
            cited_by.setdefault(cell, []).append(name)
    cells = sorted(cited_by)
    return cells, [cited_by[cell] for cell in cells]


def phase_cases(cells, raws, reference):
    cases = {}
    for direction in DIRECTIONS:
        if reference:
            paths = [[replay.shift_at(i, p, direction) for i in range(max(LENGTHS))] for p in PHASES]
        else:
            gear = GEAR if direction == "forward" else GEAR[::-1]
            paths = [shifts(max(LENGTHS), p, gear) for p in PHASES]
        observed = [(raws[a][left + 1], raws[b][right + 1]) for a, left, b, right in cells]
        cases[direction] = [
            [(ga, gb, (paths[q][right] - paths[p][left]) % WIDTH)
             for (a, left, b, right), (ga, gb) in zip(cells, observed)]
            for p, q in product(PHASES, repeat=2)
        ]
    return cases


def survivors(cases, indices, solve):
    totals = []
    for direction in DIRECTIONS:
        total = 0
        for edges in cases[direction]:
            retained = [edges[i] for i in indices]
            _, valid = solve(retained, WIDTH)
            total += count(valid)
        totals.append(total)
    return totals


def analyze_group(assigned, raw, physical):
    cells, sources = indexed_rows(assigned)
    fast = phase_cases(cells, raw, reference=False)
    independent = phase_cases(cells, physical, reference=True)
    assert fast == independent
    names = [entry[0] for entry in assigned]
    every = tuple(range(len(cells)))
    primary = {}

    def tally(indices):
        key = tuple(indices)
        if key not in primary:
            primary[key] = survivors(fast, key, symbolic)
        return primary[key]

    def verify(indices):
        key = tuple(indices)
        result = tally(key)
        assert survivors(independent, key, numerical) == result
        return result

    whole_omits = []
    minimal_registrations = []
    for size in range(1, len(names) + 1):
        for subrows in combinations(names, size):
            indices = [i for i, labels in enumerate(sources) if any(label in labels for label in subrows)]
            totals = verify(indices)
            whole_omits.append({"rows": subrows, "survivors_forward_reverse": totals})
            if not any(totals) and not any(set(previous) < set(subrows) for previous in minimal_registrations):
                minimal_registrations.append(subrows)
    assert not any(verify(every))
    full_omits = [
        verify([i for i in every if i != remove])
        for remove in every
    ]
    surviving_omissions = [sum(counts[k] != 0 for counts in full_omits) for k in range(len(DIRECTIONS))]
    critical = [i for i, results in enumerate(full_omits) if any(results)]
    core = reduce_ordered(every, lambda indices: not any(tally(indices)))
    assert core and not any(verify(core))
    weakens = [verify([i for i in core if i != remove]) for remove in core]
    assert all(any(value) for value in weakens)

    def row(index):
        a, left, b, right = cells[index]
        glyph_a, glyph_b = physical[a][left + 1], physical[b][right + 1]
        assert (glyph_a, glyph_b) == (raw[a][left + 1], raw[b][right + 1])
        for name in sources[index]:
            _, owner_a, start_a, owner_b, start_b, length = next(entry for entry in assigned if entry[0] == name)
            assert (owner_a, owner_b) == (a, b) and 0 <= left - start_a == right - start_b < length
        return {
            "a": SHORT[a], "a_body_index": left, "a_glyph": glyph_a,
            "b": SHORT[b], "b_body_index": right, "b_glyph": glyph_b, "rows": sources[index],
        }

    return {
        "ids": names, "distinct_aligned_comparisons": len(cells),
        "nonempty_whole_row_subsets": whole_omits,
        "inclusion_minimal_whole_row_groups_failing_both": minimal_registrations,
        "minimum_whole_rows_failing_both": min(map(len, minimal_registrations)),
        "surviving_single_comparison_omissions_by_direction": surviving_omissions,
        "critical_single_comparisons": [
            {**row(index), "survivors_after_omission_forward_reverse": full_omits[index]}
            for index in critical
        ],
        "deletion_minimal_comparisons": [
            {**row(index), "survivors_after_omission_forward_reverse": remaining}
            for index, remaining in zip(core, weakens)
        ],
    }


if __name__ == "__main__":
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up 7 protocol\n", 1)[1]
    protocol = protocol.split(b"\n### Follow-up 6 protocol\n", 1)[0].strip()
    controls = short_controls()
    receipt = json.loads((RESULTS / "wheel_cycles.json").read_bytes())
    excluded = [
        {
            tuple(item["ids"]) for item in receipt["results"]
            if item["scope"] == "same-body-pair" and item["direction"] == direction
            and item["cycle_and_injectivity_settings"] == 0
        } for direction in DIRECTIONS
    ]
    common = set.intersection(*excluded)
    assert len(common) == 5
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    eyes, panels, _ = load_eyes(csv_bytes, json_bytes)
    physical = [replay.extract_geometry(replay.rendered_rows(panel)) for panel in panels]
    book = {entry[0]: entry for entry in atlas_rows(atlas_bytes.decode())}
    checks = [
        analyze_group([book[name] for name in names], eyes, physical)
        for names in sorted(common)
    ]
    result = {
        "command": "python3 -B scripts/work/W135/wheel_witnesses.py",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "protocol": pin(protocol), "controls": controls, "results": checks,
    }
    print(json.dumps(write_json(RESULTS / "wheel_witnesses.json", result), indent=2))
