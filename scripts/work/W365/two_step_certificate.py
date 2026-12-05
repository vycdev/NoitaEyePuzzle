"""Partial outer-hop graph certificates, with synthetic-only square roots."""

import json
from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter

from replay import physical_input
from screen import OUT, PANELS, dump, read_eyes


def components(mapping, n):
    forward = {a: b for a, b in enumerate(mapping) if b >= 0}
    vertices = set(forward) | set(forward.values())
    heads = sorted(vertices - set(forward.values()))
    paths = []
    remaining = set(vertices)
    for head in heads:
        path = [head]
        while path[-1] in forward:
            path.append(forward[path[-1]])
        paths.append(path)
        remaining.difference_update(path)
    cycles = []
    while remaining:
        start = min(remaining)
        cycle = [start]
        at = forward[start]
        while at != start:
            cycle.append(at)
            at = forward[at]
        cycles.append(cycle)
        remaining.difference_update(cycle)
    paths.sort()
    cycles.sort()
    return paths, cycles, sorted(set(range(n)) - vertices)


def resources(paths, cycles):
    multiplicities = Counter(map(len, cycles))
    missing_pairs = [
        length for length, count in sorted(multiplicities.items())
        if length % 2 == 0 and count % 2
    ]
    even_paths = sum(len(path) % 2 == 0 for path in paths)
    return missing_pairs, even_paths, sum(missing_pairs) + even_paths


def full_cycle(mapping):
    path, cycle, free = components(mapping, len(mapping))
    return not path and not free and len(cycle) == 1


def synthetic_root(mapping):
    n = len(mapping)
    paths, closed, free = components(mapping, n)
    missing_pairs, even_paths, need = resources(paths, closed)
    if len(free) < need:
        return None
    unused = iter(free)
    q_cycles = [cycle[:] for cycle in closed]
    for length in missing_pairs:
        q_cycles.append([next(unused) for _ in range(length)])
    for path in paths:
        q_cycles.append(path + ([next(unused)] if len(path) % 2 == 0 else []))
    q_cycles.extend([x] for x in unused)
    p = {}
    even_by_length = defaultdict(list)
    for ring in q_cycles:
        size = len(ring)
        if size % 2:
            jump = (size + 1) // 2
            p.update({x: ring[(i + jump) % size] for i, x in enumerate(ring)})
        else:
            even_by_length[size].append(ring)
    for size, rings in even_by_length.items():
        assert len(rings) % 2 == 0
        for a, b in zip(rings[::2], rings[1::2]):
            for i, x in enumerate(a):
                p[x], p[b[i]] = b[i], a[(i + 1) % size]
    assert set(p) == set(p.values()) == set(range(n))
    assert all(target < 0 or p[p[x]] == target for x, target in enumerate(mapping))
    return tuple(p[i] for i in range(n))


def restrictions(mapping):
    n = len(mapping)
    for mask in range(1 << n):
        yield tuple(x if mask & (1 << i) else -1 for i, x in enumerate(mapping))


def exhaustive_tiny():
    stats = []
    for n in range(4, 7):
        permutations_n = tuple(permutations(range(n)))
        universe = set()
        square = set()
        one_cycle = set()
        for p in permutations_n:
            universe.update(restrictions(p))
            q = tuple(p[x] for x in p)
            square.update(restrictions(q))
            if n % 2 and full_cycle(p):
                one_cycle.update(restrictions(q))
        counts = Counter()
        for partial in universe:
            rooted = synthetic_root(partial)
            if rooted is not None:
                assert partial in square
                counts["resource_certificates"] += 1
            if partial in square:
                counts["exact_square_extendable"] += 1
            if n % 2:
                _, cycles, _ = components(partial, n)
                single_cycle_possible = all(len(cycle) == n for cycle in cycles)
                assert single_cycle_possible == (partial in one_cycle)
                counts["odd_single_cycle_checks"] += 1
        stats.append({"alphabet": n, "partial_maps": len(universe), **dict(counts)})
    return stats


def certificate(arrows, n):
    used_sources = {}
    used_targets = {}
    for arrow in arrows:
        _, _, _, source, target = arrow
        if source in used_sources and used_sources[source][-1] != target:
            return {"consistent": False, "reason": "forward", "witness": [used_sources[source], arrow]}
        if target in used_targets and used_targets[target][-2] != source:
            return {"consistent": False, "reason": "inverse", "witness": [used_targets[target], arrow]}
        used_sources[source] = arrow
        used_targets[target] = arrow
    mapping = tuple(used_sources[x][-1] if x in used_sources else -1 for x in range(n))
    paths, cycles, free = components(mapping, n)
    missing_pairs, even_paths, need = resources(paths, cycles)
    return {
        "consistent": True, "distinct_arrows": len(used_sources), "path_lengths": sorted(map(len, paths)),
        "cycle_lengths": sorted(map(len, cycles)), "unused": len(free),
        "missing_even_cycle_lengths": missing_pairs, "even_path_count": even_paths,
        "unused_required": need, "unrestricted_root_certified": len(free) >= need,
        "single_83_cycle_possible": all(len(cycle) == 83 for cycle in cycles),
    }


def mapped_rows(bodies, geometry):
    data = dict(zip(PANELS, bodies))
    output = {}
    for group in geometry:
        panel = group["panel"]
        (lo, hi), (later, end) = group["occupied"]
        assert hi - lo == end - later
        output[panel] = [
            (panel, left, right, data[panel][left], data[panel][right])
            for left, right in zip(range(lo, hi), range(later, end))
        ]
    return output


def main():
    before = perf_counter()
    geometry = json.loads((OUT / "near_misses.json").read_text())["groups"]
    bodies, _ = physical_input()
    arrows = mapped_rows(bodies, geometry)
    assert arrows == mapped_rows(read_eyes(), geometry)
    result = {
        "individual": {panel: certificate(rows, 83) for panel, rows in arrows.items()},
        "pooled": certificate(sum(arrows.values(), []), 83),
        "synthetic_exhaustive": exhaustive_tiny(), "seconds": perf_counter() - before,
    }
    dump("two_step_certificate.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
