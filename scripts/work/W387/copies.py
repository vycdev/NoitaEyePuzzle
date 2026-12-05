"""Conditional Kantele transport certificates for the registered copy windows."""

import re
from collections import Counter, defaultdict
from itertools import permutations
from random import Random
from time import perf_counter

import clocks
import palettes
import replay
import trial


ATLAS = trial.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
SEED = 20261205389


def windows():
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|"
    result = {}
    for name, a, lo, hi, b, low, high in re.findall(pattern, ATLAS.read_text(encoding="utf-8"), re.M):
        assert int(hi) - int(lo) == int(high) - int(low)
        result[name] = [(trial.PANELS.index(a), t, trial.PANELS.index(b), u)
                        for t, u in zip(range(int(lo), int(hi)), range(int(low), int(high)))]
    assert list(result) == [f"P{i:02}" for i in range(1, 19)]
    return result


def union(windows):
    return sorted({edge for row in windows for edge in row})


def pair_tables(schedule, arithmetic, size=83):
    def transport(delta_a, delta_b):
        return bytes(arithmetic[delta_b][1][rank][0] for rank, _ in arithmetic[delta_a][-1])

    forward = [[transport(a, b) for b in schedule] for a in schedule]
    for a in range(len(schedule)):
        for b in range(len(schedule)):
            assert bytes(forward[b][a][x] for x in forward[a][b]) == bytes(range(size))
    return forward


def labelled_edges(edges, bodies, clock, origins, period):
    return [(bodies[a][t], bodies[b][u], (clock[a][t] + origins[a]) % period,
             (clock[b][u] + origins[b]) % period) for a, t, b, u in edges]


def compose(wiring, perm):
    return wiring.translate(perm + bytes(256 - len(perm)))


def images(edges, table, size):
    neighbors = defaultdict(list)
    for x, y, a, b in edges:
        neighbors[x].append((y, table[a][b]))
        neighbors[y].append((x, table[b][a]))

    supports = []
    remaining = set(neighbors)
    identity = bytes(range(size))
    while remaining:
        root = min(remaining)
        wires = {root: identity}
        alive = set(range(size))
        pending = [root]
        for glyph in pending:
            for other, perm in neighbors[glyph]:
                path = compose(wires[glyph], perm)
                if other in wires:
                    alive.intersection_update(i for i, (x, y) in enumerate(zip(wires[other], path)) if x == y)
                else:
                    pending.append(other)
                    wires[other] = path
            if not alive:
                return False, []
        remaining.difference_update(wires)
        cardinality = sum(len({wire[r] for wire in wires.values()}) == len(wires) for r in alive)
        if not cardinality:
            return False, []
        supports.append((len(wires), cardinality))
    return True, sorted(supports)


def independent_images(edges, table, size):
    """Evaluate the component constraints at every legal anonymous root rank."""
    neighbors = defaultdict(set)
    for x, y, a, b in edges:
        neighbors[x].add((y, a, b))
        neighbors[y].add((x, b, a))

    supports = []
    remaining = set(neighbors)
    while remaining:
        root = max(remaining)
        component = {root}
        queue = [root]
        for glyph in queue:
            for other, _, _ in neighbors[glyph]:
                if other not in component:
                    component.add(other)
                    queue.append(other)
        remaining.difference_update(component)
        possible = 0
        for root_rank in range(size):
            seen = {root: root_rank}
            rank_mask = 1 << root_rank
            pending = [root]
            consistent = True
            for glyph in pending:
                for other, a, b in neighbors[glyph]:
                    expected = table[a][b][seen[glyph]]
                    if other in seen:
                        if seen[other] == expected:
                            continue
                    elif not rank_mask & (1 << expected):
                        seen[other] = expected
                        rank_mask |= 1 << expected
                        pending.append(other)
                        continue
                    consistent = False
                    break
                if not consistent:
                    break
            possible += consistent
        if not possible:
            return False, []
        supports.append((len(component), possible))
    return True, sorted(supports)


def checked(edges, other_edges, table, reverse, size=83):
    assert edges == other_edges and table == reverse
    unit = bytes(range(size))
    same = [x != y and table[a][b] == unit for x, y, a, b in edges]
    direct_contradiction = sum(same)
    first = next((i for i, item in enumerate(same) if item), None)
    independently = sum(y != x and a == b for x, y, a, b in other_edges)
    assert independently <= direct_contradiction
    if first is not None:
        x, y, a, b = other_edges[first]
        assert x != y and all(reverse[b][a][rank] == rank for rank in range(size))
        return False, direct_contradiction, first
    result = images(edges, table, size)
    assert result == independent_images(other_edges, reverse, size)
    return result[0], 0, None


def tiny(rng):
    for j in range(96):
        size = 3 + j % 4
        clocks_count = 2 + j % 4
        charts = [rng.sample(range(size), size) for _ in range(clocks_count)]
        table = [[bytes(y[x.index(r)] for r in range(size)) for y in charts] for x in charts]
        edges = [(x, x + 1, rng.randrange(clocks_count), rng.randrange(clocks_count)) for x in range(size - 1)]
        edges.extend(tuple(rng.randrange(n) for n in (size, size, clocks_count, clocks_count))
                     for _ in range(j % 4))
        roots = {chart[0] for chart in permutations(range(size))
                 if all(table[a][b][chart[x]] == chart[y] for x, y, a, b in edges)}
        expected = (bool(roots), [(size, len(roots))] if roots else [])
        assert images(edges, table, size) == independent_images(edges, table, size) == expected


def origins_for(a=0, b=0, left=0, right=0):
    result = [0] * len(trial.PANELS)
    assert left != right or a == b
    result[left] = a
    result[right] = b
    return result


def phase_rows(reset, period, rowids, physical):
    scalar = [clocks.clock(tags, reset, period, 0) for tags in rowids]
    ref = [[i % period for length in clocks.ref_lengths(raw[1], reset) for i in range(length)]
           for raw in physical]
    assert scalar == ref
    return scalar, ref


def synthetic(rng, edges, phases, direct, oracle):
    neighbors = defaultdict(set)
    for a, t, b, u in edges:
        neighbors[a, t].add((b, u))
        neighbors[b, u].add((a, t))
    result = Counter()
    cases = trial.menu()[:6]
    for j in range(24):
        reset = ("body", "row")[(j // 6) % 2]
        name, direction, remap = cases[j % 6]
        beat = (j // 6 + j) % len(trial.TUNES[name])
        schedule = palettes.remapped_schedule(name, direction, remap, beat)
        table = pair_tables(schedule, direct)
        ref_table = pair_tables(schedule, oracle)
        chart = rng.sample(range(83), 83)
        ranks = {}
        for panel, length in enumerate(trial.LENGTHS):
            for t in range(length):
                site = (panel, t)
                if site in ranks:
                    continue
                q = [site]
                rank = rng.randrange(83)
                ranks[site] = rank
                for neighbor in q:
                    for target in sorted(neighbors[neighbor]):
                        if target not in ranks:
                            ranks[target] = rank
                            q.append(target)
        assert all(ranks[a, t] == ranks[b, u] for a, t, b, u in edges)
        scalar, ref = phases[reset, len(schedule)]
        plant = [[chart[oracle[schedule[p]][1][ranks[i, t]][0]] for t, p in enumerate(vector)]
                 for i, vector in enumerate(ref)]
        shuffles = [rng.sample(range(83), 83) for _ in plant]
        control = [[shuffle[g] for g in panel] for shuffle, panel in zip(shuffles, plant)]
        zero = origins_for()
        for arm, packet in (("planted", plant), ("relabeled", control)):
            args = [labelled_edges(edges, packet, clock, zero, len(schedule)) for clock in (scalar, ref)]
            passes = checked(*args, table, ref_table)[0]
            result[arm] += passes
            if arm == "planted":
                assert passes
    return dict(result)


def main():
    start = perf_counter()
    rng = Random(SEED)
    tiny(rng)
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    rows = windows()
    all_edges = union(rows.values())
    bodies, _, _, physical, pins = trial.read_eye()
    other_bodies = [raw[3][1:] for raw in physical]
    tags = clocks.csv_body_rows()
    phase_register = {(reset, size): phase_rows(reset, size, tags, physical)
                      for reset in ("body", "row") for size in (4, 5)}
    plants = synthetic(rng, all_edges, phase_register, direct, oracle)
    scopes = dict(rows, EARLY=union(list(rows.values())[:5]), LATE=union(list(rows.values())[5:]), ALL=all_edges)
    literal = []
    relaxed = []
    for setting in clocks.settings():
        reset, name, direction, beat = setting
        schedule = palettes.remapped_schedule(name, direction, trial.IDENTITY, beat)
        period = len(schedule)
        scalar, ref = phase_register[reset, period]
        table = pair_tables(schedule, direct)
        reverse = pair_tables(schedule, oracle)
        zero = origins_for()
        outcomes = {}
        for name, pairs in scopes.items():
            forward_edges = labelled_edges(pairs, bodies, scalar, zero, period)
            reference = labelled_edges(pairs, other_bodies, ref, zero, period)
            passed, equal, witness = checked(forward_edges, reference, table, reverse)
            outcomes[name] = [passed, equal, pairs[witness] if witness is not None else None]
        literal.append([setting, outcomes])

        if beat != 0:
            continue
        counts = {}
        for name, pairs in rows.items():
            left, _, right, _ = pairs[0]
            counts[name] = [0, 0]
            for a in range(period):
                for b in range(period):
                    origin = origins_for(a, b, left, right)
                    forward_edges = labelled_edges(pairs, bodies, scalar, origin, period)
                    reference = labelled_edges(pairs, other_bodies, ref, origin, period)
                    passed, equal, _ = checked(forward_edges, reference, table, reverse)
                    counts[name][0] += passed
                    counts[name][1] += bool(equal)
        relaxed.append([setting, counts])

    expanded = Counter()
    for setting, schedule in palettes.full_menu():
        reset, name, *_ = setting
        scalar, ref = phase_register[reset, len(schedule)]
        first = labelled_edges(all_edges, bodies, scalar, origins_for(), len(schedule))
        second = labelled_edges(all_edges, other_bodies, ref, origins_for(), len(schedule))
        passed, equal, _ = checked(first, second, pair_tables(schedule, direct), pair_tables(schedule, oracle))
        expanded[reset, name, "settings"] += 1
        expanded[reset, name, "surviving"] += passed
        expanded[reset, name, "identity_failure"] += bool(equal)

    trial.write_json(clocks.OUT / "copies.json", {
        "sha256": pins, "seed": SEED, "copy_edges": len(all_edges), "tiny_oracles": 96,
        "supplied_controls_surviving": plants,
        "literal": literal, "independent_starts": relaxed,
        "expanded": [[list(k), n] for k, n in sorted(expanded.items())], "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
