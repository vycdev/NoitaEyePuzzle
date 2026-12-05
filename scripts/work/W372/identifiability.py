"""Audit agreement-run certificates and build a one-discrepancy witness."""

from collections import Counter, defaultdict, deque
import csv
from functools import lru_cache
from itertools import combinations, product
from time import process_time

import replay
import samples
import selector
from model import (
    A_VALUES, B_VALUES, BULK, CELLS, HEAD, LENGTHS, MIN_CORRECT, OUT, RADIX, encrypt,
    hamming, pin, rng_for, utc, write,
)


def same_coefficient_bounds():
    minimums, feasible = {}, {}
    for a in A_VALUES:
        minimum, supported = CELLS + 1, 0
        for dk, first in product(range(RADIX), repeat=2):
            orbit = [first]
            for _ in range(1, max(LENGTHS)):
                orbit.append((dk - a * orbit[-1]) % RADIX)
            if all(min(d, RADIX - d) <= 28 for d in orbit) and any(orbit):
                support = sum(sum(bool(d) for d in orbit[:n]) for n in LENGTHS)
                assert support >= sum(n // 2 for n in LENGTHS)
                minimum = min(minimum, support)
                supported += 1
        minimums[str(a)] = minimum
        feasible[str(a)] = supported
    maximum_lag = max(
        sum((dk + (b - b2) * u) % RADIX == 0 for u in range(RADIX + 1))
        for b, b2 in product(B_VALUES, repeat=2) if b != b2
        for dk in range(RADIX)
    )
    assert maximum_lag == 3
    return {"minimum_orbit_support": minimums, "difference_orbits": feasible,
            "equal_a_different_b_compatible_lag_labels": maximum_lag,
            "equal_a_different_b_distance_floor": (RADIX + 1 - maximum_lag - 18 + 1) // 2}


def agreement_graph(left, right, radix, size):
    k, a, b = left
    k2, a2, b2 = right
    chart = replay.charts_for(radix)
    allowed = {}
    for glyph in range(radix + 1):
        p = [rank for rank in range(size)
             if (k + a * rank + b * glyph) % radix == (k2 + a2 * rank + b2 * glyph) % radix]
        assert len(p) <= 1
        if p:
            allowed[glyph] = p[0]
    transitions = {}
    for u, v in product(allowed, repeat=2):
        if u != v:
            r = (allowed[v] + k + a * allowed[u] + b * u + v**2) % radix
            w = chart[v][r]
            transitions[u, v] = (v, w) if w in allowed else None
    return allowed, transitions


def graph_height(transitions):
    reversed_edges = defaultdict(list)
    for source, target in transitions.items():
        reversed_edges[target].append(source)
    queue = deque((node, 0) for node in reversed_edges[None])
    visited, longest = 0, 0
    while queue:
        node, depth = queue.popleft()
        longest = max(longest, depth)
        visited += 1
        queue.extend((parent, depth + 1) for parent in reversed_edges[node])
    return longest if visited == len(transitions) else -1


def tiny_graph_law():
    rows = []
    for radix, size, a_values in ((4, 2, (1, -1)), (6, 3, A_VALUES)):
        head = radix - 1
        cache = lru_cache(None)(lambda left, right: agreement_graph(left, right, radix, size))
        serial = defaultdict(list)
        for k, a, b in product(range(radix), a_values, B_VALUES):
            for text in product(range(size), repeat=5):
                wire = replay.emit(text, (k, a, b, text[0]), radix=radix, head=head)
                serial[tuple(wire)].append(((k, a, b), text))
        pairs, transitions = 0, 0
        for wire, owners in serial.items():
            for (left, p), (right, q) in combinations(owners, 2):
                if left[1] == right[1]:
                    continue
                pairs += 1
                _, graph = cache(left, right)
                with_reset = (0, *wire)
                for start in range(len(p) - 3):
                    if p[start:start + 4] != q[start:start + 4]:
                        continue
                    u, v, w = with_reset[start:start + 3]
                    assert graph[u, v] == (v, w)
                    transitions += 1
        cache.cache_clear()
        rows.append({"output_labels": radix + 1, "unique_wires": len(serial),
                     "key_tapes": sum(map(len, serial.values())), "equivalent_pairs": pairs,
                     "common_run_edges": transitions})
    return rows


def check_graph_sweep():
    path = BULK / "agreement_graph.csv"
    with path.open(newline="") as stream:
        all_rows = [tuple(map(int, row)) for row in list(csv.reader(stream))[1:]]
    assert len(all_rows) == len({row[:6] for row in all_rows}) == 181_548
    assert all(row[1] != row[4] and row[1] in A_VALUES and row[4] in A_VALUES for row in all_rows)
    cap = CELLS - MIN_CORRECT
    categories = defaultdict(list)
    for row in all_rows:
        categories[row[1], row[4], row[2] == row[5]].append(row)
    summary = []
    checked = set()
    for category, rows in sorted(categories.items()):
        selected = rng_for("graph-audit", category).sample(rows, 36)
        for index in (6, 7, 8, 9):
            selected.extend((min(rows, key=lambda x: x[index]), max(rows, key=lambda x: x[index])))
        for row in set(selected):
            left, right = tuple(row[:3]), tuple(row[3:6])
            f, transitions = agreement_graph(left, right, RADIX, 29)
            height = graph_height(transitions)
            lag = max(0, (RADIX + 1 - len(f) - 18 + 1) // 2)
            run = sum(length // (height + 4) for length in LENGTHS) if height >= 0 else 0
            assert row[6:] == (len(f), height, lag, run)
            checked.add(row[:6])
        exclusions = Counter()
        for row in rows:
            key = ("both" if row[-1] > cap and row[-2] > cap else
                   "run" if row[-1] > cap else "lag" if row[-2] > cap else
                   "cyclic_left_open" if row[-3] < 0 else "acyclic_left_open")
            exclusions[key] += 1
        summary.append({"a": category[:2], "same_b": category[2], "pairs": len(rows),
                        "categories": exclusions,
                        "longest_finite_path": max(row[-3] for row in rows),
                        "largest_inventory_bound": max(row[-2] for row in rows),
                        "largest_run_bound": max(row[-1] for row in rows)})
    return {"sweep": pin(path), "rows": len(all_rows), "independently_checked": len(checked),
            "strata": summary}


def close_witness():
    index = 4
    attempts = 0
    for b, x, k in product(B_VALUES, range(1, 28), range(RADIX)):
        baseline = [[x] * length for length in LENGTHS]
        first_key, second_key = (k, 1, b, x), ((k + 2 * x) % RADIX, -1, b, x)
        stationary = [encrypt(body, first_key) for body in baseline]
        others = set().union(*(set(body) for i, body in enumerate(stationary) if i != index))
        for j in range(1, LENGTHS[index] - 1):
            attempts += 1
            changed = baseline[index][:]
            changed[j:j + 2] = [x + 1, x - 1]
            body = encrypt(changed, first_key)
            if len(others.union(body)) != RADIX + 1:
                continue
            wire = stationary[:]
            wire[index] = body
            reference = baseline[:]
            reference[index] = changed
            alternate = [plain[:] for plain in reference]
            alternate[index][j + 1] = x + 1
            assert hamming(reference, alternate) == 1
            assert [replay.emit(body, first_key) for body in reference] == wire
            assert [replay.emit(body, second_key) for body in alternate] == wire
            books = samples.load_books()
            counts = samples.counts_for(books)
            solved = selector.solve(wire, selector.tables_for(counts))
            census = replay.check(wire, solved, replay.model_for(counts))
            assert census[first_key] == reference and census[second_key] == alternate
            write(BULK / "one_difference.json", {
                "reference": reference, "alternate": alternate, "wire": wire,
                "keys": [first_key, second_key], "solved": solved,
            })
            offer = solved["offer"]
            return {"status": "witness", "tried": attempts, "keys": [first_key, second_key],
                    "body": "E3", "cell": j + 1, "different_cells": 1,
                    "legal_keys": len(census), "legal_texts": solved["classes"],
                    "selected_distance": None if offer is None else hamming(reference, offer["text"])}
    return {"status": "none in fixed construction", "tried": attempts}


def main():
    before = process_time()
    results = {"orbits": same_coefficient_bounds(), "tiny": tiny_graph_law(),
               "graph": check_graph_sweep(), "one_difference": close_witness()}
    write(OUT / "identifiability.json", {"utc": utc(), "cpu_seconds": process_time() - before,
                                         **results})


if __name__ == "__main__":
    main()
