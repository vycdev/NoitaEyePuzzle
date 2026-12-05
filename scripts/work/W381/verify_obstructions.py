"""Verify local obstructions with topological sorting and literal parity equations."""

import argparse
import hashlib
import json
import math
import random
import resource
from collections import Counter, defaultdict
from graphlib import CycleError, TopologicalSorter
from itertools import product
from statistics import median
from time import process_time

from verify import OUT, bit_columns, bodies_of, check_cycle, check_order, comparisons, read_csv, rows_of


def cyclic(word):
    graph = TopologicalSorter()
    for i, (a, b) in enumerate(zip(word, word[1:])):
        high, low = (b, a) if i % 2 == 0 else (a, b)
        graph.add(high, low)
    try:
        graph.prepare()
    except CycleError:
        return True
    return False


def at_length(word, length):
    return [i for i in range(len(word) - length + 1) if cyclic(word[i:i + length])]


def check_minimum(word, reported):
    length = reported["length"]
    if length is None:
        assert not cyclic(word) and not reported["windows"]
        return
    assert 2 <= length <= len(word)
    assert not at_length(word, length - 1)
    all_starts = at_length(word, length)
    assert all_starts and all_starts == [item["start"] for item in reported["windows"]]
    edges = comparisons((word,))
    for item in reported["windows"]:
        cycle, offset = item["cycle"], item["start"]
        assert all(offset <= index < offset + length - 1 for index in cycle)
        check_cycle(cycle, edges, 1)
        check_cycle(cycle[::-1], edges, 0)


def check_global_minimum(segments, length):
    if length is None:
        assert not any(map(cyclic, segments))
        return
    assert length >= 2
    assert not any(at_length(word, length - 1) if len(word) >= length - 1 else cyclic(word)
                   for word in segments)
    assert any(at_length(word, length) for word in segments)


def normalized_pairs(word):
    return Counter(frozenset((a, b)) for a, b in zip(word, word[1:]))


def replay_walk(panels, seed):
    rng = random.Random(seed)
    replayed = []
    nontrivial = 0
    for panel in panels:
        output = []
        for word in panel:
            trial = tuple(word)
            for _ in range(256 if len(word) > 1 else 0):
                endpoints = rng.sample(range(len(word)), 2)
                low, high = min(endpoints), max(endpoints)
                if trial[low] != trial[high]:
                    continue
                proposal = trial[:low] + tuple(reversed(trial[low:high + 1])) + trial[high + 1:]
                nontrivial += proposal != trial
                trial = proposal
            assert (trial[0], trial[-1]) == (word[0], word[-1])
            assert Counter(trial) == Counter(word)
            assert normalized_pairs(trial) == normalized_pairs(word)
            output.append(trial)
        assert normalized_pairs(sum(output, ())) == normalized_pairs(sum(panel, ()))
        assert all(len(pair) == 2 for pair in normalized_pairs(sum(output, ())))
        replayed.append(tuple(output))
    return tuple(replayed), nontrivial


def sha(packet):
    return hashlib.sha256(json.dumps(packet, separators=(",", ":")).encode()).hexdigest()


def compare_nulls(panels, report, real):
    anchor, count = replay_walk(panels, "W381|pair-anchor")
    assert count == report["anchor_moves"] and sha(anchor) == report["anchor_sha256"]
    assert [row["number"] for row in report["draws"]] == list(range(199))
    reference = rows_of(panels)
    distances, moved_rows, moves = [], [], []
    for draw in report["draws"]:
        proposal, count = replay_walk(anchor, f"W381|pair-null|{draw['number']}")
        assert count == draw["nontrivial_moves"] and sha(proposal) == draw["sha256"]
        native = rows_of(proposal)
        distance = sum(x != y for x, y in zip(sum(reference, ()), sum(native, ())))
        changed_rows = len([1 for row, other in zip(reference, native) if row != other])
        assert draw["distance"] == distance and draw["changed_rows"] == changed_rows
        distances.append(distance)
        moved_rows.append(changed_rows)
        moves.append(count)
        check_global_minimum(bodies_of(proposal), draw["body_min"])
        check_global_minimum(native, draw["row_min"])
    shape = {}
    for name in ("body", "row"):
        values = [draw[f"{name}_min"] if draw[f"{name}_min"] is not None else math.inf for draw in report["draws"]]
        target = real[name] if real[name] is not None else math.inf
        lower = 1 + sum(value <= target for value in values)
        upper = 1 + sum(value >= target for value in values)
        two_side = min(1.0, 2 * min(lower, upper) / (len(values) + 1))
        shape[name] = {"histogram": {str(key): value for key, value in Counter(values).items()},
                       "inclusive_tails_numerators": [lower, upper],
                       "two_sided": two_side, "bonferroni": min(1.0, 2 * two_side)}
    return {"draws_replayed": len(report["draws"]),
            "distinct_packets": len(set(draw["sha256"] for draw in report["draws"])),
            "movement": {name: [min(values), median(values), max(values)]
                         for name, values in (("distance", distances), ("changed_rows", moved_rows), ("moves", moves))},
            "scores": shape}


def same_pair(e1, e2):
    var1, off1, a, b = e1
    var2, off2, c, d = e2
    assert a != b and {(a, b), (b, a)}.intersection({(c, d)})
    swaps = (a == d)
    return var1, var2, (off1 + off2 + int(swaps)) % 2


def pair_constraints(edges, removed, all_pairs=False):
    groups = defaultdict(list)
    equations = []
    for i, edge in enumerate(edges):
        if i not in removed:
            group = groups[frozenset(edge[2:])]
            for prev in group if all_pairs else group[:1]:
                equations.append(same_pair(prev, edge))
            group.append(edge)
    return equations


def shortest_under(equations, claimed, n_variables):
    # Advance Boolean reachability one equation at a time from every start.
    for root in range(n_variables):
        reach = {(root, 0)}
        for _ in range(1, claimed):
            step = set()
            for left, right, flip in equations:
                for parity in (0, 1):
                    if (left, parity) in reach:
                        step.add((right, parity ^ flip))
                    if (right, parity) in reach:
                        step.add((left, parity ^ flip))
            assert (root, 1) not in step
            reach = step


def check_pack(segments, packed):
    edges = comparisons(segments)
    used = set()
    for chain in packed:
        check = set()
        lhs, rhs = 0, 0
        for i, j in chain:
            assert 0 <= i < j < len(edges)
            assert i not in used and j not in used
            lhs1, lhs2, value = same_pair(edges[i], edges[j])
            lhs ^= (1 << lhs1) ^ (1 << lhs2)
            rhs ^= value
            check.update((i, j))
        assert lhs == 0 and rhs == 1
        shortest_under(pair_constraints(edges, used, all_pairs=True), len(chain), len(segments))
        used.update(check)

    # Every remaining equation must be satisfiable if the packing ran to exhaustion.
    graph = defaultdict(list)
    for i, j, parity in pair_constraints(edges, used):
        graph[i].append((j, parity))
        graph[j].append((i, parity))
    assigned = {}
    for root in range(len(segments)):
        if root in assigned:
            continue
        assigned[root] = 0
        pending = [root]
        for node in pending:
            for dest, flip in graph[node]:
                value = assigned[node] ^ flip
                if dest in assigned:
                    assert assigned[dest] == value
                else:
                    pending.append(dest)
                    assigned[dest] = value
    return len(used)


def minority_by_masks(segments):
    columns = bit_columns(len(segments))
    n = 2 ** len(segments)
    all_masks = (1 << n) - 1
    groups = defaultdict(list)
    for segment, offset, a, b in comparisons(segments):
        column = columns[segment]
        if (offset % 2 == 0) != (a < b):
            column ^= all_masks
        groups[frozenset((a, b))].append(column)
    scores = [0] * n
    for group in groups.values():
        # A pair of columns is disagreed on exactly where their bits differ.
        bits = [format(column, f"0{n}b")[::-1] for column in group]
        for mask, orders in enumerate(zip(*bits)):
            count = orders.count("1")
            scores[mask] += min(count, len(group) - count)
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    panels = read_csv()
    report = json.loads((OUT / "obstructions.json").read_text())
    real = {}
    summary = {}
    for name, segments in (("body", bodies_of(panels)), ("row", rows_of(panels))):
        entries = report[name]["windows"]
        assert len(entries) == len(segments)
        for word, entry in zip(segments, entries):
            check_minimum(word, entry)
        real[name] = min((entry["length"] for entry in entries if entry["length"] is not None), default=None)
        summary[name] = {"minimum": real[name],
                         "packed_comparisons": check_pack(segments, report[name]["packed_chains"])}

    from obstructions import shortest_windows

    tiny_count = 0
    for length in range(1, 6):
        for word in product(range(5), repeat=length):
            check_minimum(word, shortest_windows(word))
            tiny_count += 1
    odd_word = (0, 1, 3, 4, 1, 2, 3, 4, 2, 0)
    check_minimum(odd_word, report["controls"]["odd_windows"])
    forced = ((0, 1, 6, 2, 3), (0, 1, 7, 4, 5), (2, 3, 8, 4, 5))
    triangle = report["controls"]["xor_triangle"]
    assert len(triangle) == 1 and len(triangle[0]) == 3
    assert check_pack(forced, triangle) == 6
    planted = forced[:2] + ((2, 3, 8, 5, 4),)
    check_order((0, 3, 5, 6, 7, 1, 2, 4, 8), planted, range(9))
    assert check_pack(planted, report["controls"]["xor_consistent"]) == 0
    scores = minority_by_masks(bodies_of(panels))
    assert scores == report["body"]["minority_scores"]
    summary["matched_null"] = compare_nulls(panels, report["matched_null"], real)
    summary["min_body_minority"] = min(scores)
    summary["tiny_windows_checked"] = tiny_count
    summary["cpu_seconds"] = process_time() - started
    (OUT / "verify_obstructions.json").write_text(json.dumps(summary, separators=(",", ":")) + "\n")
    print(summary)


if __name__ == "__main__":
    main()
