"""Certify the minimum alphabet at the first viable singleton-double period."""

from itertools import product
import json
import random
import time

from periodic import BoundaryClosure, largest_boundary, primary_options
from refine_books import certified
from replay import absolute_clusters, clusters
from screen import OUTPUT, SEED, read_input, save, utc
from sparse import options, physical_roles

PERIOD = 8
SUPPORT_CAP = 120
EQUALITY_CAP = 600


def minimize_support(bodies, schedule, initial, cap):
    p = len(schedule)
    order = sorted(range(len(bodies)), key=lambda index: -len(bodies[index]))
    supports = [options(bodies[index], p) for index in order]
    a, b, _ = physical_roles(bodies, p, initial)
    best = len(a & b)
    best_phase = tuple(initial)
    deadline = time.perf_counter() + cap
    covered = 0
    capped = 0
    visited = 0
    spans = [p ** depth for depth in range(len(bodies) + 1)]

    def visit(phases, before, after):
        nonlocal best, best_phase, covered, capped, visited
        visited += 1
        depth = len(phases)
        span = spans[len(bodies) - depth]
        if time.perf_counter() >= deadline:
            capped += span
            return
        lower = bin(before & after).count("1")
        if lower >= best:
            covered += span
            return
        if depth == len(bodies):
            best = lower
            current = [0] * depth
            for index, phase in zip(order, phases):
                current[index] = phase
            best_phase = tuple(current)
            covered += 1
            return
        states = [(phase, before | a, after | b) for phase, (a, b) in enumerate(supports[depth])]
        states.sort(key=lambda state: bin(state[1] & state[2]).count("1"))
        for phase, next_before, next_after in states:
            visit(phases + (phase,), next_before, next_after)

    visit((), 0, 0)
    assert covered + capped == spans[-1]
    return {"upper_bound": best, "phases": best_phase, "covered": covered,
            "capped_choices": capped, "visited_prefixes": visited}


def minimum_physical_options(bodies, labels, schedule):
    result = []
    for body in bodies:
        rotations = []
        for phase in range(len(schedule)):
            raw = absolute_clusters((body,), labels, 4, schedule, (phase,))
            rotations.append([(group, vertex) for vertex, group in enumerate(raw) if group != vertex])
        result.append(rotations)
    return result


def audit_prefix(physical, phases, label_count):
    graph = [[] for _ in range(4 * label_count)]
    for choices, phase in zip(physical, phases):
        for a, b in choices[phase]:
            graph[a].append(b)
            graph[b].append(a)
    return largest_boundary(clusters(graph), 4)


def largest_fast(membership):
    counts = {}
    for start in range(0, len(membership), 4):
        key = membership[start:start + 4]
        counts[key] = counts.get(key, 0) + 1
    return max(counts.values())


def minimize_boundary(bodies, physical, labels, schedule, initial, cap):
    p = len(schedule)
    order = sorted(range(len(bodies)), key=lambda index: -len(bodies[index]))
    sorted_numeric = tuple(bodies[index] for index in order)
    sorted_physical = tuple(physical[index] for index in order)
    rotation = tuple(initial[index] for index in order)
    primary = primary_options(sorted_numeric, labels, schedule)
    independent = minimum_physical_options(sorted_physical, labels, schedule)
    best = audit_prefix(independent, rotation, len(labels))
    best_phase = tuple(initial)
    deadline = time.perf_counter() + cap
    closure = BoundaryClosure(len(labels))
    spans = [p ** remaining for remaining in range(len(bodies) + 1)]
    covered = 0
    capped = 0
    visited = 0
    audited = 0

    def visit(phases):
        nonlocal best, best_phase, covered, capped, visited, audited
        visited += 1
        depth = len(phases)
        span = spans[len(bodies) - depth]
        if time.perf_counter() >= deadline:
            capped += span
            return
        largest = largest_fast(closure.signature())
        at_end = depth == len(bodies)
        if largest >= best or at_end:
            assert audit_prefix(independent, phases, len(labels)) == largest
            audited += 1
            covered += span
            if largest < best:
                best = largest
                current = [0] * depth
                for index, phase in zip(order, phases):
                    current[index] = phase
                best_phase = tuple(current)
            return
        mark = len(closure.history)
        for phase, edges in enumerate(primary[depth]):
            closure.add(edges)
            visit(phases + (phase,))
            closure.reset(mark)

    visit(())
    assert covered + capped == spans[-1]
    return {"largest_cohort_upper_bound": best, "phases": best_phase, "covered": covered,
            "capped_choices": capped, "visited_prefixes": visited, "physical_terminals": audited}


def controls():
    rng = random.Random(SEED + 9)
    labels = tuple(range(7))
    tested = 0
    for _ in range(24):
        p = rng.randrange(3, 9)
        schedule = (1,) * (p - 1) + (2,)
        bodies = [tuple(rng.choice(labels) for _ in range(rng.randrange(5, 15))) for _ in range(3)]
        support = minimize_support(bodies, schedule, (0, 0, 0), float("inf"))
        boundary = minimize_boundary(bodies, bodies, labels, schedule, support["phases"], float("inf"))
        minimum_support = len(labels)
        minimum_boundary = len(labels)
        for phases in product(range(p), repeat=len(bodies)):
            left, right, _ = physical_roles(bodies, p, phases)
            minimum_support = min(minimum_support, len(left & right))
            membership = absolute_clusters(bodies, labels, 4, schedule, phases)
            minimum_boundary = min(minimum_boundary, largest_boundary(membership, 4))
            tested += 1
        assert support["upper_bound"] == minimum_support
        assert boundary["largest_cohort_upper_bound"] == minimum_boundary
    return {"seed": SEED + 9, "tiny_packets": 24, "exhaustive_tiny_choices": tested}


def main():
    start = utc()
    clock = time.perf_counter()
    controls_report = controls()
    print(json.dumps(controls_report), flush=True)
    initial = json.loads((OUTPUT / "sparse.json").read_text(encoding="utf-8"))["trials"][-1]
    assert initial["period"] == PERIOD
    numeric, physical = read_input()
    schedule = (1,) * (PERIOD - 1) + (2,)
    begin = time.perf_counter()
    support = minimize_support(numeric, schedule, initial["phases"], SUPPORT_CAP)
    a, b, double_edges = physical_roles(physical, PERIOD, support["phases"])
    assert support["upper_bound"] == len(a & b)
    assert support["upper_bound"] * (support["upper_bound"] - 1) >= 83
    support.update({"physical_double_edges": double_edges, "wall_seconds": time.perf_counter() - begin})
    print(json.dumps({"support_minimum": support}, sort_keys=True), flush=True)
    begin = time.perf_counter()
    labels = tuple(range(83))
    exact = minimize_boundary(numeric, physical, labels, schedule, support["phases"], EQUALITY_CAP)
    membership = absolute_clusters(physical, labels, 5, schedule, exact["phases"])
    signatures = [membership[i:i + 2] + membership[i + 3:i + 5] for i in range(0, len(membership), 5)]
    k = exact["largest_cohort_upper_bound"]
    assert k == largest_boundary(membership, 5)
    proof, certificate = certified(signatures, k)
    upper = k if proof else support["upper_bound"]
    lower = k if not exact["capped_choices"] else None
    exact.update({"wall_seconds": time.perf_counter() - begin, "degeneracy_certificate": certificate,
                  "degeneracy_suffices": proof})
    result = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - clock,
              "controls": controls_report, "period": PERIOD, "support_cap_seconds": SUPPORT_CAP,
              "equality_cap_seconds": EQUALITY_CAP, "support": support, "forced_boundary": exact,
              "minimum_alphabet_lower_bound": lower, "minimum_alphabet_upper_bound": upper,
              "alphabet_upper_bound_method": "boundary inequality graph" if proof else "double-edge role sets"}
    save("sparse_optimum.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
