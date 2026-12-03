"""Reversible opening-tree control with a common-ancestor randomization."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod
import random
import time

from branch_control import partition_changes
from distance import SAMPLE_CONTROLS, best_below, native_scores, replay_repair
from replay import independent_menu, physical_bodies, replay, same
from screen import changed_scored_cells, mismatch_depths, no_doubles, read, run_menu, save, utc


STEPS = 4096
DRAWS = 399


def prefix_groups(basis, start, end):
    groups = []
    for pos in range(start, end + 1):
        parents = defaultdict(lambda: defaultdict(list))
        for panel, row in enumerate(basis):
            parents[row[:pos]][row[pos]].append(panel)
        for children in parents.values():
            groups.extend(
                (pos, tuple(child), tuple(other[0] for other in children.values() if other != child))
                for child in children.values()
            )
    return tuple(groups)


def local_no_doubles(row, *sites):
    return all(
        (site == 0 or row[site - 1] != row[site])
        and (site == len(row) - 1 or row[site] != row[site + 1])
        for site in sites
    )


def exchange_prefix(rows, chosen, pos, old, new):
    for panel, site in chosen:
        rows[panel][pos] = new
        rows[panel][site] = old
    if all(local_no_doubles(rows[panel], pos, site) for panel, site in chosen):
        return True
    for panel, site in chosen:
        rows[panel][pos] = old
        rows[panel][site] = new
    return False


def walk(packet, groups, seed, steps, end=24, alphabet=83):
    rows = [list(row) for row in packet]
    bins = [[set() for _ in range(alphabet)] for _ in rows]
    for row, labels in zip(rows, bins):
        for position in range(end + 1, len(row)):
            labels[row[position]].add(position)
    rng = random.Random(seed)
    counters = Counter()
    for _ in range(steps):
        if rng.randrange(2):
            i = rng.randrange(len(rows))
            row = rows[i]
            first = rng.randrange(end + 1, len(row))
            second = rng.randrange(end + 1, len(row) - 1)
            second += second >= first
            a, b = row[first], row[second]
            if a == b:
                counters["tail_same"] += 1
                continue
            row[first], row[second] = b, a
            if not local_no_doubles(row, first, second):
                row[first], row[second] = a, b
                counters["tail_double"] += 1
                continue
            bins[i][a].remove(first)
            bins[i][a].add(second)
            bins[i][b].remove(second)
            bins[i][b].add(first)
            counters["tail_move"] += 1
        else:
            pos, members, siblings = rng.choice(groups)
            old = rows[members[0]][pos]
            new = rng.randrange(alphabet)
            if new == old or any(rows[i][pos] == new for i in siblings):
                counters["prefix_same_or_sibling"] += 1
                continue
            choices = [bins[i][new] for i in members]
            if not all(choices):
                counters["prefix_absent"] += 1
                continue
            chosen = tuple((i, rng.choice(sorted(options))) for i, options in zip(members, choices))
            numerator = prod(map(len, choices))
            denominator = prod(len(bins[i][old]) + 1 for i in members)
            if numerator < denominator and rng.randrange(denominator) >= numerator:
                counters["prefix_metropolis"] += 1
                continue
            if not exchange_prefix(rows, chosen, pos, old, new):
                counters["prefix_double"] += 1
                continue
            for i, site in chosen:
                bins[i][new].remove(site)
                bins[i][old].add(site)
            counters["prefix_move"] += 1
    assert sum(counters.values()) == steps
    return tuple(tuple(row) for row in rows), dict(counters)


def finite_transitions(packet, groups, end, size):
    outgoing = Counter()
    for i, row in enumerate(packet):
        pairs = tuple(combinations(range(end + 1, len(row)), 2))
        for a, b in pairs:
            changed = list(row)
            changed[a], changed[b] = row[b], row[a]
            if no_doubles(changed):
                moved = packet[:i] + (tuple(changed),) + packet[i + 1:]
                if moved != packet:
                    outgoing[moved] += Fraction(1, 2 * len(packet) * len(pairs))
    for pos, members, siblings in groups:
        a = packet[members[0]][pos]
        for b in range(size):
            if b == a or any(packet[i][pos] == b for i in siblings):
                continue
            possible_sites = tuple(tuple(p for p in range(end + 1, len(packet[i])) if packet[i][p] == b)
                                   for i in members)
            forward_choices = prod(map(len, possible_sites))
            if not forward_choices:
                continue
            reverse_choices = prod(packet[i][end + 1:].count(a) + 1 for i in members)
            weight = Fraction(1, 2 * len(groups) * size * max(forward_choices, reverse_choices))
            for sites in product(*possible_sites):
                changed_rows = list(packet)
                for i, site in zip(members, sites):
                    row = list(packet[i])
                    row[pos], row[site] = row[site], row[pos]
                    if not no_doubles(row):
                        break
                    changed_rows[i] = tuple(row)
                else:
                    outgoing[tuple(changed_rows)] += weight
    assert sum(outgoing.values()) <= 1
    return outgoing


def qualification():
    cases = (
        ((0, 1, 2, 1, 0, 2), (0, 1, 0, 2, 1, 2)),
        ((0, 1, 2, 1, 0, 2), (0, 1, 0, 2, 1, 2), (0, 2, 1, 0, 1, 2)),
    )
    results = []
    for case, basis in enumerate(cases):
        split = 2
        depths = mismatch_depths(basis)
        groups = prefix_groups(basis, 1, split)
        choices = [tuple(x for x in sorted(set(permutations(row))) if x[0] == row[0] and no_doubles(x))
                   for row in basis]
        fiber = {
            packet for packet in product(*choices)
            if all(a != b for a, b in combinations(packet, 2)) and mismatch_depths(packet) == depths
        }
        transitions = {packet: finite_transitions(packet, groups, split, 3) for packet in fiber}
        assert any(transitions.values())
        for packet, outgoing in transitions.items():
            for target, probability in outgoing.items():
                assert target in fiber and transitions[target][packet] == probability
            observed, _ = walk(packet, groups, f"W194|tree|tiny|{case}|{packet}", 16, split, 3)
            assert observed in fiber
        results.append({"states": len(fiber), "nonself_transitions": sum(map(len, transitions.values()))})
    return results


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    tiny = qualification()
    packet = physical_bodies()
    depths = mismatch_depths(packet)
    assert max(depths) == 24
    groups = prefix_groups(packet, 2, 24)
    histograms = list(map(Counter, packet))
    ancestor, origin_stats = walk(packet, groups, "W194|tree|ancestor", STEPS)

    def validate(sample):
        assert mismatch_depths(sample) == depths
        assert list(map(Counter, sample)) == histograms
        assert all(no_doubles(row) and row[:2] == source[:2] for row, source in zip(sample, packet))
        def memberships(group_list):
            return {(pos, members, frozenset(siblings)) for pos, members, siblings in group_list}
        assert memberships(prefix_groups(sample, 2, 24)) == memberships(groups)

    validate(ancestor)
    draws = []
    menu = independent_menu()
    for number in range(1, DRAWS + 1):
        sample, moves = walk(ancestor, groups, f"W194|tree|{number}", STEPS)
        validate(sample)
        grade = run_menu(sample)
        same(replay(sample, menu), grade)
        draws.append((number, sample, {
            "number": number, "moves": moves, "changed_cells": changed_scored_cells(packet, sample),
            "changed_prefix_partitions": partition_changes(packet, sample, 25), **grade,
        }))
    exact = read("primary")["eye"]["pass"]
    near = read("distance")["eye_repair"]["eye"]["joint"]["cost"]
    inputs = [(str(number), -1, sample) for number, sample, _ in draws]
    scores = native_scores(inputs)
    controls = []
    for number, sample, row in draws:
        values = scores[str(number)]
        for joint, entry in enumerate(values):
            replay_repair(sample, -1, entry)
            if number in SAMPLE_CONTROLS:
                assert best_below(sample, bool(joint), entry[0] + 1) == entry[0]
        controls.append({**row, "distance": tuple(row[0] for row in values)})
    receipt = {
        "qualification": tiny, "depths": dict(Counter(depths)), "prefix_groups": len(groups),
        "step_count": STEPS, "ancestor_moves": origin_stats, "controls": controls,
        "exact_tail": (1 + sum(row["pass"] >= exact for row in controls)) / (DRAWS + 1),
        "joint_distance_tail": (1 + sum(row["distance"][1] <= near for row in controls)) / (DRAWS + 1),
        "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                "python_cpu_seconds": time.process_time() - cpu},
    }
    save("tree", receipt)
    print({"exact_tail": receipt["exact_tail"], "distance_tail": receipt["joint_distance_tail"],
           "table_counts": dict(Counter(row["table_count"] for row in controls)),
           "joint_cost_counts": dict(Counter(row["distance"][1] for row in controls)),
           "prefix_partitions_changed": (
               min(row["changed_prefix_partitions"] for row in controls),
               max(row["changed_prefix_partitions"] for row in controls),
           ), "run": receipt["run"]})


if __name__ == "__main__":
    main()
