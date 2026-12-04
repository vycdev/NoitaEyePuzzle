"""Exhaustive restricted-growth oracles and paired full-size feasibility controls."""
from argparse import ArgumentParser
from itertools import combinations, product
import random
import time

import audit
import screen

CPU_LIMIT = 180


def set_partitions(n):
    groups = []

    def extend(v):
        if v == n:
            yield tuple(tuple(group) for group in groups)
            return
        for group in groups:
            group.append(v)
            yield from extend(v + 1)
            group.pop()
        groups.append([v])
        yield from extend(v + 1)
        groups.pop()

    yield from extend(0)


def oracle(levels, partitions, size_cap):
    best = {}
    for groups in partitions:
        if max(map(len, groups)) > size_cap:
            continue
        maxima = [max((levels[a][b] for a, b in combinations(group, 2)), default=0) for group in groups]
        if max(maxima) <= 2:
            k = len(groups)
            best[k] = min(best.get(k, k + 1), maxima.count(2))
    return best


def test_graph(levels, partitions, size_cap, menus, deadline):
    n = len(levels)
    expected = oracle(levels, partitions, size_cap)
    strict, broad = screen.graph(levels, 1), screen.graph(levels, 2)
    bounds = screen.bound_table(strict, broad, size_cap, max(e for _, e in menus))
    audit.verify_bounds(levels, bounds, size_cap)
    count = 0
    for k, e in menus:
        row = screen.solve(strict, broad, k, e, size_cap, deadline, bounds["whole"], solve_seconds=2)
        feasible = expected.get(k, k + 1) <= e
        assert row["solver_status"] == ("OPTIMAL" if feasible else "INFEASIBLE"), (levels, k, e, row)
        assert not feasible or bounds["class_floors"][e] <= k
        if feasible:
            maxima = [max((levels[a][b] for a, b in combinations(group, 2)), default=0)
                      for group in row["partition"]]
            assert max(maxima) <= 2 and maxima.count(2) <= e
        count += 1
    return count


def tiny(deadline):
    partitions = {n: list(set_partitions(n)) for n in range(1, 9)}
    assert list(map(len, partitions.values())) == [1, 2, 5, 15, 52, 203, 877, 4140]
    comparisons = 0
    graph_cases = 0
    for n in range(1, 5):
        pairs = list(combinations(range(n), 2))
        for index, values in enumerate(product((1, 2, 3), repeat=len(pairs))):
            levels = [[0] * n for _ in range(n)]
            for (a, b), level in zip(pairs, values):
                levels[a][b] = levels[b][a] = level
            k = index % n + 1
            budgets = sorted({0, index // n % (k + 1), k})
            comparisons += test_graph(levels, partitions[n], index % min(n, 5) + 1,
                                      [(k, e) for e in budgets], deadline)
            graph_cases += 1
    event_cases = 0
    for width in range(6):
        for word in product(range(3), repeat=width):
            bodies = (word, tuple((a + 1) % 3 for a in word[::-1]))
            levels = screen.pair_levels(bodies, 3).tolist()
            assert levels == audit.projection_levels(bodies, 3)
            event_cases += 1
    rng = random.Random(2133900)
    for n in range(1, 9):
        for variant in range(4):
            bodies = tuple(tuple(rng.choices(range(n), k=n + variant * 2)) for _ in range(3))
            levels = screen.pair_levels(bodies, n).tolist()
            assert levels == audit.projection_levels(bodies, n)
            menus = [(k, e) for k in range(1, n + 1) for e in range(min(k, 4) + 1)]
            comparisons += test_graph(levels, partitions[n], variant + 2 if variant < 3 else 5,
                                      menus, deadline)
            event_cases += 1
    return {"graph_cases": graph_cases, "body_pair_replays": event_cases,
            "exact_decisions": comparisons, "partitions_by_n": [len(p) for p in partitions.values()]}


def charged_rounds(block, level):
    a, b, *tail = block
    if level == 3:
        return [a, b] * 3 + tail * 3
    if level == 2:
        return [a, b, a, *tail, b, *tail, *block]
    return block * 3


def plant(index):
    rng = random.Random(2134000 + index)
    sizes = [2] * 6 + ([3] * 15 + [4] * 4 + [5] * 2 if index % 2 else [3] * 13 + [4] * 8)
    labels = list(range(83))
    rng.shuffle(labels)
    groups = []
    cursor = 0
    for size in sizes:
        groups.append(labels[cursor:cursor + size])
        cursor += size
    assert cursor == 83 and len(groups) == 27
    rng.shuffle(groups)
    large = [i for i, group in enumerate(groups) if len(group) >= 4]
    relaxed_count = (3, 3, 3, 4, 4, 4, 0, 1, 2, 3, 4, 2)[index]
    relaxed = set(large[:relaxed_count])
    disrupted = large[relaxed_count]
    schedule = [[] for _ in range(3)]
    scheduled_size = [0, 0, 0]
    for g in sorted(range(len(groups)), key=lambda g: -len(groups[g])):
        panel = min(range(3), key=scheduled_size.__getitem__)
        schedule[panel].append(g)
        scheduled_size[panel] += len(groups[g])
    assert max(scheduled_size) * 3 <= min(screen.LENGTHS)
    bodies, damaged = [], []
    for panel, length in enumerate(screen.LENGTHS):
        row, alternative = [], []
        for g in list(schedule[panel]) if panel < len(schedule) else []:
            group = groups[g]
            level = 2 if g in relaxed else 1
            row.extend(charged_rounds(group, level))
            extra = (2 if index < 6 else 3) if g == disrupted else level
            alternative.extend(charged_rounds(group, extra))
        bags = [[] for _ in groups]
        while len(row) < length:
            g = rng.choice([g for g, bag in enumerate(bags) if not bag or not row or bag[-1] != row[-1]])
            if not bags[g]:
                bags[g] = groups[g].copy()
                rng.shuffle(bags[g])
                if row and bags[g][-1] == row[-1]:
                    bags[g][-1], bags[g][0] = bags[g][0], bags[g][-1]
            a = bags[g].pop()
            row.append(a)
            alternative.append(a)
        assert all(a != b for a, b in zip(row, row[1:]))
        assert all(a != b for a, b in zip(alternative, alternative[1:]))
        assert sorted(row) == sorted(alternative)
        bodies.append(row)
        damaged.append(alternative)
    return groups, relaxed_count, disrupted, bodies, damaged


def full_size(deadline):
    result = []
    for i in range(12):
        groups, e, disrupted, bodies, damaged = plant(i)
        entry = {"seed": 2134000 + i, "groups": groups, "planted_exceptions": e,
                 "altered_group": disrupted, "fault": "extra_exception" if i < 6 else "forced_split"}
        for label, packet in [("legal", bodies), ("violation", damaged)]:
            screen.check_time(deadline)
            level = audit.projection_levels(packet, 83)
            group_ids = {a: index for index, group in enumerate(groups) for a in group}
            assert all(level[a][b] > 2 for a, b in combinations(range(83), 2)
                       if group_ids[a] != group_ids[b])
            maxima = audit.replay_partition(packet, groups, 83, 27, 5)
            if label == "legal":
                assert max(maxima) <= 2 and maxima.count(2) == e
            elif i < 6:
                assert max(maxima) <= 2 and maxima.count(2) == e + 1
            else:
                assert max(maxima) > 2 and maxima[disrupted] > 2
            result_row = screen.solve_packet(packet, cpu=min(7, deadline - time.process_time()))
            for ceiling, row in result_row["decisions"].items():
                feasible = max(maxima) <= 2 and maxima.count(2) <= int(ceiling)
                assert row["solver_status"] == ("OPTIMAL" if feasible else "INFEASIBLE")
                if feasible:
                    found = audit.replay_partition(packet, row["partition"], 83, 27, 5)
                    assert max(found) <= 2 and found.count(2) <= int(ceiling)
                else:
                    assert row["bound_refutes"]
            assert audit.verify_bounds(level, result_row["bounds"], 5) == result_row["bounds"]["class_floors"]
            entry[label] = result_row
        result.append(entry)
    return result


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    deadline = start + CPU_LIMIT
    small = tiny(deadline)
    full = full_size(deadline)
    result = {"qualified": True, "utc": args.utc, "tiny": small, "full_size_pairs": full,
              "cpu_seconds": time.process_time() - start}
    screen.dump(screen.OUT / "qualification.json", result)
    print(small, len(full), result["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
