"""Revisit the single capped comparison graph with independent exact searches."""

from functools import lru_cache
from itertools import combinations
import json
from random import Random
from time import perf_counter, process_time

from copy_projection import affine_clock, independent_clock
from repair_bound import (
    ComponentCap, aligned_pairs, component_cover, conflict_components, graph_conflicts,
    independent_complement, observations, set_bits,
)
from run import RESULT, dump, load_eye, now, read_passages

SEED = 2026120313811
CALL_CAP = 2_000_000
CPU_CAP = 240


def decompose_cover(neighbors, limits=True):
    n = len(neighbors)
    calls = 0
    deadline = process_time() + CPU_CAP

    @lru_cache(maxsize=None)
    def maximum_independent(remaining):
        nonlocal calls
        calls += 1
        if limits and (calls > CALL_CAP or process_time() > deadline):
            raise ComponentCap
        if remaining == 0:
            return 0
        component = remaining & -remaining
        frontier = component
        while frontier:
            adjacent = 0
            for i in set_bits(frontier):
                adjacent |= neighbors[i]
            frontier = adjacent & remaining & ~component
            component |= frontier
        if component != remaining:
            return maximum_independent(component) + maximum_independent(remaining ^ component)

        best = (-1, 0, 0)
        for i in set_bits(remaining):
            bit = 1 << i
            nearby = neighbors[i] & remaining
            degree = bin(nearby).count("1")
            if degree <= 1:
                return 1 + maximum_independent(remaining & ~(nearby | bit))
            if degree == 2:
                p, q = set_bits(nearby)
                if neighbors[p] & (1 << q):
                    return 1 + maximum_independent(remaining & ~(nearby | bit))
            closed = nearby | bit
            for candidate in set_bits(nearby):
                other = (neighbors[candidate] & remaining) | (1 << candidate)
                if closed & ~other == 0:
                    return maximum_independent(remaining ^ (1 << candidate))
            best = max(best, (degree, bit, nearby))
        _, selected, adjacent = best
        return max(maximum_independent(remaining ^ selected),
                   1 + maximum_independent(remaining & ~(selected | adjacent)))

    value = n - maximum_independent((1 << n) - 1)
    return value, calls


def validations():
    rng = Random(SEED)
    for _ in range(128):
        n = rng.randrange(2, 11)
        adjacency = [0] * n
        probability = rng.choice((0.2, 0.35, 0.55, 0.7))
        edges = [(i, j) for i, j in combinations(range(n), 2) if rng.random() < probability]
        for i, j in edges:
            adjacency[i] |= 1 << j
            adjacency[j] |= 1 << i
        brute = min(bin(mask).count("1") for mask in range(1 << n)
                    if all(mask & ((1 << a) | (1 << b)) for a, b in edges))
        assert decompose_cover(tuple(adjacency))[0] == independent_complement(tuple(adjacency)) == brute


def main():
    start, begun = now(), perf_counter()
    validations()
    pairs = aligned_pairs(read_passages())
    _, body, _, input_hashes = load_eye()
    prior = json.loads((RESULT / "repair_bound.json").read_text())
    assert prior["inputs"] == input_hashes and prior["unique_aligned_pairs"] == len(pairs)
    old_case, = [case for case in prior["cases"] if case.get("capped_components")]
    assert (old_case["divider"], old_case["clock"], old_case["free_start"]) == (0, "reset", False)
    aligned = observations(body, pairs, 0, "reset", False, affine_clock)
    assert aligned == observations(body, pairs, 0, "reset", False, independent_clock)
    singles, conflicts, _ = graph_conflicts(aligned)
    components = tuple(conflict_components(conflicts))
    prepared = [(neighbors, component_cover(neighbors)) for neighbors in components]
    assert sum(value for _, (value, _) in prepared) + len(singles) == old_case["discarded_comparisons_bound"]
    (component, (original_matching, _)), = [(g, result) for g, result in prepared if result[1]]
    assert len(component) == old_case["largest_component"] == 108

    summaries = {}
    alternatives = (
        ("decomposition", lambda: decompose_cover(component)),
        ("complement_coloring", lambda: (
            independent_complement(component, call_cap=CALL_CAP, cpu_deadline=process_time() + CPU_CAP), None
        )),
    )
    for name, run in alternatives:
        solve_begun = process_time()
        try:
            cover, calls = run()
            summaries[name] = {"minimum_cover": cover, "calls": calls}
        except ComponentCap:
            summaries[name] = {"minimum_cover": None, "calls": None}
        summaries[name]["cpu_seconds"] = process_time() - solve_begun

    optima = [value["minimum_cover"] for value in summaries.values()]
    if None not in optima:
        assert len(set(optima)) == 1
        certified = old_case["discarded_comparisons_bound"] - original_matching + optima[0]
    else:
        certified = None
    dump(RESULT / "capped_component.json", {
        "start_utc": start, "end_utc": now(), "seconds": perf_counter() - begun,
        "inputs": input_hashes, "small_graphs_audited": 128, "seed": SEED,
        "capped_case": old_case, "old_component_matching_bound": original_matching,
        "full_case_revised_bound": certified, "new_solves": summaries,
    })


if __name__ == "__main__":
    main()
