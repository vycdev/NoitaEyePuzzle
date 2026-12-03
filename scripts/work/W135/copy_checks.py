"""Check exact-copy implications of the fixed gear without recovering text."""

import json
import random
import time
from collections import defaultdict
from itertools import combinations, product

import replay
from trial import (
    ATLAS, CSV, GEAR, JSON, NOTE, RESULTS, SEED, SHORT, WIDTH,
    atlas_rows, load_eyes, pin, utc, write_json,
)

PHASES = len(GEAR)
STATES = tuple(product(range(PHASES), repeat=2))
DIRECTIONS = ("forward", "reverse")
ROLES = ("printed", "swapped")
ARMS = ((1,), (1, 2))
GEARS = {"forward": GEAR, "reverse": GEAR[::-1]}
ALL_STATES = (1 << len(STATES)) - 1


def local_transitions(gear, allowed):
    transitions = defaultdict(list)
    for a, b in STATES:
        for advance in allowed:
            increment = sum(gear[(b + j) % PHASES] - gear[(a + j) % PHASES] for j in range(advance))
            transitions[increment % WIDTH].append(
                ((a, b), ((a + advance) % PHASES, (b + advance) % PHASES))
            )
    return transitions


def forward_states(cross_steps, transitions):
    states = set(STATES)
    for delta in cross_steps:
        states = {b for a, b in transitions.get(delta, ()) if a in states}
        if not states:
            break
    return states


def backward_states(cross_steps, direction, allowed):
    states = set(STATES)
    gear = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
    if direction == "reverse":
        gear = gear[::-1]
    for delta in reversed(cross_steps):
        predecessors = set()
        for exit_a, exit_b in states:
            for hop in allowed:
                # Python negative indices implement the one/two-slot reverse moves.
                a = sum(gear[exit_a - offset] for offset in range(1, hop + 1))
                b = sum(gear[exit_b - offset] for offset in range(1, hop + 1))
                if (b - a) % WIDTH == delta:
                    predecessors.add(((exit_a - hop) % PHASES, (exit_b - hop) % PHASES))
        states = predecessors
        if not states:
            break
    return states


def shortest_failure(steps, transitions):
    for length in range(1, len(steps) + 1):
        for start in range(len(steps) - length + 1):
            if not forward_states(steps[start:start + length], transitions):
                return start, length
    return None


def copy_steps(left, right, wheel):
    diff = [(wheel.index(b) - wheel.index(a)) % WIDTH for a, b in zip(left, right)]
    return [(b - a) % WIDTH for a, b in zip(diff, diff[1:])]


def plant_copy(source, gear, phase, displacement, hops, wheel):
    glyphs = []
    for rank, hop in zip(source, hops + [0]):
        glyphs.append(wheel[(rank + displacement) % WIDTH])
        for _ in range(hop):
            displacement += gear[phase]
            phase = (phase + 1) % PHASES
    assert len(glyphs) == len(source)
    return glyphs


def brute_steps(cross_steps, gear, allowed):
    """Directly enumerate the intermediate wheel displacements of short traces."""
    starts = set()
    ends = set()
    for a, b in STATES:
        for hops in product(allowed, repeat=len(cross_steps)):
            total = sum(hops)
            path_a = [gear[(a + k) % PHASES] for k in range(total)]
            path_b = [gear[(b + k) % PHASES] for k in range(total)]
            start = 0
            for delta, size in zip(cross_steps, hops):
                stop = start + size
                if (sum(path_b[start:stop]) - sum(path_a[start:stop])) % WIDTH != delta:
                    break
                start = stop
            else:
                starts.add((a, b))
                ends.add(((a + total) % PHASES, (b + total) % PHASES))
    return starts, ends


def local_controls():
    rng = random.Random(SEED)
    counts = defaultdict(int)
    for role, direction in product(ROLES, DIRECTIONS):
        _, wheel = replay.wheels(("frame", role, direction), list(range(WIDTH)))
        gear = GEARS[direction]
        strict, relaxed = [local_transitions(gear, arm) for arm in ARMS]
        for a, b in STATES:
            source = rng.choices(range(WIDTH), k=34)
            advance = [1] * (len(source) - 1) if (a + b) % 2 == 0 else [
                2 if (i + a + 2 * b) % 5 == 0 else 1 for i in range(len(source) - 1)
            ]
            left = plant_copy(source, gear, a, 11, advance, wheel)
            right = plant_copy(source, gear, b, 39, advance, wheel)
            deltas = copy_steps(left, right, wheel)
            terminal = ((a + sum(advance)) % PHASES, (b + sum(advance)) % PHASES)
            assert terminal in forward_states(deltas, relaxed)
            assert (a, b) in backward_states(deltas, direction, ARMS[1])
            if 2 not in advance:
                assert terminal in forward_states(deltas, strict)
            elif not forward_states(deltas, strict):
                counts["interrupted_plants_rejected_by_one_step"] += 1
            counts["supplied_copies"] += 1
            counts["interrupted_plants" if 2 in advance else "one_step_plants"] += 1
        # A change in the chart gap of 41 is larger than any legal difference.
        bad = copy_steps(wheel[:2], [wheel[0], wheel[42]], wheel)
        assert bad == [41] and not forward_states(bad, relaxed)
        assert not backward_states(bad, direction, ARMS[1])
        counts["out_of_range_mutants"] += 1
    for direction, allowed in product(DIRECTIONS, ARMS):
        gear = GEARS[direction]
        transitions = local_transitions(gear, allowed)
        for case in range(24):
            n = 1 + (case % 6)
            a, b = rng.choice(STATES)
            hops = rng.choices(allowed, k=n)
            left = plant_copy([0] * (n + 1), gear, a, 0, hops, list(range(WIDTH)))
            right = plant_copy([0] * (n + 1), gear, b, 0, hops, list(range(WIDTH)))
            steps = copy_steps(left, right, list(range(WIDTH)))
            if case % 2:
                steps[rng.randrange(n)] = rng.randrange(WIDTH)
            starts, ends = brute_steps(steps, gear, allowed)
            assert forward_states(steps, transitions) == ends
            assert backward_states(steps, direction, allowed) == starts
            counts["short_brute_traces"] += 1
    return dict(counts)


def local_checks(rows, physical, book, glyphs):
    output = []
    for role, direction, allowed in product(ROLES, DIRECTIONS, ARMS):
        _, wheel = replay.wheels(("frame", role, direction), glyphs)
        transitions = local_transitions(GEARS[direction], allowed)
        for name, a, left, b, right, length in book:
            la, lb = rows[a][left + 1:left + 1 + length], rows[b][right + 1:right + 1 + length]
            steps = copy_steps(la, lb, wheel)
            independently = [
                (wheel.index(physical[b][right + 2 + i]) - wheel.index(physical[b][right + 1 + i])
                 - wheel.index(physical[a][left + 2 + i]) + wheel.index(physical[a][left + 1 + i])) % WIDTH
                for i in range(length - 1)
            ]
            assert steps == independently
            terminal = forward_states(steps, transitions)
            assert bool(terminal) == bool(backward_states(independently, direction, allowed))
            failure = shortest_failure(steps, transitions)
            witness = None
            if failure is not None:
                offset, size = failure
                # Check all shorter spans and all earlier ties by backward recursion.
                for shorter in range(1, size + 1):
                    starts = len(steps) - shorter + 1 if shorter < size else offset
                    assert all(backward_states(independently[k:k + shorter], direction, allowed)
                               for k in range(starts))
                assert not backward_states(independently[offset:offset + size], direction, allowed)
                witness = {
                    "offset": offset, "cells": size + 1,
                    "a_cells": [left + offset, left + offset + size + 1],
                    "b_cells": [right + offset, right + offset + size + 1],
                    "a_glyphs": la[offset:offset + size + 1], "b_glyphs": lb[offset:offset + size + 1],
                    "required_cross_steps": steps[offset:offset + size],
                }
            output.append({
                "id": name, "roles": role, "direction": direction, "allowed_advances": allowed,
                "terminal_state_count": len(terminal), "minimal_failure": witness,
            })
    return output


def repeated_arrows(left, right):
    latest = {}
    repeats = []
    for index, edge in enumerate(zip(left, right)):
        if edge in latest:
            repeats.append((latest[edge], index, *edge))
        latest[edge] = index
    return repeats


def window_mask(repeats, left, right, gear):
    # Each bit represents a pair of phases at body cell 0.
    prefix = []
    for phase in range(PHASES):
        row = [0]
        for position in range(140):
            row.append(row[-1] + gear[(phase + position) % PHASES])
        prefix.append(row)
    support = ALL_STATES
    for i, j, _, _ in repeats:
        a = [row[left + j] - row[left + i] for row in prefix]
        b = [row[right + j] - row[right + i] for row in prefix]
        mask = sum(1 << k for k, (p, q) in enumerate(STATES) if (a[p] - b[q]) % WIDTH == 0)
        support &= mask
    return support


def independent_window(physical_a, physical_b, left, right, length, direction):
    repeats = []
    for offset in range(length):
        for previous in range(offset - 1, -1, -1):
            a, b = physical_a[left + offset + 1], physical_b[right + offset + 1]
            if a == physical_a[left + previous + 1] and b == physical_b[right + previous + 1]:
                repeats.append((previous, offset, a, b))
                break
    pairs = set()
    for phase_a, phase_b in STATES:
        for i, j, _, _ in repeats:
            advance_a = (replay.shift_at(left + j, phase_a, direction)
                         - replay.shift_at(left + i, phase_a, direction)) % WIDTH
            advance_b = (replay.shift_at(right + j, phase_b, direction)
                         - replay.shift_at(right + i, phase_b, direction)) % WIDTH
            if advance_a != advance_b:
                break
        else:
            pairs.add((phase_a, phase_b))
    return repeats, pairs


def phase_bit(a, b):
    return 1 << (a * PHASES + b)


def phase_controls():
    outcomes = {}
    width = 32
    # An alternating two-label window forces repeated arrow checks at every lag-2.
    a_values = [i % 2 for i in range(width)]
    b_values = [i + 11 for i in a_values]
    for direction, gear in GEARS.items():
        masks = []
        explicit = []
        for left, right in ((10, 17), (55, 62), (55, 58)):
            repeats = repeated_arrows(a_values, b_values)
            physical_a = [124] * (left + 1) + a_values
            physical_b = [124] * (right + 1) + b_values
            mask = window_mask(repeats, left, right, gear)
            original, check = independent_window(physical_a, physical_b, left, right, width, direction)
            assert original == repeats and mask == sum(phase_bit(a, b) for a, b in check)
            # Generate both glyph windows from one source with equal local phases.
            phase_a, phase_b = 13, (13 + left - right) % PHASES
            shift_a = [replay.shift_at(left + i, phase_a, direction) for i in range(width)]
            shift_b = [replay.shift_at(right + i, phase_b, direction) for i in range(width)]
            original_ranks = [(glyph - shift) % WIDTH for glyph, shift in zip(a_values, shift_a)]
            relative = (11 + shift_a[0] - shift_b[0]) % WIDTH
            assert [(rank + shift + relative) % WIDTH for rank, shift in zip(original_ranks, shift_b)] == b_values
            assert mask & phase_bit(phase_a, phase_b)
            masks.append(mask)
            explicit.append(check)
        assert masks[0] & masks[1] and not masks[0] & masks[2]
        assert explicit[0] & explicit[1] and not explicit[0] & explicit[2]
        outcomes[direction] = {
            "independent_support_sizes": list(map(len, explicit)),
            "coherent_intersection": len(explicit[0] & explicit[1]),
            "incoherent_intersection": len(explicit[0] & explicit[2]),
        }
    return outcomes


def mask_intersection(masks):
    answer = ALL_STATES
    for mask in masks:
        answer &= mask
    return answer


def phase_checks(rows, physical, book):
    output, grouped = [], []
    for direction, gear in GEARS.items():
        memberships = defaultdict(list)
        for name, a, left, b, right, length in book:
            glyphs_a = rows[a][left + 1:left + 1 + length]
            glyphs_b = rows[b][right + 1:right + 1 + length]
            repeats = repeated_arrows(glyphs_a, glyphs_b)
            mask = window_mask(repeats, left, right, gear)
            rebuilt, check = independent_window(physical[a], physical[b], left, right, length, direction)
            assert repeats == rebuilt and mask == sum(phase_bit(p, q) for p, q in check)
            frame = (rows[a][0] % PHASES, rows[b][0] % PHASES)
            output.append({
                "id": name, "direction": direction, "bodies": [SHORT[a], SHORT[b]],
                "repeated_arrows": [list(r) for r in repeats], "arbitrary_phase_pairs": len(check),
                "frame_phases_pass": frame in check, "zero_phases_pass": (0, 0) in check,
            })
            memberships[a, b].append((name, mask, check))
        for (a, b), lines in memberships.items():
            lines.sort()
            whole = mask_intersection(line[1] for line in lines)
            shortest = None
            for size in range(1, len(lines) + 1):
                for subset in combinations(lines, size):
                    fast = mask_intersection(line[1] for line in subset)
                    direct = set.intersection(*(line[2] for line in subset))
                    assert fast == sum(phase_bit(p, q) for p, q in direct)
                    if not fast and shortest is None:
                        shortest = [line[0] for line in subset]
            grouped.append({
                "direction": direction, "bodies": [SHORT[a], SHORT[b]], "ids": [line[0] for line in lines],
                "arbitrary_phase_pairs": bin(whole).count("1"), "shortest_inconsistent_registrations": shortest,
            })
    return output, grouped


if __name__ == "__main__":
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up protocols\n", 1)[1].split(b"\n## Results\n", 1)[0].strip()
    local_plants = local_controls()
    phase_plants = phase_controls()
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    eyes, panels, glyphs = load_eyes(csv_bytes, json_bytes)
    physical = [replay.extract_geometry(replay.rendered_rows(panel)) for panel in panels]
    book = atlas_rows(atlas_bytes.decode())
    local = local_checks(eyes, physical, book, glyphs)
    individual, simultaneous = phase_checks(eyes, physical, book)
    output = {
        "command": "python3 -B scripts/work/W135/copy_checks.py",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "protocol": pin(protocol), "local_plants": local_plants, "phase_plants": phase_plants,
        "local_checks": local, "repeat_arrow_checks": individual, "shared_phase_checks": simultaneous,
    }
    print(json.dumps(write_json(RESULTS / "copy_checks.json", output), indent=2))
