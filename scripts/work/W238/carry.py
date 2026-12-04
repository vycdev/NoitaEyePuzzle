"""Finish the carried repeat-sign phase cases left by pair projection."""

import json
from itertools import combinations
from pathlib import Path
from time import perf_counter, process_time

from structure import OUTPUT as STRUCTURE, physical_witness, projection_failure, simulate
from trial import ROOT, RANKS, eye_bodies, sha256

OUTPUT = ROOT / "results/work/W238/carry.json"


def projected_failure(wire, cycle):
    if wire[0] in cycle:
        return 0
    markers = [(index, rank) for index, rank in enumerate(wire) if rank in cycle]
    literals = [(index, rank) for index, rank in enumerate(wire) if rank not in cycle]
    marker_failure = next((index for i, (index, rank) in enumerate(markers) if rank != cycle[i % 2]), None)
    repeat_failure = next((index for (_, previous), (index, rank) in zip(literals, literals[1:])
                           if previous == rank), None)
    failures = [index for index in (marker_failure, repeat_failure) if index is not None]
    return min(failures, default=None)


def grammar(bodies, pair):
    cycles = (pair, pair[::-1])
    failures = []
    for wire in bodies:
        per_start = [projected_failure(wire, cycle) for cycle in cycles]
        assert per_start == [simulate(wire, cycle, carry=True) for cycle in cycles]
        failures.append(per_start)
    common = [all(failure[start] is None for failure in failures) for start in range(2)]
    free = all(None in per_start for per_start in failures)
    carry_failures = []
    for initial in range(2):
        phase = initial
        first = None
        for panel, wire in enumerate(bodies):
            reject = failures[panel][phase]
            if reject is not None:
                first = (panel, reject)
                break
            phase ^= sum(rank in pair for rank in wire) % 2
        carry_failures.append(first)
    return failures, common, free, carry_failures


def controls():
    pair = (2, 3)
    cases = (
        ([[0, 2, 1], [1, 2, 0]], [True, False], True, [False, False]),
        ([[0, 2, 1], [1, 3, 0]], [False, False], True, [True, False]),
        ([[0, 2, 1], [1, 3, 0], [1, 3, 0]], [False, False], True, [False, False]),
        ([[0, 2, 0]], [False, False], False, [False, False]),
        ([[2, 0, 1]], [False, False], False, [False, False]),
        ([[0, 2, 1, 2]], [False, False], False, [False, False]),
    )
    for packet, expected_common, expected_free, expected_carry in cases:
        _, common, free, packet_failures = grammar(packet, pair)
        assert (common, free) == (expected_common, expected_free)
        assert [failure is None for failure in packet_failures] == expected_carry
    return len(cases)


def triangle_checks(ranks, pairs):
    visited = 0
    triangles = []
    for a, b, c in combinations(ranks, 3):
        visited += 1
        if all(edge in pairs for edge in ((a, b), (a, c), (b, c))):
            triangles.append((a, b, c))
    neighbors = {rank: set() for rank in ranks}
    for left, right in pairs:
        neighbors[left].add(right)
        neighbors[right].add(left)
    assert set(triangles) == {
        tuple(sorted((left, right, third)))
        for left, right in pairs for third in neighbors[left] & neighbors[right]
    }
    return visited, triangles


def main():
    start, cpu = perf_counter(), process_time()
    tiny = controls()
    _, bodies, physical = eye_bodies()
    ranks = sorted(RANKS)
    pairs = {pair for pair in combinations(ranks, 2) if projection_failure(bodies, pair) is None}
    original = json.loads(STRUCTURE.read_text(encoding="utf-8"))
    assert pairs == {tuple(pair) for pair in original["carry_pair_survivors"]}
    visited, triangles = triangle_checks(ranks, pairs)
    results = []
    for pair in sorted(pairs):
        failures, common, free, packet_failures = grammar(bodies, pair)
        results.append({
            "pair": pair, "common_start_legal": common, "free_body_start_legal": free,
            "first_failure_by_body_and_start_phase": [
                [None if index is None else physical_witness(physical, panel, index)
                 for index in row]
                for panel, row in enumerate(failures)
            ],
            "carried_across_panels_first_failure_by_start_phase": [
                None if failure is None else physical_witness(physical, *failure)
                for failure in packet_failures
            ],
        })
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()), "tiny_packets": tiny,
        "triples_checked": visited, "triangles": triangles, "results": results,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    for result in results:
        print(result["pair"], result["common_start_legal"], result["free_body_start_legal"], [
            item is None for item in result["carried_across_panels_first_failure_by_start_phase"]
        ])
    print(visited, triangles)


if __name__ == "__main__":
    main()
