"""Exact collision-graph profiles of the periodic Kantele permutations."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from random import Random
from time import perf_counter

import clocks
import palettes
import replay
import trial


SEED = 20261205392


class Capped(Exception):
    pass


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def nbits(mask):
    return bin(mask).count("1")


def collisions(schedule, direct, oracle):
    pair_tables = []
    for a, b in zip(schedule, schedule[1:] + schedule[:1]):
        ordered = tuple((x, direct[b][-1][c][0]) for x, (c, _) in enumerate(direct[a][1]))
        left = {c: x for x, (c, _) in enumerate(oracle[a][1])}
        right = {c: y for y, (c, _) in enumerate(oracle[b][1])}
        assert ordered == tuple(sorted((left[c], right[c]) for c in left.keys() & right.keys()))
        pair_tables.append(ordered)
    return pair_tables


def collision_graph(size, pairs):
    conflicts = [0] * size
    active = (1 << size) - 1
    for x, y in pairs:
        if x == y:
            active &= ~(1 << x)
        else:
            conflicts[x] |= 1 << y
            conflicts[y] |= 1 << x
    return active, tuple((active & a) if active & (1 << i) else 0 for i, a in enumerate(conflicts))


def coloring_search(graph, deadline, target=None):
    active, conflicts = graph
    adjacency = tuple(active & ~((1 << v) | row) for v, row in enumerate(conflicts))
    best = []
    visited = 0

    def color_order(live):
        order = []
        color = 0
        while live:
            color += 1
            free = live
            while free:
                bit = free & -free
                v = bit.bit_length() - 1
                order.append((v, bit, color))
                live ^= bit
                free &= live & ~adjacency[v]
        return order

    def visit(live, selected):
        nonlocal best, visited
        visited += 1
        if visited % 256 == 1 and perf_counter() >= deadline:
            raise Capped
        if len(selected) > len(best):
            best = selected
        if target is not None and len(best) >= target:
            return True
        for v, bit, upper in reversed(color_order(live)):
            if len(selected) + upper <= len(best):
                return False
            if visit(live & adjacency[v], selected + [v]):
                return True
            live &= ~bit
        return False

    try:
        found = visit(active, [])
    except Capped:
        return best, "cap", visited
    return best, "target" if found else "exact", visited


def original_search(graph, deadline):
    active, conflicts = graph
    visited = 0

    @lru_cache(maxsize=250_000)
    def size(live):
        nonlocal visited
        visited += 1
        if visited % 256 == 1 and perf_counter() >= deadline:
            raise Capped
        if not live:
            return 0

        v = (live & -live).bit_length() - 1
        component = 1 << v
        boundary = component
        while boundary:
            adjacent = 0
            for u in bits(boundary):
                adjacent |= conflicts[u]
            boundary = adjacent & live & ~component
            component |= boundary
        if live != component:
            return size(component) + size(live ^ component)

        branch = None
        nmax = 0
        for u in bits(live):
            neighbors = live & conflicts[u]
            count = nbits(neighbors)
            if count <= 1:
                return 1 + size(live & ~((1 << u) | neighbors))
            if count > nmax:
                branch = u
                nmax = count
        rest = live & ~(1 << branch)
        return max(size(rest), 1 + size(rest & ~conflicts[branch]))

    try:
        value = size(active)
    except Capped:
        return None, visited
    return value, visited


def validate_palette(witness, phase_pairs, direct, schedule):
    assert len(set(witness)) == len(witness)
    chosen = set(witness)
    for pairs, a, b in zip(phase_pairs, schedule, schedule[1:] + schedule[:1]):
        assert all(x not in chosen or y not in chosen for x, y in pairs)
        by_a = {direct[a][1][x][0] for x in chosen}
        by_b = {direct[b][1][x][0] for x in chosen}
        assert by_a.isdisjoint(by_b)


def qualify():
    rng = Random(SEED)
    for i in range(96):
        size = 1 + i % 11
        pairs = [(x, y) for x in range(size) for y in range(x, size) if rng.random() < (i % 7) / 8]
        if i % 8 == 0:
            pairs = [(x, y) for x in range(size) for y in range(x + 1, size)]
        graph = collision_graph(size, pairs)
        exact = max(nbits(w) for w in range(1 << size) if all(not w & (1 << a) or not w & (1 << b)
                   for a, b in pairs))
        found, status, _ = coloring_search(graph, perf_counter() + 20)
        other, _ = original_search(graph, perf_counter() + 20)
        assert status == "exact" and len(found) == exact == other


def main():
    start = perf_counter()
    deadline = start + 480
    qualify()
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    primary = []
    ledger = {}
    for setting in trial.menu()[:6]:
        schedule = trial.direct_schedule(setting)
        phase_pairs = collisions(schedule, direct, oracle)
        ordered = set(pair for pairs in phase_pairs for pair in pairs)
        graph = collision_graph(83, ordered)
        best, status, nodes = coloring_search(graph, min(deadline, perf_counter() + 20))
        other, other_nodes = original_search(graph, min(deadline, perf_counter() + 20))
        validate_palette(best, phase_pairs, direct, schedule)
        if status == "exact" and other is not None:
            assert len(best) == other
        if status == "exact":
            ledger[graph] = best, status, nodes
        profile = []
        for palette in palettes.RANK_PALETTES:
            forbidden = [(x, y) for x, y in ordered if x in palette and y in palette]
            profile.append([len(forbidden), sum(x != y for x, y in forbidden)])
        primary.append([setting, status, sorted(best), len(ordered), profile, nodes, other, other_nodes])

    counts = defaultdict(Counter)
    observed = set()
    evidence = []
    for remap in permutations(range(5)):
        for tune in trial.TUNES:
            for direction in ("printed", "reverse"):
                setting = (tune, direction, remap)
                schedule = trial.direct_schedule(setting)
                phase_pairs = collisions(schedule, direct, oracle)
                graph = collision_graph(83, set(pair for pairs in phase_pairs for pair in pairs))
                if graph not in ledger:
                    ledger[graph] = coloring_search(graph, min(deadline, perf_counter() + 2), 30)
                available, status, nodes = ledger[graph]
                side = counts[tune]
                side["total"] += 1
                if graph not in observed:
                    validate_palette(available, phase_pairs, direct, schedule)
                    evidence.append([setting, status, sorted(available), nodes])
                    observed.add(graph)
                for threshold in (27, 30):
                    state = "yes" if len(available) >= threshold else "no" if status == "exact" else "unknown"
                    side[f"{threshold}_{state}"] += 1

    trial.write_json(clocks.OUT / "repertoire.json", {
        "seed": SEED, "primary": primary, "distinct_graphs": len(observed), "menu": dict(counts),
        "witnesses": evidence, "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
