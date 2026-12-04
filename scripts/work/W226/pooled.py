"""Reversible tree shuffles with a pooled, instead of per-body, inventory."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb
from os.path import commonprefix
import random
import time

from protocol import CLASSES, COORDINATES, DRAWS, FLANK, OUT, depths, utc
from run import checked, input_and_walk, menu, score


FORKS = COORDINATES["published"]
STEPS = 4096


def valid_local(rows, locations):
    for i, p in locations:
        row = rows[i]
        if (p and row[p - 1] == row[p]) or (p + 1 < len(row) and row[p + 1] == row[p]):
            return False
    return True


def exchange(rows, first, second):
    for (i, p), (j, q) in zip(first, second):
        rows[i][p], rows[j][q] = rows[j][q], rows[i][p]


def tail_sites(packet, end):
    return tuple((i, p) for i, row in enumerate(packet) for p in range(end + 1, len(row)))


def totals(packet):
    return Counter(glyph for row in packet for glyph in row)


def checks_for(reference):
    splits = tuple(len(commonprefix([a, b])) for a, b in combinations(reference, 2))
    return (splits, tuple(map(len, reference)), tuple(tuple(row[:2]) for row in reference), totals(reference))


def validate(packet, expected):
    assert checks_for(packet) == expected
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))


def walk(packet, groups, seed, steps, end, size=CLASSES):
    rows = [list(row) for row in packet]
    tails = tail_sites(packet, end)
    wells = [set() for _ in range(size)]
    for i, p in tails:
        wells[rows[i][p]].add((i, p))
    stats = Counter()
    rng = random.Random(seed)
    for _ in range(steps):
        if rng.randrange(2):
            first, second = rng.sample(tails, 2)
            a, b = rows[first[0]][first[1]], rows[second[0]][second[1]]
            if a == b:
                stats["tail_same"] += 1
                continue
            exchange(rows, (first,), (second,))
            if valid_local(rows, (first, second)):
                wells[a].remove(first)
                wells[a].add(second)
                wells[b].remove(second)
                wells[b].add(first)
                stats["tail_move"] += 1
            else:
                exchange(rows, (first,), (second,))
                stats["tail_double"] += 1
        else:
            p, members, siblings = rng.choice(groups)
            old, new = rows[members[0]][p], rng.randrange(size)
            if new == old or any(rows[i][p] == new for i in siblings):
                stats["prefix_same_or_sibling"] += 1
                continue
            n = len(members)
            if len(wells[new]) < n:
                stats["prefix_absent"] += 1
                continue
            proposed = comb(len(wells[new]), n)
            reverse = comb(len(wells[old]) + n, n)
            if proposed < reverse and rng.randrange(reverse) >= proposed:
                stats["prefix_metropolis"] += 1
                continue
            first = tuple((i, p) for i in members)
            second = tuple(sorted(rng.sample(sorted(wells[new]), n)))
            exchange(rows, first, second)
            if valid_local(rows, first + second):
                wells[new].difference_update(second)
                wells[old].update(second)
                stats["prefix_move"] += 1
            else:
                exchange(rows, first, second)
                stats["prefix_double"] += 1
    assert sum(stats.values()) == steps
    return tuple(map(tuple, rows)), dict(stats)


def exact_transitions(packet, groups, end, size, fiber):
    weights = defaultdict(Fraction)
    tails = tail_sites(packet, end)

    def candidate(first, second):
        rows = [list(row) for row in packet]
        exchange(rows, first, second)
        return tuple(map(tuple, rows))

    for first, second in combinations(tails, 2):
        target = candidate((first,), (second,))
        if target != packet and target in fiber:
            weights[target] += Fraction(1, 2 * comb(len(tails), 2))
    for p, members, _ in groups:
        old = packet[members[0]][p]
        n = len(members)
        first = tuple((i, p) for i in members)
        n_old = sum(packet[i][q] == old for i, q in tails)
        for glyph in range(size):
            if glyph == old:
                continue
            sites = tuple((i, q) for i, q in tails if packet[i][q] == glyph)
            if len(sites) < n:
                continue
            weight = Fraction(1, 2 * len(groups) * size * max(comb(len(sites), n), comb(n_old + n, n)))
            for second in combinations(sites, n):
                target = candidate(first, second)
                if target != packet and target in fiber:
                    weights[target] += weight
    assert sum(weights.values()) <= 1
    return weights


def qualification(prefix_groups):
    evidence = []
    examples = (
        ((0, 1, 0, 1, 3), (0, 1, 0, 2, 3), (0, 1, 2, 0, 1)),
        ((0, 1, 0, 1, 2), (0, 1, 2, 3, 0)),
    )
    for example, end in zip(examples, (3, 2)):
        size = 4
        parts = [tuple(row[:2] + suffix for suffix in product(range(size), repeat=len(row) - 2)
                       if all(x != y for x, y in zip((row[1], *suffix), suffix)))
                 for row in example]
        expected = checks_for(example)
        fiber = {packet for packet in product(*parts) if checks_for(packet) == expected}
        groups = prefix_groups(example, 2, end)
        directions = {packet: exact_transitions(packet, groups, end, size, fiber) for packet in fiber}
        edges = 0
        pooled_changes = False
        for packet, transitions in directions.items():
            for target, weight in transitions.items():
                assert directions[target][packet] == weight
                edges += 1
                pooled_changes |= tuple(map(Counter, target)) != tuple(map(Counter, packet))
            draw, _ = walk(packet, groups, f"W226|pool|tiny|{packet}", 16, end, size)
            assert draw in fiber
        assert edges and pooled_changes
        evidence.append({"states": len(fiber), "nonself_transitions": edges})
    return evidence


def main():
    started, elapsed, cpu = utc(), time.monotonic(), time.process_time()
    packet, prefix_groups, _, _ = input_and_walk()
    tiny = qualification(prefix_groups)
    pair_depths = depths(packet)
    expected = checks_for(packet)
    trials = menu(packet, FORKS, pair_depths)
    end = max(pair_depths.values())
    groups = prefix_groups(packet, 2, end)
    scored = set()
    for trial in trials:
        d = trial.fork
        scored.update((trial.long, p) for p in range(d - FLANK, d + len(trial.term) + FLANK))
        scored.update((trial.short, p) for p in range(d - FLANK, d + FLANK))
    _, _, observed = checked(packet, trials, FORKS)
    observed_value = score(observed)
    ancestor, origin_moves = walk(packet, groups, "W226|pool|ancestor", STEPS, end)
    validate(ancestor, expected)
    original_by_body = tuple(map(Counter, packet))
    draws = []
    for number in range(1, DRAWS + 1):
        shuffled, move_stats = walk(ancestor, groups, f"W226|pool|{number}", STEPS, end)
        validate(shuffled, expected)
        checks, local, joint = checked(shuffled, trials, FORKS)
        changed = sum(shuffled[i][p] != packet[i][p] for i, p in scored)
        draws.append({
            "number": number, "score": score(joint), "local": len(local),
            "right_rejoins": sum(check.flank_equalities == FLANK for check in checks),
            "greeting": sum(check.greeting for check in checks), "scored_cells_changed": changed,
            "changed_body_histograms": sum(Counter(row) != hist for row, hist in zip(shuffled, original_by_body)),
            "moves": move_stats,
        })
    count = sum(draw["score"] >= observed_value for draw in draws)
    result = {
        "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "cpu_seconds": time.process_time() - cpu, "tiny": tiny, "steps": STEPS,
        "origin_moves": origin_moves, "scored_cells": len(scored), "draws": draws,
        "eye_score": observed_value, "at_least": count, "p": (1 + count) / (DRAWS + 1),
    }
    (OUT / "pooled.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "draws"}))


if __name__ == "__main__":
    main()
