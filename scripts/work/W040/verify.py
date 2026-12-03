"""Replay certificates and exact controls independently of the matching code."""

import csv
import json
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path


LEVELS = (-2, -1, 0, 1, 2)
POOL_NAMES = ("000", "001", "010", "011")
OUTPUT = Path("results/work/W040")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parity(point):
    return "".join(str(coordinate & 1) for coordinate in point)


def opposite(bits):
    return "".join("1" if bit == "0" else "0" for bit in bits)


def pool_name(point):
    bits = parity(point)
    return min(bits, opposite(bits))


def distance_squared(first, second):
    x, y, z = first
    a, b, c = second
    return (x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2


def unit_cube_diagonals():
    for x, y, z in product(range(-2, 2), repeat=3):
        for dy, dz in product((0, 1), repeat=2):
            yield (x, y + dy, z + dz), (x + 1, y + 1 - dy, z + 1 - dz)


def verify_certificates(grid, memberships, pool_edges):
    records = json.loads((OUTPUT / "certificate.json").read_text())
    require(len(records) == len(POOL_NAMES), "Wrong number of pool certificates")
    capacities = {}
    for name, record in zip(POOL_NAMES, records):
        complement = opposite(name)
        require(record["parity_classes"] == [name, complement], f"Bad pool name: {name}")
        vertices = {point for point in grid if memberships[point] == name}
        sizes = [sum(parity(point) == bits for point in vertices) for bits in (name, complement)]
        require(record["class_sizes"] == sizes, f"Bad class sizes: {name}")
        require(record["conflict_edges"] == len(pool_edges[name]), f"Bad edge count: {name}")

        endpoints = set()
        for first, second in record["matching"]:
            a, b = tuple(first), tuple(second)
            require(a in vertices and b in vertices, f"Matching endpoint outside pool: {name}")
            require(tuple(sorted((a, b))) in pool_edges[name], f"Matching uses a nonedge: {name}")
            require(a not in endpoints and b not in endpoints, f"Matching reuses endpoint: {name}")
            endpoints.update((a, b))

        witness = [tuple(point) for point in record["independent_witness"]]
        require(len(witness) == len(set(witness)), f"Repeated witness point: {name}")
        require(vertices.issuperset(witness), f"Witness point outside pool: {name}")
        require(all(distance_squared(a, b) >= 4 for a, b in combinations(witness, 2)),
                f"Witness contains a conflict: {name}")
        upper_bound = len(vertices) - len(record["matching"])
        require(record["upper_bound"] == upper_bound == len(witness), f"Bounds disagree: {name}")
        capacities[name] = upper_bound
    return capacities


def brute_force_subcube(cube, memberships):
    conflicts = [
        (a, b) for a, b in combinations(cube, 2)
        if memberships[a] == memberships[b] and distance_squared(a, b) < 4
    ]
    maxima = dict.fromkeys(POOL_NAMES, 0)
    for size in range(len(cube) + 1):
        for subset in combinations(cube, size):
            selected = set(subset)
            if any(a in selected and b in selected for a, b in conflicts):
                continue
            counts = Counter(memberships[point] for point in selected)
            for name, count in counts.items():
                maxima[name] = max(maxima[name], count)
    return tuple(maxima.values())


def verify_subcubes(memberships):
    with (OUTPUT / "subcubes.csv").open(newline="") as handle:
        reader = csv.reader(handle)
        columns = ["x1", "x2", "y1", "y2", "z1", "z2"]
        columns.extend(f"{name}_{opposite(name)}" for name in POOL_NAMES)
        require(next(reader) == columns, "Wrong subcube columns")
        rows = [tuple(map(int, row)) for row in reader]
    submitted = {row[:6]: row[6:] for row in rows}
    axes = list(combinations(LEVELS, 2))
    menu = {(*x, *y, *z) for x, y, z in product(axes, repeat=3)}
    require(len(rows) == len(menu) and submitted.keys() == menu, "Wrong subcube menu")

    totals = Counter()
    for levels, bounds in submitted.items():
        cube = tuple(product(levels[:2], levels[2:4], levels[4:]))
        exact = brute_force_subcube(cube, memberships)
        require(bounds == exact, f"Subcube bounds disagree: {levels}")
        gaps = [levels[i + 1] - levels[i] for i in (0, 2, 4)]
        require(sum(exact) == (4 if gaps == [1, 1, 1] else 8), f"Bad gap control: {levels}")
        totals[sum(exact)] += 1
    return totals


def verify_renamings(memberships, edges):
    labels = tuple(range(5))
    label_triples = tuple(product(labels, repeat=3))
    count = 0
    for levels_by_label in permutations(LEVELS):
        decoded = {
            triple: tuple(levels_by_label[label] for label in triple) for triple in label_triples
        }
        encoded = {point: triple for triple, point in decoded.items()}
        label_pools = {triple: pool_name(point) for triple, point in decoded.items()}
        expected_pools = {encoded[point]: name for point, name in memberships.items()}
        require(label_pools == expected_pools, f"Partition changed: {levels_by_label}")
        label_edges = {
            (a, b) for a, b in combinations(label_triples, 2)
            if label_pools[a] == label_pools[b] and distance_squared(decoded[a], decoded[b]) < 4
        }
        expected_edges = {tuple(sorted((encoded[a], encoded[b]))) for a, b in edges}
        require(label_edges == expected_edges, f"Conflict graph changed: {levels_by_label}")
        count += 1
    return count


def main():
    grid = tuple(product(LEVELS, repeat=3))
    memberships = {point: pool_name(point) for point in grid}
    diagonal_edges = set(unit_cube_diagonals())
    distance_edges = {
        (a, b) for a, b in combinations(grid, 2)
        if memberships[a] == memberships[b] and distance_squared(a, b) < 4
    }
    require(diagonal_edges == distance_edges, "Unit-cube diagonals disagree with distance rule")
    pool_edges = {name: set() for name in POOL_NAMES}
    for a, b in diagonal_edges:
        require(parity(b) == opposite(parity(a)), "Conflict violates bipartition")
        pool_edges[memberships[a]].add((a, b))

    capacities = verify_certificates(grid, memberships, pool_edges)
    totals = verify_subcubes(memberships)
    renaming_count = verify_renamings(memberships, diagonal_edges)
    result = {
        "grid_points": len(grid),
        "conflict_edges": len(diagonal_edges),
        "maximum_by_pool": capacities,
        "summed_maximum": sum(capacities.values()),
        "two_level_subcubes_by_exact_maximum": dict(sorted(totals.items())),
        "two_level_subcube_pool_bounds_verified": 4 * sum(totals.values()),
        "two_level_subcube_subsets_checked": 256 * sum(totals.values()),
        "common_renamings_verified": renaming_count,
    }
    (OUTPUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
