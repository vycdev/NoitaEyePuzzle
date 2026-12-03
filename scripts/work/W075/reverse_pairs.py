"""Bound the number of unordered chart pairs, with a fixed-support null."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import process_time
import random

from run import control_packets, load_eye, save
from verify import conflict, ordered_pair_certificate


def largest_matching(size, edges):
    adjacency = [0] * size
    for a, b in edges:
        adjacency[a] |= 1 << b
        adjacency[b] |= 1 << a

    @lru_cache(maxsize=None)
    def search(remaining):
        if not remaining:
            return ()
        first = remaining & -remaining
        a = first.bit_length() - 1
        rest = remaining ^ first
        best = search(rest)
        eligible = adjacency[a] & rest
        while eligible:
            partner = eligible & -eligible
            b = partner.bit_length() - 1
            candidate = ((a, b),) + search(rest ^ partner)
            if len(candidate) > len(best):
                best = candidate
            eligible ^= partner
        return best

    return search((1 << size) - 1)


def reverse_edges(maps, save_conflicts=False):
    inverses = [tuple((y, x) for x, y in arrows) for arrows in maps]
    edges, conflicts = [], []
    for a, b in combinations(range(len(maps)), 2):
        obstruction = conflict(maps[a], inverses[b])
        if obstruction is None:
            edges.append((a, b))
        elif save_conflicts:
            conflicts.append({"maps": [a, b], "arrows_with_second_inverted": obstruction})
    return edges, conflicts


def independent_matching(edges):
    """Exhaustive subsets of edges within each connected component."""
    pending = set(edges)
    size = 0
    while pending:
        component = {pending.pop()}
        vertices = set(next(iter(component)))
        while touching := {edge for edge in pending if vertices.intersection(edge)}:
            pending -= touching
            component |= touching
            vertices.update(vertex for edge in touching for vertex in edge)
        for count in range(len(vertices) // 2, 0, -1):
            if any(len({v for edge in group for v in edge}) == 2 * count
                   for group in combinations(sorted(component), count)):
                size += count
                break
    return size


def verify_edges(maps, expected):
    independent = []
    for a, b in combinations(range(len(maps)), 2):
        union = set(maps[a]) | {(y, x) for x, y in maps[b]}
        if len(union) == len(dict(union)) == len({y for x, y in union}):
            independent.append((a, b))
    assert independent == expected
    return independent_matching(independent)


def main():
    start = process_time()
    graph_edges = list(combinations(range(4), 2))
    for size in range(len(graph_edges) + 1):
        for graph in combinations(graph_edges, size):
            assert len(largest_matching(4, graph)) == independent_matching(graph)
    _, pairs, positive, negative = control_packets()
    controls = []
    for maps in (positive, negative):
        edges, _ = reverse_edges(maps)
        matching = largest_matching(len(maps), edges)
        assert len(matching) == verify_edges(maps, edges)
        controls.append({"compatible_pairs": len(edges), "matching_size": len(matching)})
    assert all((a, b) in reverse_edges(positive)[0]
               for a, b in combinations(range(len(pairs)), 2) if pairs[a] == pairs[b][::-1])
    assert controls[0]["matching_size"] == len(positive) // 2
    assert controls[1]["matching_size"] == 0

    maps, input_sha256 = load_eye()
    forward = ordered_pair_certificate(maps)
    assert not forward["compatible"] and all(forward["nonidentity"])
    edges, conflicts = reverse_edges(maps, save_conflicts=True)
    matching = largest_matching(len(maps), edges)
    assert len(matching) == verify_edges(maps, edges)
    needed = len(maps) - len(matching)
    minimum = next(k for k in range(1, len(maps) + 2) if k * (k - 1) // 2 >= needed)
    compatible_unions = [{"maps": [a, b], "arrows": sorted(set(maps[a]) | {(y, x) for x, y in maps[b]})}
                         for a, b in edges]

    rng = random.Random(75084)
    null = Counter()
    null_forward_conflicts = Counter()
    for trial in range(1024):
        shuffled = []
        for arrows in maps:
            xs, ys = tuple(zip(*arrows))
            shuffled.append(tuple(zip(xs, rng.sample(sorted(ys), len(ys)))))
        shuffled_edges, _ = reverse_edges(shuffled)
        score = len(largest_matching(len(maps), shuffled_edges))
        if trial < 16:
            assert score == verify_edges(shuffled, shuffled_edges)
        null[score] += 1
        null_forward_conflicts[len(ordered_pair_certificate(shuffled)["conflicts"])] += 1
    rank = (1 + sum(count for score, count in null.items() if score >= len(matching))) / 1025
    receipt = {"input_sha256": input_sha256, "controls": controls, "finite_graph_controls": 64,
               "inverse_compatible_unions": compatible_unions, "reverse_conflicts": conflicts,
               "largest_matching": matching, "minimum_unordered_pairs": needed, "minimum_charts": minimum,
               "null": {"seed": 75084, "sets": 1024, "menu_size": 1, "right_tail_p": rank,
                        "matching_size_counts": dict(null), "forward_conflict_counts": dict(null_forward_conflicts)},
               "cpu_s": process_time() - start}
    save("reverse_pairs.json", receipt)
    print(f"Eye M={len(matching)} ({len(edges)} compatible pairs), charts ≥{minimum}. "
          f"Null {dict(null)}, p={rank:.6f}; {receipt['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    main()
