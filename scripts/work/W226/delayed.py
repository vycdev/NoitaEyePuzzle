"""Compare delayed literal shifts with the same-clock matched windows."""

from collections import Counter
from itertools import product
import json
import random
import time

from plants import TARGET_PAIRS, realize, relations
from protocol import (
    CLASSES, COORDINATES, DRAWS, FLANK, GREETING, LETTERS, NAMES, OUT, TERMS, depths, utc,
)
from run import input_and_walk


FORKS = COORDINATES["published"]
KINDS = ("shifted", "same_clock")
DELAYS = range(13)
MAX_ATTEMPTS = 4096


def windows(pair_depths):
    shifted = []
    same = set()
    for (a, b), d in pair_depths.items():
        if d not in FORKS:
            continue
        for long, short in ((a, b), (b, a)):
            for term, q in product(TERMS, DELAYS):
                start = d + len(term) + q
                shifted.append((long, short, d, start, d + q))
                same.add((a, b, d, start, start))
    return {"shifted": tuple(shifted), "same_clock": tuple(sorted(same))}


def columns(a, b, delta):
    if delta >= 0:
        return tuple(x == y for x, y in zip(a[delta:], b))
    return tuple(x == y for x, y in zip(a, b[-delta:]))


def evaluate(packet, menu):
    cache = {}
    counts = []
    for a, b, _, start, other in menu:
        delta = start - other
        key = (a, b, delta)
        if key not in cache:
            cache[key] = columns(packet[a], packet[b], delta)
        base = min(start, other)
        counts.append(sum(cache[key][base:base + FLANK]))
    return tuple(counts)


def replay(packet, menu):
    # Direct coordinate adjacency without the relative-translation cache.
    return tuple(FLANK - sum(packet[a][start + i] != packet[b][other + i] for i in range(FLANK))
                 for a, b, _, start, other in menu)


def packed_row(layout, count):
    a, b, d, start, other = layout
    return [NAMES[a], NAMES[b], d, start, other, count]


def statistics(packet, menus, detailed=False):
    result = {}
    for kind in KINDS:
        menu = menus[kind]
        counts = evaluate(packet, menu)
        assert counts == replay(packet, menu)
        stats = {"max": max(counts), "exact": counts.count(FLANK)}
        if detailed:
            stats["histogram"] = dict(sorted(Counter(counts).items()))
            stats["menu_size"] = len(menu)
            stats["exact_windows"] = [packed_row(layout, count) for layout, count in zip(menu, counts)
                                      if count == FLANK]
            stats["best_nonexact"] = [packed_row(layout, count) for layout, count in zip(menu, counts)
                                      if count == min(stats["max"], FLANK - 1)][:12]
        result[kind] = stats
    return result


def synthetic():
    cases = []
    for branch, term, direction, q in product(range(len(FORKS)), TERMS, range(2), (1, 12)):
        d = FORKS[branch]
        pair = TARGET_PAIRS[branch]
        a, b = pair[direction], pair[1 - direction]
        full = d + len(term) + q
        shift = d + q
        seed = f"W226|delayed|{branch}|{term}|{direction}|{q}"
        rng = random.Random(seed)
        chart = dict(zip(LETTERS, rng.sample([g for g in range(CLASSES) if g != 66], len(LETTERS))))
        arms = {}
        shifted, same = (a, b, d, full, shift), (a, b, d, full, full)
        tests = (shifted, same)
        for i, kind in enumerate(KINDS):
            target, other = tests[i], tests[1 - i]
            model = relations(FORKS, (), "insertion")
            model.spell(a, d - FLANK, GREETING + term)
            for j in range(FLANK):
                model.same(model.cells[a][full + j], model.cells[b][target[-1] + j])
            model.different.extend((
                (model.cells[a][full], model.cells[b][other[-1]]),
                (model.cells[a][d + len(term)], model.cells[b][d]),
            ))
            packet = realize(model, chart, seed)
            assert packet is not None, (kind, d, term, direction, q)
            assert depths(packet)[tuple(sorted((a, b)))] == d
            assert evaluate(packet, (target, other)) == replay(packet, (target, other))
            count, mismatch = replay(packet, (target, other))
            assert count == FLANK and mismatch < FLANK
            arms[kind] = [count, mismatch]
        cases.append({"fork": d, "width": len(term), "direction": direction, "delay": q, **arms})
    return cases


def fixed_prefix_shuffle(packet, cutoffs, number):
    rng = random.Random(f"W226|fixed-prefix|{number}")
    rows = []
    attempts = []
    for row, cutoff in zip(packet, cutoffs):
        prefix, tail = row[:cutoff + 1], list(row[cutoff + 1:])
        for count in range(1, MAX_ATTEMPTS + 1):
            rng.shuffle(tail)
            if prefix[-1] != tail[0] and all(x != y for x, y in zip(tail, tail[1:])):
                rows.append(prefix + tuple(tail))
                attempts.append(count)
                break
        else:
            raise RuntimeError(f"Fixed-prefix shuffle {number} capped at body {len(rows)}")
    return tuple(rows), attempts


def main():
    started, elapsed, cpu = utc(), time.monotonic(), time.process_time()
    plants = synthetic()
    packet, prefix_groups, _, walk = input_and_walk()
    pair_depths = depths(packet)
    cutoffs = tuple(max(d for pair, d in pair_depths.items() if i in pair) for i in range(len(packet)))
    menus = windows(pair_depths)
    groups = prefix_groups(packet, 2, max(pair_depths.values()))
    original = (tuple(map(Counter, packet)), pair_depths)
    ancestor, origin_moves = walk(packet, groups, "W226|tree|ancestor", MAX_ATTEMPTS)
    primary = json.loads((OUT / "screen.json").read_text())["nulls"]
    assert primary["origin_moves"] == origin_moves
    eye = statistics(packet, menus, detailed=True)
    nulls = {"tree": [], "fixed_prefix": []}
    for number in range(1, DRAWS + 1):
        tree, moves = walk(ancestor, groups, f"W226|tree|{number}", MAX_ATTEMPTS)
        old = primary["draws"][number - 1]
        assert old["prefix_moves"] == moves["prefix_move"] and old["tail_moves"] == moves["tail_move"]
        row_fixed, attempts = fixed_prefix_shuffle(packet, cutoffs, number)
        assert all(row[:d + 1] == base[:d + 1] for row, base, d in zip(row_fixed, packet, cutoffs))
        for kind, shuffled in (("tree", tree), ("fixed_prefix", row_fixed)):
            assert (tuple(map(Counter, shuffled)), depths(shuffled)) == original
            assert all(all(x != y for x, y in zip(row, row[1:])) for row in shuffled)
            entry = statistics(shuffled, menus)
            if kind == "fixed_prefix":
                entry["attempts"] = attempts
            nulls[kind].append(entry)
    tails = {}
    for kind, draws in nulls.items():
        tails[kind] = {}
        for arm in KINDS:
            at_least = sum(draw[arm]["max"] >= eye[arm]["max"] for draw in draws)
            p = (1 + at_least) / (DRAWS + 1)
            tails[kind][arm] = {"at_least": at_least, "p": p, "bonferroni": min(1.0, len(KINDS) * p)}
    receipt = {
        "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "cpu_seconds": time.process_time() - cpu, "plants": plants, "eye": eye,
        "fixed_through": dict(zip(NAMES, cutoffs)), "nulls": nulls, "tails": tails,
    }
    (OUT / "delayed.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"eye": eye, "tails": tails}))


if __name__ == "__main__":
    main()
