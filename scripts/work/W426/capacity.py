"""Replay the sharp sparsity bound for regular completion."""

import json
from time import perf_counter, process_time

import bank
import replay
from run import N, RESULTS, save, utc

SIZES = (2, 16, 19, 26, 29)


def first_failure(n, k, loopless):
    assert n >= 2 * k + 1 and k >= (1 if loopless else 2)
    if loopless:
        return k * (n - k - 1) + 1
    return k * (n - k) + 2


def sharp_example(n, k, loopless, critical):
    """Concentrate the prescribed edges in the opposite cut rectangle."""
    side = n - k + (not loopless)
    shifts = range(int(loopless), k + int(loopless))
    rectangle = sorted((u, (u + offset) % side) for u in range(side) for offset in shifts)
    bound = first_failure(n, k, loopless)
    assert len(rectangle) >= bound
    return set(rectangle[:bound - int(not critical)])


def observed_rows(n, edges):
    rows = [set() for _ in range(n)]
    for u, v in edges:
        rows[u].add(v)
    return rows


def stress_test(n, k, loopless):
    edges = sharp_example(n, k, loopless, True)
    smaller = sharp_example(n, k, loopless, False)
    allowed = bank.allowed_rows(n, loopless)
    assert edges - smaller == {max(edges)}
    for required in (edges, smaller):
        assert max(max(degrees) for degrees in bank.degree_vectors(observed_rows(n, required))) <= k

    completed, failure = bank.complete(observed_rows(n, edges), allowed, k)
    assert completed is None and failure["kind"] == "cut"
    solver_cut = {**failure, **replay.check_exclusion(n, loopless, edges, failure)}
    assert solver_cut["short_by"] == 1

    # Check the extremal cut explicitly, even if the flow returns a different cut.
    side = n - k + (not loopless)
    cut = {"kind": "cut", "k": k, "source_left": list(range(side, n)),
           "source_right": list(range(side)), "deficit": k * n - len(edges),
           "capacity": k * n - len(edges) - 1}
    cut.update(replay.check_exclusion(n, loopless, edges, cut))

    regular, exclusion = bank.complete(observed_rows(n, smaller), allowed, k)
    assert exclusion is None
    moves = bank.decompose(regular)
    replay.check_bank(n, loopless, moves, smaller, k)
    assert replay.feasible(n, loopless, smaller, k)
    assert not replay.feasible(n, loopless, edges, k)
    return {"n": n, "k": k, "loopless": loopless, "critical_size": len(edges),
            "critical_edge": list(max(edges)), "solver_cut": solver_cut, "explicit_cut": cut}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    tiny = json.loads((RESULTS / "tiny.json").read_text(encoding="utf-8"))["cases"]
    census = []
    for result in tiny:
        n, loopless = result["n"], result["loopless"]
        for k in range(int(not loopless) + 1, (n - 1) // 2 + 1):
            expected = first_failure(n, k, loopless)
            assert result["smallest_cut_graph_by_k"][str(k)]["edges"] == expected
            census.append({"n": n, "k": k, "loopless": loopless, "critical_size": expected})
    controls = [stress_test(N, k, loopless) for k in SIZES for loopless in (False, True)]
    eyes = json.loads((RESULTS / "eye_certificates.json").read_text(encoding="utf-8"))
    guarantees = {}
    for key, result in eyes.items():
        loopless = key.endswith("_loopless")
        observed = result["distinct_edges"]
        floor = result["degree_floor"]
        ceilings = {k: first_failure(N, k, loopless) - 1 for k in (floor, 29)}
        assert all(observed <= bound for bound in ceilings.values())
        assert result["occurrences"] <= ceilings[29]
        guarantees[key] = {"observed_edges": observed, "degree_floor": floor,
                           "guaranteed_edge_ceilings": ceilings,
                           "universal_for_geometry_at_29": True,
                           "additional_edges_at_29_if_degree_passes": ceilings[29] - observed}
    save("capacity_bound.json", {"tiny_thresholds": census, "full_size_stress": controls,
                                 "guarantees": guarantees, "utc_start": start, "utc_end": utc(),
                                 "wall_seconds": perf_counter() - wall,
                                 "process_seconds": process_time() - cpu})
    print(guarantees)


if __name__ == "__main__":
    main()
