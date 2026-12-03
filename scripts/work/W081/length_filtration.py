"""Audit the minimum length profile of complete positive return presentations."""

from collections import Counter, deque
from itertools import permutations, product as grid
from time import perf_counter

from coverage_audit import AUDIT_MENUS, independent_trees
from orbit_coverage import TINY_KEYS
from reader_returns import GENERATED, RESULTS, read, utc, write
from replay import accepts, prefix_congruence, product


def edge_profile(key):
    rows, outward, inward, _, _ = independent_trees(key)
    witnesses = {}
    for site, prefix in outward.items():
        for label, destination in enumerate(rows[site]):
            witnesses[site, label] = (*prefix, label, *inward[destination])
    return witnesses


def check_subgraph(graph, key, expected):
    images = {0: 0}
    queue = deque([0])
    positive = set()
    while queue:
        vertex = queue.popleft()
        for label, action in enumerate(key):
            next_vertex = graph.get((vertex, label))
            if next_vertex is None:
                continue
            image = action[images[vertex]]
            positive.add((images[vertex], label))
            if next_vertex in images:
                assert images[next_vertex] == image
            else:
                images[next_vertex] = image
                queue.append(next_vertex)
    assert len(images) == len(set(images.values()))
    assert sum(label >= 0 for _, label in graph) == len(expected)
    assert positive == expected
    return len(images)


def exhaustive_words(key, cutoff, graph):
    """Enumerate short loops directly, then compare their traversed edge union."""
    edges = set()
    checked = 0
    for length in range(1, cutoff + 1):
        for word in grid(range(len(key)), repeat=length):
            true = product(word, key)[0] == 0
            assert accepts(graph, word) == true
            checked += 1
            if true:
                site = 0
                for label in word:
                    edges.add((site, label))
                    site = key[label][site]
    return edges, checked


def audit(key, enumerate_all=False):
    edges = edge_profile(key)
    critical = max(map(len, edges.values()))
    rank = len(set(edges.values()))
    curve = []
    checked = 0
    previous = None
    for cutoff in range(critical + 1):
        visible = {edge for edge, word in edges.items() if len(word) <= cutoff}
        words = set(edges[edge] for edge in visible)
        if previous != visible:
            graph = prefix_congruence(sorted(words))
            vertices = check_subgraph(graph, key, visible)
        if enumerate_all:
            traversed, count = exhaustive_words(key, cutoff, graph)
            assert traversed == visible
            checked += count
        cycle_rank = len(visible) - vertices + 1
        assert cycle_rank == len(words)
        curve.append(cycle_rank)
        previous = visible
    lower_bound = sum(rank - have for have in curve)
    assert sum(map(len, set(edges.values()))) == lower_bound
    return {"critical": critical, "rank": rank, "minimum_characters": lower_bound,
            "ranks_by_max_length": curve, "brute_word_checks": checked}


def main():
    start = perf_counter()
    small = {}
    for degree, actions in AUDIT_MENUS:
        permutations_at_size = list(permutations(range(degree)))
        case_counts = Counter()
        for key in grid(permutations_at_size, repeat=actions):
            outcome = audit(key)
            case_counts["keys"] += 1
            case_counts["cutoffs"] += len(outcome["ranks_by_max_length"])
        small[f"{degree}x{actions}"] = dict(case_counts)
        print(degree, actions, case_counts, flush=True)
    full = [audit(packet["key"]) for packet in read(GENERATED / "orbit_coverage_full.json")]
    tiny = [audit(key, enumerate_all=True) for key in TINY_KEYS]
    output = {"written_utc": utc(), "seconds": perf_counter() - start, "small": small,
              "full": full, "direct_tiny": tiny}
    write(RESULTS / "length_filtration.json", output)


if __name__ == "__main__":
    main()
