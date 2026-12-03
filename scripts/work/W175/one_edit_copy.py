"""Look for a one-site exception to the weighted P09/P10 copy contradiction."""

from collections import defaultdict
from itertools import product
import json
import random
import time

import screen
import source
from copy_constraints import pairwise
from interrupted import remaining_phases
from interrupted_copy import phase_weights, propagate
from wheel_cycles import numerical, symbolic

CPU_CAP = 360
NODE_CAP = 6000
SEED = screen.SEED + 900
GROUP = ("P09", "P10")
CHANGES = (0, -1, 1)


def profiles(schedule, width, length, omission, separation, change):
    size = len(schedule)
    wrap, new_separation = divmod(separation + change, size)
    before = phase_weights(schedule, separation, width)
    after = [(w + wrap * sum(schedule)) % width for w in phase_weights(schedule, new_separation, width)]
    return [before if cell <= omission else after for cell in range(length)]


def phase_test(arrows, schedule, width, omit, separation, change, deadline):
    size = len(schedule)
    weights = profiles(schedule, width, len(arrows), omit, separation, change)
    full = (1 << size) - 1
    graph = defaultdict(set)
    relations = {}
    for i, (a, b) in enumerate(arrows):
        for j in range(i + 1, len(arrows)):
            c, d = arrows[j]
            retained = i != omit and j != omit
            equal = retained and ((a, b) == (c, d) or (a == b and c == d))
            unequal = retained and not equal and (a == c or b == d or (a == b) != (c == d))
            adjacent = j == i + 1
            if not (equal or unequal or adjacent):
                continue
            hops = (1,) if i == omit and change == 1 else (2,) if i == omit and change == -1 else (1, 2)
            forward, backward = [], [0] * size
            for p in range(size):
                choices = {(p + hop) % size for hop in hops} if adjacent else range(size)
                allowed = 0
                for q in choices:
                    aligned = weights[i][p] == weights[j][q]
                    if (equal and not aligned) or (unequal and aligned):
                        continue
                    allowed |= 1 << q
                    backward[q] |= 1 << p
                forward.append(allowed)
            relations[i, j], relations[j, i] = forward, backward
            graph[i].add(j)
            graph[j].add(i)
    possible = [full] * len(arrows)
    if not propagate(possible, relations, graph, relations):
        return "exhausted", 0, None

    agenda = [possible]
    nodes = 0
    while agenda:
        if nodes >= NODE_CAP or time.process_time() >= deadline:
            return "capped", nodes, None
        nodes += 1
        possible = agenda.pop()
        options = [tuple(remaining_phases(mask)) for mask in possible]
        partial = []
        for i, ((a, b), phases) in enumerate(zip(arrows, options)):
            if i == omit:
                continue
            values = {weights[i][p] for p in phases}
            if len(values) == 1:
                partial.append((a, b, values.pop()))
        if not pairwise(partial, width, symbolic(partial, width)[1]):
            continue
        open_cells = [i for i, phases in enumerate(options) if len(phases) > 1]
        if not open_cells:
            return "admitted", nodes, tuple(phases[0] for phases in options)
        branch = min(open_cells, key=lambda x: (len(options[x]), -len(graph[x]), x))
        for p in reversed(options[branch]):
            candidate = possible.copy()
            candidate[branch] = 1 << p
            if propagate(candidate, [(i, branch) for i in sorted(graph[branch])], graph, relations):
                agenda.append(candidate)
    return "exhausted", nodes, None


def explicit_replay(arrows, schedule, width, omit, separation, change, path, physically=None):
    a_clock, b_clock = path[0], (path[0] + separation) % len(schedule)
    if physically is not None:
        notch_a = screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[a_clock])
        notch_b = screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[b_clock])

    def distance(label, stop, visits):
        if physically is None:
            return sum(schedule[(stop + i) % len(schedule)] for i in range(visits))
        wheel = notch_a if label == "a" else notch_b
        return sum(physically[p - 1] for _ in range(visits) for p in next(wheel)[0])

    delta = 0
    edges = []
    for i, (a, b) in enumerate(arrows):
        assert a_clock == path[i]
        if i != omit:
            edges.append((a, b, delta))
        if i + 1 == len(path):
            break
        hop_a = (path[i + 1] - a_clock) % len(schedule)
        hop_b = hop_a + (change if i == omit else 0)
        assert hop_a in (1, 2) and hop_b in (1, 2)
        delta += distance("b", b_clock, hop_b) - distance("a", a_clock, hop_a)
        a_clock = (a_clock + hop_a) % len(schedule)
        b_clock = (b_clock + hop_b) % len(schedule)
    injective = numerical(edges, width)[1]
    return bool(pairwise(edges, width, injective, verify=True))


def plant(schedule, width, length, omit, separation, change, rng):
    phase_a = rng.randrange(len(schedule))
    phase_b = (phase_a + separation) % len(schedule)
    chart = rng.sample(range(width), width)
    angle_a, angle_b = rng.randrange(width), rng.randrange(width)
    path, arrows = [], []
    for i in range(length):
        letter = rng.randrange(width)
        letter_right = (letter + 1) % width if i == omit else letter
        arrows.append((chart[(letter + angle_a) % width], chart[(letter_right + angle_b) % width]))
        path.append(phase_a)
        hop_a = 1 if i == omit and change == 1 else 2 if i == omit and change == -1 else rng.choice((1, 2))
        hop_b = hop_a + (change if i == omit else 0)
        for _ in range(hop_a):
            angle_a += schedule[phase_a]
            phase_a = (phase_a + 1) % len(schedule)
        for _ in range(hop_b):
            angle_b += schedule[phase_b]
            phase_b = (phase_b + 1) % len(schedule)
    return arrows, path


def brute(arrows, schedule, width, omit, separation, change):
    hops = [(1,) if i == omit and change == 1 else (2,) if i == omit and change == -1 else (1, 2)
            for i in range(len(arrows) - 1)]
    for start in range(len(schedule)):
        for advances in product(*hops):
            path = [start]
            for hop in advances:
                path.append((path[-1] + hop) % len(schedule))
            if explicit_replay(arrows, schedule, width, omit, separation, change, path):
                return True
    return False


def controls(schedule, weights, deadline):
    rng = random.Random(SEED)
    admitted = 0
    for i in range(64):
        tiny = rng.choices(range(1, 6), k=5)
        length = 3 + i % 5
        omit, separation, change = rng.randrange(length - 1), rng.randrange(len(tiny)), CHANGES[i % 3]
        arrows, planted = plant(tiny, 7, length, omit, separation, change, rng)
        assert explicit_replay(arrows, tiny, 7, omit, separation, change, planted)
        if i % 2:
            index = (omit + 1) % length
            a, b = arrows[index]
            arrows[index] = (a, (b + 1) % 7)
        expected = brute(arrows, tiny, 7, omit, separation, change)
        state, _, path = phase_test(arrows, tiny, 7, omit, separation, change, deadline)
        assert state != "capped" and (state == "admitted") == expected
        if path is not None:
            assert explicit_replay(arrows, tiny, 7, omit, separation, change, path)
        admitted += expected
    for i in range(16):
        omit, separation, change = rng.randrange(39), rng.randrange(len(schedule)), CHANGES[i % 3]
        arrows, path = plant(schedule, screen.WIDTH, 40, omit, separation, change, rng)
        assert explicit_replay(arrows, schedule, screen.WIDTH, omit, separation, change, path, weights)
    return {"tiny_exhaustive": 64, "tiny_admitted": admitted, "full_physical_path_checks": 16}


def search(arrows, schedule, weights, deadline):
    tested, capped, expanded, witness = 0, 0, 0, None
    for omit in range(len(arrows)):
        for separation in range(len(schedule)):
            changes = CHANGES if omit < len(arrows) - 1 else CHANGES[:1]
            for change in changes:
                if time.process_time() >= deadline:
                    return tested, capped, expanded, None
                status, nodes, path = phase_test(arrows, schedule, screen.WIDTH, omit, separation, change, deadline)
                tested += 1
                expanded += nodes
                capped += status == "capped"
                if status == "admitted":
                    assert explicit_replay(arrows, schedule, screen.WIDTH, omit, separation, change, path, weights)
                    witness = {"omission_offset": omit, "unsynchronized": change != 0}
                    return tested, capped, expanded, witness
    return tested, capped, expanded, witness


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CPU_CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 12 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    closure = json.loads((screen.RESULTS / "historical_closure.json").read_bytes())
    assert closure["qualifies"]
    schedule = closure["candidates"][0]["schedule"]
    weights = source.fine_weights(schedule)
    check = controls(schedule, weights, deadline)
    raw, panels, _, book, inputs = screen.read_inputs()
    physical = [screen.extract_geometry(screen.precedent.replay.rendered_rows(panel)) for panel in panels]
    cells = sorted({(a, left + i, b, right + i) for key, a, left, b, right, length in book
                    for i in range(length) if key in GROUP})
    assert len(cells) == 40
    assert all((a, i + 1, b, j + 1) == right for (a, i, b, j), right in zip(cells, cells[1:]))
    arrows = [(raw[a][i + 1], raw[b][j + 1]) for a, i, b, j in cells]
    assert arrows == [(physical[a][i + 1], physical[b][j + 1]) for a, i, b, j in cells]
    tested, capped, expanded, found = search(arrows, schedule, weights, deadline)
    if found is not None:
        a, i, b, j = cells[found["omission_offset"]]
        found |= {"omission_coords": [screen.PANELS[a], i, screen.PANELS[b], j],
                  "omission_glyphs": list(arrows[found["omission_offset"]])}
    result = {
        "command": "python3 -B scripts/work/W175/one_edit_copy.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "inputs": inputs, "controls": check,
        "menu_size": (3 * (len(arrows) - 1) + 1) * len(schedule), "class_node_cap": NODE_CAP,
        "total_cpu_cap": CPU_CAP, "classes_tested": tested, "classes_capped": capped,
        "nodes": expanded, "witness": found, "status": "compatibility" if found is not None else "UNKNOWN",
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "one_edit_copy.json", result)))


if __name__ == "__main__":
    run()
