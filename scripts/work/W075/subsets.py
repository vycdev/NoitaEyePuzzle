"""Publish a small obstruction and an explicit three-chart subset witness."""

import json
from collections import deque
from itertools import combinations, product
from math import comb
from time import process_time

from run import load_eye, save
from triangles import RESULTS, TRIANGLE, complete, equality_components
from verify import replay


def collision_path(arrows):
    adjacency = [[] for _ in range(3 * 83)]
    for (a, b), contents in zip(TRIANGLE, arrows):
        for x, y in contents:
            i, j = 83 * a + x, 83 * b + y
            adjacency[i].append(j)
            adjacency[j].append(i)
    paths = []
    for start in range(len(adjacency)):
        parents = {start: None}
        pending = deque([start])
        while pending:
            node = pending.popleft()
            if node // 83 == start // 83 and node != start:
                path = [node]
                while parents[path[-1]] is not None:
                    path.append(parents[path[-1]])
                paths.append(tuple(divmod(i, 83) for i in reversed(path)))
                break
            for other in adjacency[node]:
                if other not in parents:
                    parents[other] = node
                    pending.append(other)
    return min(paths, key=lambda path: (len(path), path))


def replay_path(arrows, path):
    by_slot = dict(zip(TRIANGLE, map(set, arrows)))
    assert path[0][0] == path[-1][0] and path[0][1] != path[-1][1]
    for (a, x), (b, y) in zip(path, path[1:]):
        assert ((x, y) in by_slot[(a, b)] if (a, b) in by_slot
                else (y, x) in by_slot[(b, a)])


def main():
    start = process_time()
    maps, hashes = load_eye()
    certificate = json.loads((RESULTS / "triangles.json").read_text())
    forward = json.loads((RESULTS / "eye_three.json").read_text())["ordered_pair_certificate"]
    reverse = json.loads((RESULTS / "reverse_pairs.json").read_text())
    assert not forward["compatible"] and all(forward["nonidentity"])
    assert not reverse["inverse_compatible_unions"]
    good = {tuple(row["maps"]): row["flipped"] for row in certificate["triples"]}
    positive = min(good)
    negative = next(triple for triple in combinations(range(len(maps)), 3) if triple not in good)
    paths = []
    for flips in product(range(2), repeat=3):
        directed = [tuple((y, x) for x, y in maps[i]) if flip else maps[i]
                    for i, flip in zip(negative, flips)]
        path = collision_path(directed)
        replay_path(directed, path)
        paths.append({"flipped": flips, "chart_label_path": path})

    flips = good[positive][0]
    originals = [maps[i] for i in positive]
    directed = [tuple((y, x) for x, y in arrows) if flip else arrows for arrows, flip in zip(originals, flips)]
    charts = complete(83, equality_components(83, directed))
    pairs = [pair[::-1] if flip else pair for pair, flip in zip(TRIANGLE, flips)]
    witness = {"charts": charts, "pairs": pairs}
    checked = replay(83, originals, witness)
    result = {"input_sha256": hashes, "three_map_subsets": comb(len(maps), 3),
              "feasible_triples": len(good), "infeasible_triples": comb(len(maps), 3) - len(good),
              "max_maps_with_three_charts": 3, "minimum_maps_to_omit": len(maps) - 3,
              "infeasible_example": {"maps": negative, "collision_paths": paths},
              "feasible_example": {"maps": positive, "replayed_arrows": checked, "witness": witness},
              "cpu_s": process_time() - start}
    save("three_chart_subsets.json", result)
    print(f"{len(good)}/{result['three_map_subsets']} feasible triples. "
          f"Positive {positive}, {checked} arrows; negative {negative}, {len(paths)} orientation proofs.")


if __name__ == "__main__":
    main()
