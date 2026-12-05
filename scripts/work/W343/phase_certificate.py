"""Reject crib pairs that cannot share permutation cycles and a phase difference."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import gcd, lcm
from pathlib import Path
from random import Random
from time import perf_counter

import advances
import replay
import run
import screen
import transport


PLANT_SEED = 343226611
TOY_SEED = 343226612
TARGETS = ((6, 8, "bare/frame"), (6, 8, "bare/seam-1"))


def affine_components(left, right):
    graph = defaultdict(list)
    for side, rows in enumerate((left, right)):
        for t, g, c in ((row.cell, row.glyph, row.letter) for row in rows):
            raw, named = (0, g), (1, c)
            graph[raw].append((named, t, side))
            graph[named].append((raw, -t, -side))
    remaining = set(graph)
    while remaining:
        base = min(remaining)
        offsets, loops, stack = {base: (0, 0)}, [], [base]
        while stack:
            x = stack.pop()
            u, v = offsets[x]
            for y, t, side in graph[x]:
                proposal = (u + t, v + side)
                if y in offsets:
                    a, b = offsets[y]
                    if (a, b) != proposal:
                        loops.append((proposal[0] - a, proposal[1] - b))
                else:
                    offsets[y] = proposal
                    stack.append(y)
        remaining.difference_update(offsets)
        yield offsets, loops


def options_from_names(left, right, degree):
    result = {}
    for offsets, loops in affine_components(left, right):
        names = {c: pair for (kind, c), pair in offsets.items() if kind == 1}
        glyphs = {g: pair for (kind, g), pair in offsets.items() if kind == 0}
        choices = {}
        for p in range(max(len(glyphs), len(names)), degree + 1):
            for d in range(p):
                if any((u + v * d) % p for u, v in loops):
                    continue
                raw = frozenset((u + d * v) % p for u, v in glyphs.values())
                chart = frozenset((u + d * v) % p for u, v in names.values())
                if (len(raw), len(chart)) == (len(glyphs), len(names)):
                    choices[p, d] = (raw, chart)
        result[tuple(sorted(glyphs))] = choices
    return result


def options_from_raw_labels(left, right, degree):
    equations = defaultdict(list)
    graph = defaultdict(list)
    for side, rows in enumerate((left, right)):
        for row in rows:
            g, c, t = row.glyph, row.letter, row.cell
            if equations[c]:
                previous, t0, i = equations[c][0]
                graph[g].append((previous, t - t0, side - i))
                graph[previous].append((g, t0 - t, i - side))
            else:
                graph[g]
            equations[c].append((g, t, side))
    # Solve consistency of the paired differences without the chart vertices.
    end = {}
    remaining = set(graph)
    while remaining:
        first = min(remaining)
        # One traversal at d=0 identifies the component and the ordinary offsets.
        grouped = {g: u for g, u in traverse_affine(graph, first).items()}
        component = tuple(sorted(grouped))
        active = {c: places for c, places in equations.items() if places[0][0] in grouped}
        assert all(g in grouped for places in active.values() for g, _, _ in places)
        remaining.difference_update(component)
        options = {}
        for p in range(1, degree + 1):
            for d in range(p):
                finite = {g: (a + b * d) % p for g, (a, b) in grouped.items()}
                if len(set(finite.values())) != len(finite):
                    continue
                coordinates = [{(finite[g] + t + i * d) % p for g, t, i in items}
                               for items in active.values()]
                if any(len(classes) != 1 for classes in coordinates):
                    continue
                assigned = {next(iter(items)) for items in coordinates}
                if len(assigned) == len(coordinates):
                    options[p, d] = (frozenset(finite.values()), frozenset(assigned))
        end[component] = options
    return end


def traverse_affine(graph, first):
    offsets = {first: (0, 0)}
    queue = [first]
    for g in queue:
        for h, dx, dy in graph[g]:
            if h not in offsets:
                a, b = offsets[g]
                offsets[h] = (a + dx, b + dy)
                queue.append(h)
    return offsets


def phase_domains(options):
    buckets = defaultdict(set)
    for p, d in options:
        buckets[p].add(d)
    return buckets


def crt_pair(left, right):
    x, y = phase_domains(left), phase_domains(right)
    direct = any({a % gcd(p, q) for a in ds} & {b % gcd(p, q) for b in es}
                 for p, ds in x.items() for q, es in y.items())
    alternate = any(
        any((a - b) % gcd(p, q) == 0 for a in ds for b in es)
        for p, ds in x.items() for q, es in y.items()
    )
    assert direct == alternate
    return direct


def rotate_bits(code, shift, length):
    window = (1 << length) - 1
    return ((code << shift) | (code >> (length - shift))) & window


def same_cycle(left, right):
    common = left.keys() & right.keys()
    for p, d in sorted(common):
        x, u = left[p, d]
        y, v = right[p, d]
        if len(x) + len(y) > p or len(u) + len(v) > p:
            continue
        direct = any(
            x.isdisjoint((z + shift) % p for z in y) and u.isdisjoint((z + shift) % p for z in v)
            for shift in range(p)
        )
        xx, yy, uu, vv = (sum(1 << z for z in s) for s in (x, y, u, v))
        replayed = any(not (xx & rotate_bits(yy, shift, p) or uu & rotate_bits(vv, shift, p))
                       for shift in range(p))
        assert direct == replayed
        if direct:
            return True
    return False


def certify(left, right, degree):
    choices = options_from_names(left, right, degree)
    assert choices == options_from_raw_labels(left, right, degree)
    summary = [
        {"raw_glyphs": list(glyphs), "periods_with_residues": {
            p: len(states) for p, states in sorted(phase_domains(options).items())
        }, "option_count": len(options)}
        for glyphs, options in choices.items()
    ]
    if any(not opts for opts in choices.values()):
        return "empty-period-or-phase-domain", summary, None
    ids = list(choices)
    cannot_share = set()
    for x, y in combinations(range(len(ids)), 2):
        a, b = (choices[ids[n]] for n in (x, y))
        if not crt_pair(a, b):
            return "incompatible-phase-residues", summary, (x, y)
        if not same_cycle(a, b):
            cannot_share.add((x, y))
    weights = [min(p for p, _ in choices[key]) for key in ids]
    candidates = [
        (sum(weights[n] for n in subset), subset)
        for width in range(1, len(ids) + 1) for subset in combinations(range(len(ids)), width)
        if all(edge in cannot_share for edge in combinations(subset, 2))
    ]
    best, largest = max(candidates)
    if best > degree:
        return "separate-cycle-resource-bound", summary, {"minimum_slots": best, "components": largest}
    return "UNKNOWN", summary, {"separate_cycle_lower_bound": best}


def plant_controls(template, coordinates, shapes):
    rng = Random(PLANT_SEED)
    profiles = ((83,), (41, 42), (1, 2, 3, 7, 11, 13, 17, 29))
    controls = []
    for k in range(24):
        left, right, geometry = TARGETS[k % 2]
        partition = profiles[k % len(profiles)]
        perm = transport.build_permutation(partition, rng)
        orbits = transport.glyph_orbits(perm)
        period = lcm(*partition)
        letters = sorted(set(advances.PREAMBLE))
        chart = dict(zip(letters, rng.sample(range(screen.SIZE), len(letters))))
        points = []
        for n in (left, right):
            panel = template[n]
            fields = advances.geometry(panel)[geometry]
            phase = rng.randrange(period)
            glyphs = run.filler(rng, tuple(range(screen.SIZE)), len(panel), {1: 66})
            for _, start, text in fields:
                for t, letter in enumerate(text, start):
                    cycle = orbits[chart[letter]]
                    glyphs[t+1] = cycle[(-t-phase) % len(cycle)]
            values = replay.reconstitute(panel, glyphs, coordinates[n], shapes[n])
            rows = advances.points(values, n, fields)
            assert all(transport.walk(perm, r.glyph, (r.cell + phase) % len(orbits[r.glyph])) == chart[r.letter]
                       for r in rows)
            points.append(rows)
        state, _, _ = certify(*points, screen.SIZE)
        assert state == "UNKNOWN"
        controls.append({"geometry": geometry, "cycle_partition": partition, "result": state})
    return controls


def tiny_tests():
    rng = Random(TOY_SEED)
    cases = Counter()
    for k in range(192):
        degree = k % 4 + 2
        n = rng.randrange(3, 8)
        text = rng.choices("ABCDE"[:degree], k=n)
        clocks = [sorted(rng.sample(range(1, 11), n)), sorted(rng.sample(range(1, 11), n))]
        if k % 8 < 4:
            split = (degree,) if (k // 8) % 2 == 0 else (1, degree - 1)
            p = transport.build_permutation(split, rng)
            orbits = transport.glyph_orbits(p)
            chart = dict(zip(sorted(set(text)), rng.sample(range(degree), len(set(text)))))
            phases = [rng.randrange(lcm(*split)) for _ in range(2)]
            glyphs = [[orbits[chart[c]][(-t - phases[side]) % len(orbits[chart[c]])] for t, c in zip(times, text)]
                      for side, times in enumerate(clocks)]
        else:
            glyphs = [rng.choices(range(degree), k=n) for _ in range(2)]
        left, right = [
            tuple(screen.Evidence(side, t, "preamble", c, g, g) for t, c, g in zip(times, text, raw))
            for side, (times, raw) in enumerate(zip(clocks, glyphs))
        ]
        horizon = lcm(*range(1, degree + 1))
        exact = any(transport.tiny_exact(left, right, degree, p, horizon)[1] for p in permutations(range(degree)))
        if k % 8 < 4:
            assert exact
        old_bound = (
            all(transport.local_check(r, degree)[1] for r in (left, right))
            and transport.relative_power_check(left, right, degree)[1]
        )
        state, _, _ = certify(left, right, degree)
        new_bound = state == "UNKNOWN"
        assert not exact or old_bound and new_bound
        cases[(exact, old_bound, state)] += 1
    return [
        {"exists": exact, "prior_admissible": prior, "result": state, "cases": n}
        for (exact, prior, state), n in sorted(cases.items())
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 6 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 6 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    controls = plant_controls(packet, coordinates, shapes)
    toys = tiny_tests()
    eyes = []
    for left, right, name in TARGETS:
        positions = [advances.geometry(packet[n])[name] for n in (left, right)]
        a, b = [advances.points(packet[n], n, x) for n, x in zip((left, right), positions)]
        assert (a, b) == tuple(advances.points(physical[n], n, x) for n, x in zip((left, right), positions))
        assert all(transport.local_check(rows, screen.SIZE)[1] for rows in (a, b))
        assert transport.relative_power_check(a, b, screen.SIZE)[1]
        fate, grouping, proof = certify(a, b, screen.SIZE)
        eyes.append({
            "panels": [screen.SHORT_NAMES[left], screen.SHORT_NAMES[right]],
            "geometry": name, "starts": [r[0].cell for r in (a, b)],
            "result": fate, "components": grouping, "certificate": proof,
        })
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "plant_seed": PLANT_SEED, "toy_seed": TOY_SEED,
        "controls": controls, "toy_results": toys, "eye": eyes,
    }
    run.write_receipt("phase_certificate.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "controls"}))


if __name__ == "__main__":
    main()
