"""Construct matching bounds on the abstract PAM5 grid and its subcubes."""

import csv
import json
from itertools import combinations, product
from pathlib import Path


LEVELS = tuple(range(-2, 3))
OUTPUT = Path("results/work/W040")


def build_classes(points):
    classes = [[] for _ in range(8)]
    for point in points:
        x, y, z = (coordinate % 2 for coordinate in point)
        classes[4 * x + 2 * y + z].append(point)
    return classes


def match_pool(first, second):
    neighbors = {
        point: [
            other for other in second
            if sum((a - b) ** 2 for a, b in zip(point, other)) < 4
        ]
        for point in first
    }
    owners = {}

    def augment(point, visited):
        for other in neighbors[point]:
            if other in visited:
                continue
            visited.add(other)
            if other not in owners or augment(owners[other], visited):
                owners[other] = point
                return True
        return False

    for point in first:
        augment(point, set())
    matching = sorted((point, other) for other, point in owners.items())
    return sum(map(len, neighbors.values())), matching


def solve_grid(points):
    classes = build_classes(points)
    pools = []
    for mask in range(4):
        complement = 7 ^ mask
        first, second = classes[mask], classes[complement]
        edge_count, matching = match_pool(first, second)
        pools.append({
            "parity_classes": [f"{mask:03b}", f"{complement:03b}"],
            "class_sizes": [len(first), len(second)],
            "conflict_edges": edge_count,
            "matching": matching,
            "upper_bound": len(first) + len(second) - len(matching),
            "independent_witness": max((first, second), key=len),
        })
    return pools


def main():
    pools = solve_grid(product(LEVELS, repeat=3))
    (OUTPUT / "certificate.json").write_text(json.dumps(pools, indent=2) + "\n")

    level_pairs = list(combinations(LEVELS, 2))
    with (OUTPUT / "subcubes.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow((
            "x1", "x2", "y1", "y2", "z1", "z2",
            "000_111", "001_110", "010_101", "011_100",
        ))
        for x, y, z in product(level_pairs, repeat=3):
            bounds = [pool["upper_bound"] for pool in solve_grid(product(x, y, z))]
            writer.writerow((*x, *y, *z, *bounds))


if __name__ == "__main__":
    main()
