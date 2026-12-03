"""Check registered copy implications of both W175 clocks without fitting a decoder."""

from collections import defaultdict
from itertools import combinations, product
import json
import random
import time

import screen
import source
from wheel_cycles import exact_small, numerical, symbolic

CAP = 420
SEED = screen.SEED + 300


def offsets(mask):
    while mask:
        found = mask & -mask
        yield found.bit_length() - 1
        mask ^= found


def component_shapes(edges, modulus, offset):
    """Derive only within-component relative coordinates."""
    adjacency = defaultdict(list)
    for a, b, delta in edges:
        adjacency[a].append((b, delta + offset))
        adjacency[b].append((a, -delta - offset))
    visited = set()
    shapes = []
    for root in adjacency:
        if root in visited:
            continue
        remaining = [root]
        relative = {root: 0}
        while remaining:
            label = remaining.pop()
            for neighbor, difference in adjacency[label]:
                value = (relative[label] + difference) % modulus
                if neighbor in relative:
                    assert relative[neighbor] == value
                else:
                    remaining.append(neighbor)
                    relative[neighbor] = value
        visited.update(relative)
        points = set(relative.values())
        assert len(points) == len(relative)
        shapes.append(points)
    return shapes


def pairwise(edges, modulus, allowed, verify=False):
    for offset in offsets(allowed):
        shapes = component_shapes(edges, modulus, offset)
        for a, b in combinations(shapes, 2):
            if len(a) * len(b) < modulus:
                continue
            possible = len({(x - y) % modulus for x in a for y in b}) < modulus
            if verify:
                replay = any(a.isdisjoint((y + d) % modulus for y in b) for d in range(modulus))
                assert possible == replay
            if not possible:
                allowed &= ~(1 << offset)
                break
    return allowed


def full_masks(edges, check, modulus):
    cycles, injective = symbolic(edges, modulus)
    assert (cycles, injective) == numerical(check, modulus)
    packing = pairwise(edges, modulus, injective, verify=True)
    assert packing == pairwise(check, modulus, injective, verify=True)
    return cycles, injective, packing


def samples(gap_schedule, tooth_schedule):
    rng = random.Random(SEED)
    admitted = 0
    strict_pair_rejections = 0
    sign_replays = 0
    charts_checked = 0
    for i in range(128):
        modulus = 5 if i % 2 == 0 else 7
        permutation = rng.sample(range(modulus), modulus)
        offset = rng.randrange(modulus)
        labels = [tuple(rng.choices(range(modulus), k=2)) for _ in range(1 + i % 14)]
        edges = [(a, b, (permutation[b] - permutation[a] - offset) % modulus) for a, b in labels]
        if i % 4 >= 2:
            a, b, value = edges[-1]
            edges[-1] = (a, b, (value + 1) % modulus)
        cycles, injective, packing = full_masks(edges, edges, modulus)
        exact = exact_small(edges, modulus)
        assert not exact & ~packing and not packing & ~injective and not injective & ~cycles
        if i % 4 < 2:
            assert exact & (1 << offset)
        if packing != injective:
            strict_pair_rejections += 1
        admitted += bool(exact)
        charts_checked += 120 if modulus == 5 else 5040
        negative = [(a, b, -d) for a, b, d in edges]
        inverse_offsets = sum(1 << ((-offset) % modulus) for offset in offsets(packing))
        assert pairwise(negative, modulus, symbolic(negative, modulus)[1], verify=True) == inverse_offsets
        sign_replays += 1

    collision = [(0, 0, 0), (0, 1, 0)]
    disjoint = [(0, 0, 0), (0, 1, 1), (0, 2, 2), (3, 4, 2)]
    assert full_masks(collision, collision, 5) == (1, 0, 0)
    assert full_masks(disjoint, disjoint, 5) == (1, 1, 0)
    assert exact_small(disjoint, 5) == 0

    physical_copy_replays = 0
    for schedule, weights in ((gap_schedule, None), (tooth_schedule, source.fine_weights(tooth_schedule))):
        for i in range(16):
            glyphs = rng.sample(screen.SYNTHETIC_GLYPHS, screen.WIDTH)
            frames = rng.sample(glyphs, 2)
            sign = 1 if i % 2 == 0 else -1
            timing = "after" if i % 4 < 2 else "before"
            setting = ("frame", sign, timing)
            starts = (rng.randrange(40, 50), rng.randrange(49, 61))
            copy = "".join(rng.choices(screen.BASE, k=34))
            texts = []
            for length, pos in zip(screen.LENGTHS, starts):
                pre = "".join(rng.choices(screen.BASE, k=pos))
                post = "".join(rng.choices(screen.BASE, k=length - pos - len(copy)))
                texts.append(pre + copy + post)
            raw = [screen.wheel_replay.encode(
                text, frame, setting, glyphs, screen.COMPONENTS, screen.SCREWS, weights, align_to="I"
            ) for frame, text in zip(frames, texts)]
            decoded, restored = screen.evaluate(raw, setting, glyphs, schedule, weights, align_to="I")
            assert [out.text for out in decoded] == texts and restored == raw
            _, display = screen.charts(glyphs)
            phase_a, phase_b = (frame % len(schedule) for frame in frames)
            correction = [0, 0]
            if timing == "before":
                correction = [schedule[phase_a], schedule[phase_b]]
                phase_a = (phase_a + 1) % len(schedule)
                phase_b = (phase_b + 1) % len(schedule)
            left = list(screen.displacements(len(texts[0]), phase_a, 1, "after", schedule))
            right = list(screen.displacements(len(texts[1]), phase_b, 1, "after", schedule))
            a0, b0 = starts
            relation = (sign * (display.index(frames[1]) - display.index(frames[0]))
                        + correction[1] - correction[0]) % screen.WIDTH
            edges = [(raw[0][a0 + i + 1], raw[1][b0 + i + 1], right[b0 + i] - left[a0 + i])
                     for i in range(len(copy))]
            assert full_masks(edges, edges, screen.WIDTH)[2] & (1 << relation)
            physical_copy_replays += 1
    return {"tiny_systems": 128, "tiny_permutations": charts_checked,
            "tiny_exact_admissions": admitted, "tiny_stronger_pair_cuts": strict_pair_rejections,
            "explicit_counterexamples": 2, "sign_checks": sign_replays,
            "physical_copy_plants": physical_copy_replays}


def comparison_rows(raw, physical, registrations):
    coordinates = {(a, left + i, b, right + i) for _, a, left, b, right, length in registrations
                   for i in range(length)}
    cells = []
    for a, i, b, j in sorted(coordinates):
        left, right = raw[a][i + 1], raw[b][j + 1]
        assert (left, right) == (physical[a][i + 1], physical[b][j + 1])
        cells.append((i, j, left, right))
    return cells


def paths(schedule, notch_weights):
    length = max(screen.LENGTHS)
    accumulated = [list(screen.displacements(length, p, 1, "after", schedule))
                   for p in range(len(schedule))]
    physical = [[r for _, r in screen.wheel_replay.trace(length, screw, 1, "after", screen.SCREWS,
                                                        notch_weights=notch_weights)]
                for screw in screen.SCREWS]
    assert accumulated == physical
    return accumulated, physical


def equations(cells, shifts):
    return [[(a, b, (right[j] - left[i]) % screen.WIDTH) for i, j, a, b in cells]
            for left, right in product(shifts, repeat=2)]


def counts(primary, physical, deadline):
    values = [0, 0, 0]
    phase_supports = [0, 0, 0]
    for edges, check in zip(primary, physical):
        if time.process_time() >= deadline:
            raise TimeoutError
        for i, mask in enumerate(full_masks(edges, check, screen.WIDTH)):
            values[i] += len(tuple(offsets(mask)))
            phase_supports[i] += bool(mask)
    return values, phase_supports


def admits(primary, physical, active, deadline, verify=False):
    for q, all_edges in enumerate(primary):
        if time.process_time() >= deadline:
            raise TimeoutError
        edges = [all_edges[i] for i in active]
        if verify:
            check = [physical[q][i] for i in active]
            allowed = full_masks(edges, check, screen.WIDTH)[2]
        else:
            allowed = pairwise(edges, screen.WIDTH, symbolic(edges, screen.WIDTH)[1])
        if allowed:
            return True
    return False


def shrink(primary, physical, deadline):
    use = list(range(len(primary[0])))
    for index in reversed(use.copy()):
        reduced = [i for i in use if i != index]
        if not admits(primary, physical, reduced, deadline):
            use = reduced
    assert not admits(primary, physical, use, deadline, verify=True)
    for removed in use:
        assert admits(primary, physical, [i for i in use if i != removed], deadline, verify=True)
    return use


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 5 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    source_path = screen.RESULTS / "historical_closure.json"
    qualified = json.loads(source_path.read_bytes())
    assert qualified["qualifies"]
    gap = screen.gaps(screen.SCREWS)
    tooth = qualified["candidates"][0]["schedule"]
    calibration = samples(gap, tooth)
    raw, panels, _, registrations, inputs = screen.read_inputs()
    physical = [screen.extract_geometry(screen.precedent.replay.rendered_rows(panel)) for panel in panels]
    grouped = defaultdict(list)
    for row in registrations:
        grouped[row[1], row[3]].append(row)
    batches = [[row] for row in registrations] + [group for group in grouped.values() if len(group) > 1]
    report = []
    for name, schedule, weights in (("notches", gap, None), ("teeth", tooth, source.fine_weights(tooth))):
        original, direct = paths(schedule, weights)
        for group in batches:
            cells = comparison_rows(raw, physical, group)
            _, a, _, b, _, _ = group[0]
            entry = {"schedule": name, "registrations": [row[0] for row in group],
                     "panels": [screen.PANELS[a], screen.PANELS[b]], "comparisons": len(cells),
                     "parameter_points": len(schedule) ** 2 * screen.WIDTH}
            primary, alternative = equations(cells, original), equations(cells, direct)
            try:
                entry["offset_counts"], entry["phase_pair_counts"] = counts(primary, alternative, deadline)
            except TimeoutError:
                entry["numbering_status"] = "UNKNOWN at cap"
            else:
                if not entry["offset_counts"][2]:
                    try:
                        certificate = shrink(primary, alternative, deadline)
                    except TimeoutError:
                        entry["reduction_status"] = "UNKNOWN at cap"
                    else:
                        entry["certificate"] = [cells[i] for i in certificate]
            report.append(entry)
    result = {
        "command": "python3 -B scripts/work/W175/copy_constraints.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "cpu_cap": CAP, "protocol": screen.precedent.pin(protocol), "inputs": inputs,
        "controls": calibration, "fit_attempts": 0, "rows": report,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "copy_constraints.json", result)))


if __name__ == "__main__":
    run()
