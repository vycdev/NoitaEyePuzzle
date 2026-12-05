"""Certify edge membership across all regular completions at a fixed size."""

import json
from collections import Counter, deque
from functools import reduce
from operator import and_, or_
from time import perf_counter, process_time

import bank
import replay
from capacity import observed_rows, sharp_example
from run import N, RESULTS, save, utc
from tiny import complete_unions, full_orbits, loopless_orbits


def graph_edges(rows):
    return {(u, v) for u, row in enumerate(rows) for v in row}


def components(adjacency, reverse):
    """Kosaraju's two passes."""
    visited = set()
    finishing = []

    def finish(u):
        visited.add(u)
        for v in adjacency[u]:
            if v not in visited:
                finish(v)
        finishing.append(u)

    groups = [-1] * len(adjacency)

    def assign(u, group):
        groups[u] = group
        for v in reverse[u]:
            if groups[v] < 0:
                assign(v, group)

    for u in range(len(adjacency)):
        if u not in visited:
            finish(u)
    for u in reversed(finishing):
        if groups[u] < 0:
            assign(u, u)
    return groups


def support(n, allowed, required, factor):
    forward = [[] for _ in range(2 * n)]
    reverse = [[] for _ in range(2 * n)]
    optional = allowed - required
    for u, v in sorted(optional):
        a, b = (n + v, u) if (u, v) in factor else (u, n + v)
        forward[a].append(b)
        reverse[b].append(a)
    groups = components(forward, reverse)
    free = {(u, v) for u, v in optional if groups[u] == groups[n + v]}
    fixed = optional - free
    mandatory = fixed & factor
    impossible = fixed - factor
    return free, mandatory, impossible, groups


def bfs_routes(n, observed, factor, allowed):
    """Independently form and traverse all alternating walks."""
    present = [tuple(u for u in range(n) if (u, v) in factor and (u, v) not in observed)
               for v in range(n)]
    absent = [tuple(n + v for v in range(n) if (u, v) in allowed and (u, v) not in factor)
              for u in range(n)]
    adjacency = absent + present
    paths = []
    for a in range(2 * n):
        parents = {a: None}
        queue = deque([a])
        while queue:
            u = queue.popleft()
            for b in adjacency[u]:
                if b not in parents:
                    parents[b] = u
                    queue.append(b)
        paths.append(parents)
    return paths


def verify_switch(cycle, n, allowed, required, factor):
    remove = set()
    add = set()
    assert len(set(cycle[:-1])) == len(cycle) - 1
    assert cycle[0] == cycle[-1]
    for a, b in zip(cycle, cycle[1:]):
        if a < n:
            assert b >= n
            add.add((a, b - n))
        else:
            assert b < n
            remove.add((b, a - n))
    assert all(edge in allowed and edge not in factor for edge in add)
    assert all(edge in factor and edge not in required for edge in remove)
    for side in (0, 1):
        assert Counter(e[side] for e in add) == Counter(e[side] for e in remove)
    return len(add)


def row_masks(n, edges):
    masks = [0] * n
    for u, v in edges:
        masks[u] |= 1 << v
    return masks


def verify_cut(n, k, graph_masks, observed_edge_count, slots, edge, force_edge):
    """Count the modified graph cut independently after requiring or omitting edge."""
    u, v = edge
    left = {a for a in slots if a < n}
    right = {b - n for b in slots if b >= n}
    r_outside = ((1 << n) - 1) ^ sum(1 << v for v in right)
    required_rows, allowed_rows, required_in = graph_masks
    required_rows = required_rows.copy()
    allowed_rows = allowed_rows.copy()
    required_in = required_in.copy()
    total = observed_edge_count
    if force_edge:
        required_rows[u] |= 1 << v
        required_in[v] += 1
        total += 1
        assert u not in left and v in right
    else:
        allowed_rows[u] ^= 1 << v
        assert u in left and v not in right
    capacity = sum(k - bin(required_rows[x]).count("1") for x in range(n) if x not in left)
    capacity += sum(k - required_in[y] for y in right)
    capacity += sum(bin(allowed_rows[x] & ~required_rows[x] & r_outside).count("1") for x in left)
    deficit = k * n - total
    assert capacity == deficit - 1
    return {"source_left": sorted(left), "source_right": sorted(right), "capacity": capacity,
            "deficit": deficit}


def inspect(n, loopless, required, moves, k):
    replay.check_bank(n, loopless, moves, required, k)
    allowed = graph_edges(bank.allowed_rows(n, loopless))
    factor = {(u, row[u]) for row in moves for u in range(n)}
    free, mandatory, impossible, groups = support(n, allowed, required, factor)
    paths = bfs_routes(n, required, factor, allowed)
    deg_left = Counter(u for u, _ in required)
    deg_right = Counter(v for _, v in required)
    direct_cut_graph = (row_masks(n, required), row_masks(n, allowed),
                        [deg_right[v] for v in range(n)])
    cuts = {}
    sample_cycle = None
    switch_sizes = Counter()
    local = nonlocal_exclusions = 0
    for u, v in sorted(allowed - required):
        edge = u, v
        included = edge in factor
        a, b = (n + v, u) if included else (u, n + v)
        parents = paths[b]
        assert (a in parents) == (edge in free)
        if a in parents:
            path = []
            current = a
            while current is not None:
                path.append(current)
                current = parents[current]
            cycle = [a, *reversed(path)]
            switch_sizes[verify_switch(cycle, n, allowed, required, factor)] += 1
            if sample_cycle is None:
                sample_cycle = {"edge": list(edge), "alternating_cycle": cycle}
        elif not included and (deg_left[u] == k or deg_right[v] == k):
            assert edge in impossible
            local += 1
        else:
            assert edge in (mandatory if included else impossible)
            if not included:
                nonlocal_exclusions += 1
            key = "must_include" if included else "must_omit"
            proof = verify_cut(n, k, direct_cut_graph, len(required), parents, edge, not included)
            if key not in cuts:
                cuts[key] = {"edge": list(edge), **proof}
    assert sum(switch_sizes.values()) == len(free)
    assert local + nonlocal_exclusions == len(impossible)
    return {"k": k, "loopless": loopless, "observed_edges": len(required), "switchable": len(free),
            "mandatory": sorted(mandatory), "impossible": sorted(impossible),
            "impossible_at_saturated_endpoint": local,
            "impossible_beyond_saturated_endpoints": nonlocal_exclusions,
            "component_sizes": sorted(Counter(groups).values(), reverse=True),
            "verified_switch_edge_count_histogram": dict(switch_sizes), "cycle_example": sample_cycle,
            "direct_cut_examples": cuts}


def tiny_support(n, loopless, deadline):
    unions, _ = complete_unions(n, loopless)
    allowed_rows = bank.allowed_rows(n, loopless)
    allowed = graph_edges(allowed_rows)
    cases = loopless_orbits(n) if loopless else full_orbits(n)
    comparisons = Counter()
    for observed, multiplicity in cases:
        if process_time() > deadline:
            raise TimeoutError("support audit exceeded its CPU cap")
        for k, options in enumerate(unions):
            covering = [candidate for candidate in options if candidate & observed == observed]
            if covering:
                break
        forced = reduce(and_, covering) ^ observed
        optional_some = reduce(or_, covering)
        edges = {(u, v) for u, v in allowed if observed >> (u * n + v) & 1}
        factor, failure = bank.complete(observed_rows(n, edges), allowed_rows, k)
        assert failure is None
        free, mandatory, impossible, _ = support(n, allowed, edges, graph_edges(factor))
        assert mandatory == {(u, v) for u, v in allowed if forced >> (u * n + v) & 1}
        assert impossible == {(u, v) for u, v in allowed if not optional_some >> (u * n + v) & 1}
        assert free == allowed - mandatory - impossible - edges
        comparisons["orbits"] += 1
        comparisons["labeled_graphs"] += multiplicity
        comparisons["optional_edges"] += len(allowed) - len(edges)
    return {"n": n, "loopless": loopless, **comparisons}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    cases = [tiny_support(n, loopless, cpu + 900) for n in (3, 5) for loopless in (False, True)]
    archived = json.loads((RESULTS / "eye_certificates.json").read_text(encoding="utf-8"))
    eyes = {}
    for key, row in archived.items():
        loopless = key.endswith("_loopless")
        required = {(u, v) for u, v, _ in row["edge_counts"]}
        eyes[key] = [inspect(N, loopless, required, row[name], k)
                     for name, k in (("minimum_bank", row["minimum"]), ("bank_29", 29))]
    stress = []
    for k in (19, 29):
        for loopless in (False, True):
            required = sharp_example(N, k, loopless, False)
            factor, trouble = bank.complete(observed_rows(N, required), bank.allowed_rows(N, loopless), k)
            assert trouble is None
            stress.append(inspect(N, loopless, required, bank.decompose(factor), k))
    save("edge_support.json", {"tiny": cases, "eyes": eyes, "stress": stress, "utc_start": start,
                               "utc_end": utc(), "wall_seconds": perf_counter() - wall,
                               "process_seconds": process_time() - cpu})
    print({key: [(row["k"], len(row["mandatory"]), len(row["impossible"])) for row in rows]
           for key, rows in eyes.items()})


if __name__ == "__main__":
    main()
