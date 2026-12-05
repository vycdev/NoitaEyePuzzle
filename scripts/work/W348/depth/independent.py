"""Rebuild the cap-30 decisions using release links and sparse matching."""

from itertools import product
import random

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from physical import HOLD, LAWS, PARTITION, emit, require


def release_demands(panels, law, hold, size):
    results = {label: set() for label in range(size) if label != hold}
    for panel in panels:
        shifted = {}
        previous = hold
        for row in panel:
            if law == "full":
                shifted.clear()
                previous = hold
            for tick, emitted in enumerate(row):
                require(emitted != previous, "Wire attempts to emit its current hold")
                origin = shifted.get(emitted, emitted)
                require(origin != hold, "Release link reached held address")
                results[origin].add(tick)
                shifted[previous] = origin
                previous = emitted
    return results


def size_of_matching(rows, labels):
    # Sparse matrices treat any stored entry as an edge, so store only true edges.
    by_label = {label: column for column, label in enumerate(labels)}
    row_index, column_index = [], []
    for row, neighbors in enumerate(rows):
        for label in neighbors:
            row_index.append(row)
            column_index.append(by_label[label])
    graph = csr_matrix(([1] * len(row_index), (row_index, column_index)),
                       shape=(len(rows), len(labels)), dtype="int8")
    assigned = maximum_bipartite_matching(graph, perm_type="column")
    return sum(int(slot >= 0) for slot in assigned)


def occupancy_rows(ticks, p, q, split):
    left, right, empty, single, double = split
    rows = []
    for sites in ([set(), set()] * empty + [{0}, {1}] * single + [{0, 1}] * (2 * double)):
        rows.append([label for label, uses in ticks.items() if {t % 2 for t in uses} <= sites])
    for period, cap in ((p, left), (q, right)):
        pool = [label for label, uses in ticks.items() if len({t % period for t in uses}) <= cap]
        rows.extend([pool] * period)
    return rows


def viable_anchors(ticks, period, cap):
    ranks = sorted(ticks, key=lambda label: (-len({t % period for t in ticks[label]}), label))
    count = len(ranks) - period + 1
    passing = []
    failures = []
    for i, anchor in enumerate(ranks[:count]):
        base = {t % period for t in ticks[anchor]}
        if len(base) > cap:
            failures.append([i, len(base), None])
            continue
        remainder = ranks[i + 1:]
        # Count only the shifted residues outside the anchor's mandatory sites.
        rows = [{label for label in remainder if len({(t + origin) % period for t in ticks[label]}
                                                     - base) <= cap - len(base)}
                for origin in range(1, period)]
        matched = size_of_matching(rows, remainder)
        if matched == period - 1:
            passing.append(i)
        else:
            failures.append([i, len(base), matched])
    require(len(passing) + len(failures) == count, "Missing anchor")
    return passing, failures


def replay_cap30(ticks, receipt):
    width_results = {}
    cases = {}
    for empty, single, double in product(range(6), repeat=3):
        if empty + single + double != 5:
            continue
        for a in range(31 - single - 2 * double):
            b = 30 - single - 2 * double - a
            split = (a, b, empty, single, double)
            rows = occupancy_rows(ticks, 35, 37, split)
            width_results[split] = size_of_matching(rows, sorted(ticks))
            if width_results[split] != 82:
                cases[split] = "capacity"
                continue
            left = viable_anchors(ticks, 35, a)
            right = viable_anchors(ticks, 37, b)
            require(not left[0] or not right[0], f"Independent cap-30 survivor at {split}")
            cases[split] = "anchors"
    expected = {tuple(row[0]): row[1] for row in receipt["coverage"]}
    require(cases == expected and len(cases) == 546, "Independent cap menu classification differs")
    proofs = {}
    for key, original in receipt["anchor_evidence"].items():
        period, cap = map(int, key.split("_"))
        passed, failed = viable_anchors(ticks, period, cap)
        require(passed == [row[0] for row in original if row[1] == "pass"],
                "Independent sparse matching passes different anchors")
        proofs[key] = {"passing_ranks": passed, "failed_ranks_width_and_match": failed}
    return {
        "complete": len(cases), "capacity_failures": sum(value < 82 for value in width_results.values()),
        "capacity_histogram": {str(n): list(width_results.values()).count(n)
                               for n in sorted(set(width_results.values()))},
        "width_survivors": [[list(key), value] for key, value in width_results.items() if value == 82],
        "anchor_evidence": proofs,
    }


def controls(seed):
    rng = random.Random(seed)
    tested = []
    for law in LAWS:
        for case in range(8):
            partition = (2, 3, 4) if case < 4 else PARTITION
            p, q = partition[-2:]
            count = 1 + sum(partition)
            hold = HOLD if partition == PARTITION else count - 1
            cards = [label for label in range(count) if label != hold]
            rng.shuffle(cards)
            starts = [sum(partition[:i]) for i in range(len(partition))]
            cycles = [cards[start:start + length] for start, length in zip(starts, partition, strict=True)]
            short_counts = [1 + (i + case) % 2 for i in range(len(partition) - 2)]
            banks = [set(rng.sample(cycle, cap)) for cycle, cap in zip(
                cycles, [*short_counts, min(9, p), min(10, q)], strict=True)]
            sites = sorted(set().union(*banks))
            selectors = tuple(tuple(tuple(rng.choice(sites) for _ in range(length)) for length in (14, 23, 8))
                              for _ in range(3 if case < 4 else 9))
            wire = emit(selectors, cycles, law, hold)
            demands = release_demands(wire, law, hold, count)
            split = (len(banks[-2]), len(banks[-1]), 0, short_counts.count(1), short_counts.count(2))
            require(size_of_matching(occupancy_rows(demands, p, q, split), sorted(demands)) == count - 1,
                    "Sparse width test rejected a legal synthetic allocation")
            for period, cap, cycle in zip((p, q), split[:2], cycles[-2:], strict=True):
                passed, _ = viable_anchors(demands, period, cap)
                order = sorted(demands, key=lambda label: (-len({t % period for t in demands[label]}), label))
                require(min(order.index(label) for label in cycle) in passed,
                        "Sparse origin test rejected the planted anchor")
            tested.append({"law": law, "case": case, "size": count, "cap": sum(map(len, banks)),
                           "events": sum(len(row) for panel in wire for row in panel)})
    return tested
