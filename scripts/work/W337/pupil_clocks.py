"""Finite support census for fixed physical-pupil advance rules."""

import json
import random
import time
from collections import Counter
from itertools import product

from scripts.work.W337 import model, replay, support, trial


SIZE = model.SIZE
FULL = support.FULL
ARM = ("first", "second", "apex", "left", "right")
FRAMES = ("encrypted", "external")
SEED = trial.SEED * 100 + 2
REST = tuple(range(support.TAIL, SIZE))
PIN = support.zero_phase_masks(support.PALETTES[66], "any-uppercase-keyword")
FORBIDDEN = tuple(model.ALPHABET.index(letter) for letter in model.ALPHABET
                  if letter not in support.PALETTES[66])
REJECTED = tuple(tuple((residue - plain) % SIZE for plain in FORBIDDEN) for residue in range(SIZE))
CPU_CAP = 900


def menu():
    tables = [[] for _ in ARM]
    for direction in ("up", "down"):
        for glyph in range(SIZE):
            first = glyph // 25
            second = (glyph // 5) % 5
            last = glyph % 5
            left, right = (first, second) if direction == "up" else (second, first)
            for table, entry in zip(tables, (first, second, last, left, right)):
                table.append(entry)
    unique = {}
    for arm, pupils in enumerate(tables):
        for increments in product(range(1, 6), repeat=5):
            steps = tuple(increments[pupil] for pupil in pupils)
            unique.setdefault(steps, (arm, increments))
    return unique


def recurrences(masks, full):
    zero = one = two = full
    for mask in masks:
        two, one, zero = (two & mask) | one, (one & mask) | zero, zero & mask
        if not two:
            break
    return zero, one, two


def min_level(level, support_bit):
    for index, valid in enumerate(level):
        if valid & support_bit or (index and level[index - 1]):
            return index
    return len(level)


def fast_masks(tagged, table):
    q = table[tagged[0]]
    for tag in tagged[1:]:
        rank = tag % SIZE
        if rank >= support.TAIL:
            offset = q % SIZE
            mask = PIN[rank]
            yield ((mask >> offset) | (mask << (SIZE - offset))) & FULL
        q += table[tag]


def fast(tagged, table):
    tail = recurrences(fast_masks(tagged, table), FULL)
    return min_level(tail, PIN[tagged[0] % SIZE]), min_level(tail, FULL)


def slow(rows, arm, increments):
    """Use physical orientation values and a circular histogram of corrected ranks."""
    histogram = [0] * SIZE
    q = 0
    first_rank = rows[0][0]
    for index, (rank, sites) in enumerate(rows):
        if index and rank >= support.TAIL:
            histogram[(rank - q) % SIZE] += 1
        q += increments[sites[arm]]
    misses = [0] * SIZE
    for corrected, count in enumerate(histogram):
        if count:
            for phase in REJECTED[corrected]:
                misses[phase] += count
    external = min(3, min(misses))
    if first_rank >= support.TAIL:
        for phase in REJECTED[first_rank]:
            misses[phase] += 1
    return min(3, min(misses)), external


def physical_record(digits, coords):
    left = min(range(3), key=lambda i: 2 * coords[i][1] + coords[i][0] % 2)
    right = max(range(3), key=lambda i: 2 * coords[i][1] + coords[i][0] % 2)
    assert left != right and 2 not in (left, right)
    rank = int("".join(map(str, digits)), 5)
    return rank, digits + (digits[left], digits[right])


def layouts(packet, shape, raw_frames, native=False, both_routes=False):
    tagged = []
    independent = []
    for body, panel, frame in zip(packet, shape, raw_frames):
        raw_rows, geometry = panel
        tagged.append(tuple(c + (SIZE if cell[1] == "down" else 0)
                            for c, cell in zip(body, geometry[1:])))
        if both_routes:
            positions = replay.row_geometry(raw_rows)
            stored = raw_rows if native else replay.draw_rows((frame,) + tuple(body), panel)
            physical = []
            for _, _, coords in positions[1:]:
                digit_tuple = tuple(stored[r][c] for r, c in coords)
                physical.append(physical_record(digit_tuple, coords))
            assert tuple(rank for rank, _ in physical) == tuple(body)
            independent.append(tuple(physical))
    return tagged, independent


def synthetic_fixture(text, arm, frame, advances, rng):
    charts = []
    for _ in range(3):
        start = rng.sample(range(support.TAIL), rng.randrange(1, support.TAIL + 1))
        charts.append(tuple(start + [rank for rank in range(SIZE) if rank not in start]))
    upper = ((0, 0), (0, 1), (1, 0))
    lower = ((1, 2), (1, 1), (0, 2))
    coords = (upper, lower)
    q = rng.randrange(SIZE)
    emitted = [66] if frame == "external" else []
    for t, letter in enumerate(text, start=len(emitted)):
        p = replay.ORACLE_ALPHABET.index(letter)
        chart = rng.choice(charts)
        if t == 0:
            q = (chart.index(66) - p) % SIZE
        read_order = chart[q:] + chart[:q]
        c = read_order[p]
        pupils = physical_record(replay.digits(c), coords[t % 2])[1]
        emitted.append(c)
        q = (q + advances[pupils[arm]]) % SIZE
    assert emitted[0] == 66 and set(text) <= support.PALETTES[38]
    physical = [physical_record(replay.digits(c), coords[t % 2]) for t, c in enumerate(emitted)]
    tagged = tuple(c + (t % 2) * SIZE for t, c in enumerate(emitted))
    return tagged, physical


def qualify(laws):
    rng = random.Random(SEED)
    for _ in range(256):
        size = rng.randrange(3, 10)
        gate = rng.randrange(1 << size)
        masks = [rng.randrange(1 << size) for _ in range(rng.randrange(1, 22))]
        full = (1 << size) - 1
        have = recurrences(iter(masks), full)
        for budget in range(3):
            assert have[budget] == sum((1 << phase) for phase in range(size)
                                       if sum(not mask & (1 << phase) for mask in masks) <= budget)
        expected = min(sum(not mask & (1 << phase) for mask in [gate] + masks) for phase in range(size))
        assert min_level(have, gate) == min(expected, 3)
    # Build the address tables via native coordinates, independent of digit arithmetic.
    upper = ((0, 0), (0, 1), (1, 0))
    lower = ((1, 2), (1, 1), (0, 2))
    tags = tuple(physical_record(replay.digits(rank), coords)[1]
                 for coords in (upper, lower) for rank in range(SIZE))
    for table, (arm, advances) in laws.items():
        assert table == tuple(advances[pupils[arm]] for pupils in tags)
    assert len(laws) == 13105
    plants = 0
    for arm, frame, case in product(range(len(ARM)), FRAMES, range(12)):
        advance = tuple(rng.randint(1, 5) for _ in range(5))
        tagged, physical = synthetic_fixture(trial.PROSE[case % 8], arm, frame, advance, rng)
        weights = tuple(advance[pupils[arm]] for pupils in tags)
        assert weights in laws
        found = fast(tagged, weights)
        assert found == slow(physical, arm, advance) and found[FRAMES.index(frame)] == 0
        plants += 1
    return {"reduced_masks": 256, "physical_routes_checked": len(laws), "plants": plants}


def census(laws, tagged, physical, deadline):
    hist = [[Counter() for _ in range(3)] for _ in FRAMES]
    for index, (table, (arm, advances)) in enumerate(laws.items()):
        if index % 512 == 0 and time.process_time() >= deadline:
            raise RuntimeError(f"pupil clock CPU cap at {index}/{len(laws)} in the active packet")
        measures = [fast(body, table) for body in tagged]
        if physical:
            assert measures == [slow(body, arm, advances) for body in physical], (arm, index)
        for frame_rows, allowed in zip(hist, zip(*measures)):
            for budget, histogram in enumerate(frame_rows):
                histogram[sum(k <= budget for k in allowed)] += 1
    return {frame: {budget: {"clocks_with_two_bodies": sum(v for k, v in h.items() if k >= 2),
                             "most_bodies": max(h), "clocks_by_eligible_bodies": dict(sorted(h.items()))}
                    for budget, h in enumerate(frame_rows)} for frame, frame_rows in zip(FRAMES, hist)}


def main():
    start = time.perf_counter()
    cpu_start = time.process_time()
    laws = menu()
    checks = qualify(laws)
    eye, controls, ranks = support.load_inputs()
    assert tuple(ranks) == tuple(range(SIZE)) and all(glyph == rank for glyph, rank in ranks.items())
    raw, records = model.read_csv(model.CSV.read_bytes())
    shape, _ = replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    raw_frames = tuple(body[0] for body in raw)
    deadline = cpu_start + CPU_CAP
    eye_layouts = layouts(eye, shape, raw_frames, native=True, both_routes=True)
    observed = census(laws, *eye_layouts, deadline)
    null_tables = {}
    for arm, cohort in controls.items():
        reports = []
        for index, packet in enumerate(cohort):
            control_layouts = layouts(packet, shape, raw_frames, both_routes=index in (0, len(cohort) - 1))
            reports.append(census(laws, *control_layouts, deadline))
            if (index + 1) % 13 == 0:
                print(f"{arm} {index + 1}/{len(cohort)} complete", flush=True)
        null_tables[arm] = reports
    result = {"regenerate": "python3 -B -m scripts.work.W337.pupil_clocks", "seed": SEED,
              "declarations": len(ARM) * 5**5, "unique_clocks": len(laws), "checks": checks,
              "cpu_cap_seconds": CPU_CAP, "eye": observed, "control_tables": null_tables,
              "wall_seconds": time.perf_counter() - start, "cpu_seconds": time.process_time() - cpu_start}
    trial.dump(model.RESULTS / "pupil_clocks.json", result)
    print(json.dumps({"eye": observed, "seconds": result["wall_seconds"]}), flush=True)


if __name__ == "__main__":
    main()
