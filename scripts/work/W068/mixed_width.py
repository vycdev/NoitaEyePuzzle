"""Exact alphabet capacity for the mixed {3,4,5}-length relaxation."""

from collections import Counter
from itertools import product
import json
import time

from closure import analyze
from replay import clusters
from screen import SCHEDULE, read_input, save, utc


def merge_roles(word, first, second):
    representative = min(first, second)
    return tuple(representative if role in (first, second) else role for role in word)


def minimum(words):
    counts = Counter(words)
    biggest = max(counts, key=counts.get)
    g = counts[biggest]
    merged = Counter(merge_roles(word, biggest[1], biggest[2]) for word in words)
    after = merged[merge_roles(biggest, biggest[1], biggest[2])]
    # The existence proof reserves one color per outside-label inequality if needed.
    candidates = g - 2 if after == g else g - 1
    assert len(words) - g <= candidates
    if len(words) > g:
        assert len(words) - g + 1 <= candidates
    return g, after, candidates


def literal_minimum(words):
    for alphabet in range(1, len(words) + 1):
        classes = 1 + max(role for word in words for role in word)
        for names in product(range(alphabet), repeat=classes):
            signatures = Counter(tuple(names[role] for role in word) for word in words)
            valid = True
            for (head0, head1, tail0, tail1), multiplicity in signatures.items():
                available = {(head0, head1, tail0, tail1)}
                if head1 == tail0:
                    available.add((head0, head1, tail1))
                for center in range(alphabet):
                    available.add((head0, head1, center, tail0, tail1))
                if len(available) < multiplicity:
                    valid = False
                    break
            if valid:
                return alphabet
    raise AssertionError("literal construction failed")


def controls():
    instances = [
        [(0, 0, 0, 0)] * 4,
        [(0, 0, 0, 0)] * 5,
        [(0, 1, 1, 2)] * 5 + [(0, 2, 1, 2)],
        [(0, 1, 2, 0)] * 5 + [(0, 2, 2, 0)],
        [(0, 1, 2, 0)] * 6 + [(2, 1, 2, 0), (1, 1, 2, 0)],
        [(1, 0, 2, 1)] * 6 + [(1, 2, 2, 1), (0, 0, 0, 1)],
    ]
    report = []
    for instance in instances:
        g, after, k = minimum(instance)
        exact = literal_minimum(instance)
        assert k == exact
        report.append({"labels": len(instance), "largest": g, "after_merge": after, "literal_min_k": exact})
    return report


def physical_mixed_clusters(bodies, narrow_label, label_count, phases):
    graph = [[] for _ in range(4 * label_count)]
    for body, phase in zip(bodies, phases):
        seen_by_position = {}
        position = 0
        for cell, label in enumerate(body):
            roles = ((0,), (1, 2), (3,)) if label == narrow_label else ((0,), (1,), (2,), (3,))
            for i, subroles in enumerate(roles):
                for role in subroles:
                    vertex = 4 * label + role
                    matching = seen_by_position.setdefault(position + i, vertex)
                    graph[vertex].append(matching)
                    graph[matching].append(vertex)
            position += len(roles) - (1 if (cell + phase) % 2 == 0 else 2)
    return clusters(graph)


def main():
    start = utc()
    clock = time.perf_counter()
    exact_controls = controls()
    numeric, physical = read_input()
    labels = tuple(range(83))
    histogram = Counter()
    sizes = Counter()
    results = []
    for mask in range(256):
        phases = tuple((mask >> index) & 1 for index in range(len(numeric)))
        vector = analyze(numeric, labels, 4, SCHEDULE, phases).component_vector()
        words = [vector[start:start + 4] for start in range(0, len(vector), 4)]
        g, after, k = minimum(words)
        leading = max(Counter(words), key=Counter(words).get)
        chosen = words.index(leading)
        physical_vector = physical_mixed_clusters(physical, chosen, len(labels), phases)
        merged = tuple(role for word in words for role in merge_roles(word, leading[1], leading[2]))
        assert physical_vector == merged
        histogram[k] += 1
        sizes[after - g] += 1
        results.append({"phase_mask": mask, "largest": g, "after_merge": after, "min_k": k})
    report = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - clock,
              "literal_controls": exact_controls, "minimum_alphabet_histogram": histogram,
              "growth_histogram": sizes, "physical_partitions": len(results), "phase_results": results}
    save("mixed_width.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "phase_results"}, sort_keys=True))


if __name__ == "__main__":
    main()
