"""Order-free necessary conditions for fixed-permutation crib transport."""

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


PLANT_SEED = 343226604
TOY_SEED = 343226605


def components(graph):
    unseen = set(graph)
    while unseen:
        root = min(unseen)
        offsets = {root: 0}
        queue = [root]
        discrepancies = []
        for v in queue:
            for w, delta in graph[v]:
                proposed = offsets[v] + delta
                if w not in offsets:
                    offsets[w] = proposed
                    queue.append(w)
                elif proposed != offsets[w]:
                    discrepancies.append(proposed - offsets[w])
        unseen.difference_update(offsets)
        yield offsets, discrepancies


def periods(rows, degree):
    # Eliminate names by linking successive glyph occurrences of each letter.
    graph, previous = defaultdict(list), {}
    for row in rows:
        graph[row.glyph]
        prior = previous.get(row.letter)
        if prior is not None:
            delta = prior.cell - row.cell
            graph[prior.glyph].append((row.glyph, delta))
            graph[row.glyph].append((prior.glyph, -delta))
        previous[row.letter] = row
    state = {}
    for offsets, discrepancies in components(graph):
        chart_residues = [(row.letter, offsets[row.glyph] + row.cell) for row in rows
                          if row.glyph in offsets]
        admitted = []
        for p in range(1, degree + 1):
            if any(d % p for d in discrepancies):
                continue
            if len({a % p for a in offsets.values()}) != len(offsets):
                continue
            letters, slots = {}, {}
            for letter, signed in chart_residues:
                rank = signed % p
                if letters.setdefault(letter, rank) != rank or slots.setdefault(rank, letter) != letter:
                    break
            else:
                admitted.append(p)
        state[tuple(sorted(offsets))] = tuple(admitted)
    return state


def named_graph_replay(rows, degree):
    graph = defaultdict(list)
    for row in rows:
        glyph, letter = (0, row.glyph), (1, row.letter)
        graph[glyph].append((letter, row.cell))
        graph[letter].append((glyph, -row.cell))

    remaining = set(graph)
    outcome = {}
    while remaining:
        values = {min(remaining): 0}
        pending = list(values)
        discrepancy_gcd = 0
        while pending:
            u = pending.pop()
            for v, difference in graph[u]:
                target = values[u] + difference
                if v in values:
                    discrepancy_gcd = gcd(discrepancy_gcd, target - values[v])
                else:
                    values[v] = target
                    pending.append(v)
        raw = {value: values[kind, value] for kind, value in values if kind == 0}
        names = {value: values[kind, value] for kind, value in values if kind == 1}
        outcome[tuple(sorted(raw))] = tuple(
            p for p in range(1, degree + 1)
            if discrepancy_gcd % p == 0
            and len({x % p for x in raw.values()}) == len(raw)
            and len({x % p for x in names.values()}) == len(names)
        )
        remaining.difference_update(values)
    return outcome


def local_check(rows, degree):
    outcome = periods(rows, degree)
    assert outcome == named_graph_replay(rows, degree)
    return (
        all(degree in allowed for allowed in outcome.values()),
        all(allowed for allowed in outcome.values()),
        outcome,
    )


def pair_groups(left, right):
    assert [(a.field, a.letter) for a in left] == [(b.field, b.letter) for b in right]
    groups = defaultdict(list)
    for a, b in zip(left, right):
        groups[a.cell - b.cell].append((a, b))
    return groups


def relative_power_check(left, right, degree):
    groups = pair_groups(left, right)
    first_injection, first_cycle = None, None
    for difference, equations in groups.items():
        by_left, by_right = {}, {}
        injection = None
        for index, equation in enumerate(equations):
            a, b = equation
            forward = by_left.get(a.glyph)
            backward = by_right.get(b.glyph)
            contradictions = []
            if forward is not None and forward[1][1].glyph != b.glyph:
                contradictions.append(forward)
            if backward is not None and backward[1][0].glyph != a.glyph:
                contradictions.append(backward)
            if contradictions:
                injection = (min(contradictions)[1], equation)
                break
            by_left.setdefault(a.glyph, (index, equation))
            by_right.setdefault(b.glyph, (index, equation))
        pair_index = next(
            ((i, j) for j, (xa, xb) in enumerate(equations)
             for i, (ya, yb) in enumerate(equations[:j]) if (xa.glyph == ya.glyph) != (xb.glyph == yb.glyph)),
            None,
        )
        independently = None if pair_index is None else tuple(equations[j] for j in pair_index)
        assert injection == independently
        if injection is not None:
            if first_injection is None:
                first_injection = (difference, injection)
            continue
        if any(a.glyph != b.glyph for a, b in equations):
            successor = {glyph: pair[1].glyph for glyph, (_, pair) in by_left.items()}
            cycle = None
            # Detect a short cycle and retain every observed edge proving it.
            checked = set()
            for initial in successor:
                trail = {}
                p = initial
                while p in successor and p not in trail and p not in checked:
                    trail[p] = len(trail)
                    p = successor[p]
                if p in trail:
                    cycle_nodes = tuple(trail)[trail[p]:]
                    if len(cycle_nodes) < degree:
                        cycle = tuple(by_left[glyph][1] for glyph in cycle_nodes)
                        break
                checked.update(trail)
            short_return = any(
                start in traverse_returns(start, successor, degree - 1) for start in successor
            )
            assert (cycle is not None) == short_return
            if cycle is not None and first_cycle is None:
                first_cycle = (difference, cycle)
    return (first_injection is None and first_cycle is None, first_injection is None,
            first_injection, first_cycle)


def traverse_returns(start, successor, cap):
    for _ in range(cap):
        if start not in successor:
            return
        start = successor[start]
        yield start


def build_permutation(partition, rng):
    deck = rng.sample(range(sum(partition)), sum(partition))
    forward = [None] * len(deck)
    offset = 0
    for width in partition:
        one_cycle = deck[offset:offset + width]
        for x, y in zip(one_cycle, one_cycle[1:] + one_cycle[:1]):
            forward[x] = y
        offset += width
    return tuple(forward)


def powers(forward, length):
    origin = tuple(range(len(forward)))
    rows = [origin]
    for _ in range(length - 1):
        rows.append(tuple(forward[x] for x in rows[-1]))
    return rows


def glyph_orbits(forward):
    orbits = {}
    for root in range(len(forward)):
        cycle = [root]
        current = forward[root]
        while current != root:
            cycle.append(current)
            current = forward[current]
        orbits[root] = tuple(cycle)
    return orbits


def walk(forward, glyph, count):
    for _ in range(count):
        glyph = forward[glyph]
    return glyph


def supplied_controls(packet, coordinates, shapes, alphabet):
    rng = Random(PLANT_SEED)
    samples = []
    geometry_names = ("linked/immediate", "linked/seam-1", "bare/frame", "bare/seam-1")
    partitions = ((83,), (41, 42), (1, 2, 3, 7, 11, 13, 17, 29))
    for k in range(32):
        name = geometry_names[k % 4]
        partition = partitions[0 if (k // 4) % 2 == 0 else 1 + (k // 8) % 2]
        p = build_permutation(partition, rng)
        period = lcm(*partition)
        orbits = glyph_orbits(p)
        names = set(advances.PREAMBLE)
        if name.startswith("linked"):
            names.update(advances.TITLE)
        chart = dict(zip(sorted(names), rng.sample(range(screen.SIZE), len(names))))
        points = []
        for i, (panel, coord, shape) in enumerate(zip(packet, coordinates, shapes)):
            spans = advances.geometry(panel)[name]
            phase = rng.randrange(period)
            glyphs = run.filler(rng, alphabet, len(panel), {1: 66})
            for _, start, text in spans:
                for t, letter in enumerate(text, start):
                    cycle = orbits[chart[letter]]
                    glyphs[t + 1] = cycle[(-t - phase) % len(cycle)]
            rebuilt = replay.reconstitute(panel, glyphs, coord, shape)
            rows = advances.points(rebuilt, i, spans)
            assert all(walk(p, row.glyph, (row.cell + phase) % len(orbits[row.glyph])) == chart[row.letter]
                       for row in rows)
            single, arbitrary, _ = local_check(rows, screen.SIZE)
            assert arbitrary and (partition != (83,) or single)
            points.append(rows)
        for left, right in combinations(points, 2):
            single, arbitrary, *_ = relative_power_check(left, right, screen.SIZE)
            assert arbitrary and (partition != (83,) or single)
        held = list(points[6])
        preamble = [i for i, row in enumerate(held) if row.field == "preamble"]
        duplicate = next((j for n, j in enumerate(preamble)
                          if any(held[i].glyph == held[j].glyph for i in preamble[:n])), None)
        if duplicate is None:
            j, new = preamble[1], held[preamble[0]].glyph
        else:
            j = duplicate
            new = next(g for g in alphabet if all(g != row.glyph for row in held))
        held[j] = held[j]._replace(glyph=new)
        assert relative_power_check(points[0], held, screen.SIZE)[:2] == (False, False)
        samples.append({"geometry": name, "cycle_partition": partition, "E4_corrupt_body_cell": held[j].cell})
    return samples


def equal_partitions(letters, values):
    return all((a == b) == (x == y) for (a, x), (b, y) in combinations(zip(letters, values), 2))


def tiny_exact(left, right, degree, permutation, max_period):
    lookup = powers(permutation, max_period + max(row.cell for row in left + right) + 1)
    first = tuple(lookup[x.cell][x.glyph] for x in left)
    second = tuple(lookup[x.cell][x.glyph] for x in right)
    letters = tuple(x.letter for x in left)
    local = equal_partitions(letters, first), equal_partitions(letters, second)
    if not all(local):
        return local, False
    shared = any(tuple(lookup[phase][glyph] for glyph in second) == first for phase in range(max_period))
    return local, shared


def toy_controls():
    rng = Random(TOY_SEED)
    tally = Counter()
    for k in range(192):
        degree = k % 4 + 2
        n = rng.randint(3, 6)
        words = rng.choices("ABCDE"[:degree], k=n)
        clock = sorted(rng.sample(range(1, 10), n))
        second_clock = tuple(t + (2 if k % 3 == 0 else 1) for t in clock)
        family = (degree,) if (k // 8) % 2 == 0 else (1, degree - 1)
        if k % 8 < 4:
            p = build_permutation(family, rng)
            period = lcm(*family)
            lookup = powers(p, period)
            chart = dict(zip(sorted(set(words)), rng.sample(range(degree), len(set(words)))))
            phases = [rng.randrange(period) for _ in range(2)]
            glyphs = [[lookup[(-t - phases[i]) % period][chart[w]] for t, w in zip(row, words)]
                      for i, row in enumerate((clock, second_clock))]
        else:
            glyphs = [rng.choices(range(degree), k=n) for _ in range(2)]
        left, right = [
            tuple(screen.Evidence(i, t, "preamble", c, g, g) for t, c, g in zip(times, words, labels))
            for i, (times, labels) in enumerate(zip((clock, second_clock), glyphs))
        ]
        exact_local = [[False, False], [False, False]]
        exact_joint = [False, False]
        max_period = lcm(*range(1, degree + 1))
        for p in permutations(range(degree)):
            single_cycle = len({row[0] for row in powers(p, degree)}) == degree
            available = (0, 1) if single_cycle else (1,)
            local, passes = tiny_exact(left, right, degree, p, max_period)
            for family_index in available:
                for panel, status in enumerate(local):
                    exact_local[panel][family_index] |= status
                exact_joint[family_index] |= passes
        if k % 8 < 4:
            assert exact_joint[1] and (family != (degree,) or exact_joint[0])
        local_checks = [local_check(row, degree)[:2] for row in (left, right)]
        # For tiny composite degrees a nonidentity power may have shorter cycles.
        # Apply the single-cycle pair theorem only at prime degrees.
        pair = relative_power_check(left, right, degree)[:2]
        if degree == 4:
            pair = (pair[1], pair[1])
        for family_index in range(2):
            assert all(not status[family_index] or check[family_index]
                       for status, check in zip(exact_local, local_checks))
            bound = pair[family_index] and all(x[family_index] for x in local_checks)
            assert not exact_joint[family_index] or bound
            key = ("single" if family_index == 0 else "arbitrary",
                   str(exact_joint[family_index]), str(bound))
            tally["/".join(key)] += 1
    return dict(tally)


def pair_witness(result, coordinates):
    if result is None:
        return None
    difference, equations = result
    return {
        "clock_difference": difference,
        "edges": [
            run.with_coordinates(("paired-cells", left, right), coordinates)
            for left, right in equations
        ],
    }


def cohorts(vertex_status, pairs, family_index):
    admitted = [i for i, checks in vertex_status.items() if checks[family_index]]
    best_train = None
    maximal = []
    for width in range(len(admitted), 1, -1):
        for cohort in combinations(admitted, width):
            n_train = sum(i < 6 for i in cohort)
            if width - n_train < 2:
                continue
            if all(pairs[pair][family_index] for pair in combinations(cohort, 2)):
                if best_train is None or n_train > best_train:
                    best_train = n_train
                    maximal = []
                if n_train == best_train:
                    maximal.append(tuple(screen.SHORT_NAMES[i] for i in cohort))
    return best_train, maximal


def eye_report(packet, physical, coordinates):
    placements = [advances.geometry(row) for row in packet]
    menu = sorted({key for layout in placements for key in layout})
    results = {}
    for name in menu:
        points = {
            i: advances.points(row, i, placements[i][name])
            for i, row in enumerate(packet) if name in placements[i]
        }
        local = {}
        for i, rows in points.items():
            assert rows == advances.points(physical[i], i, placements[i][name])
            local[i] = local_check(rows, screen.SIZE)
        pairs = {} if name == "title" else {
            (i, j): relative_power_check(points[i], points[j], screen.SIZE)
            for i, j in combinations(points, 2)
        }
        results[name] = {
            "local": {
                screen.SHORT_NAMES[i]: {
                    "spans": [(field, start, start + len(form)) for field, start, form in placements[i][name]],
                    "single": result[0],
                    "arbitrary": result[1],
                    "periods_by_glyphs": [[glyphs, periods] for glyphs, periods in sorted(result[2].items())],
                }
                for i, result in local.items()
            },
            "pair_count": len(pairs),
            "pairs_single": sum(pair[0] for pair in pairs.values()),
            "pairs_arbitrary": sum(pair[1] for pair in pairs.values()),
            "pair_failures": {
                f"{screen.SHORT_NAMES[i]}-{screen.SHORT_NAMES[j]}": {
                    "injection": pair_witness(pair[2], coordinates),
                    "short_cycle": pair_witness(pair[3], coordinates),
                }
                for (i, j), pair in pairs.items() if not pair[0]
            },
            "cohorts": [
                cohorts(local, pairs, family_index) if pairs else (None, [])
                for family_index in range(2)
            ],
        }
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 2 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 2 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    alphabet = tuple(sorted({tri.glyph for row in packet for tri in row[1:]}))
    controls = supplied_controls(packet, coordinates, shapes, alphabet)
    toys = toy_controls()
    observed = eye_report(packet, physical, coordinates)
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "plant_seed": PLANT_SEED, "toy_seed": TOY_SEED,
        "controls": controls, "toy_exact_vs_necessary": toys, "eye": observed,
    }
    run.write_receipt("transport.json", result)
    print(json.dumps({name: {
        "local": len(report["local"]), "pairs": report["pair_count"],
        "pairs_single": report["pairs_single"], "pairs_arbitrary": report["pairs_arbitrary"],
        "cohorts": report["cohorts"],
    } for name, report in observed.items()}))


if __name__ == "__main__":
    main()
