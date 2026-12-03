"""Prove width-five capacity of the two remaining book settings by degeneracy."""

from collections import Counter
from heapq import heapify, heappop, heappush
from itertools import combinations, permutations, product
import json
import random
import time

from book_partitions import ALPHABET, boundary_status, classify_partitions, literal_feasibility
from replay import absolute_clusters
from screen import OUTPUT, SCHEDULE, SEED, read_input, save, utc

ORDERS = tuple(permutations(range(4)))


def inequality_graph(words, order):
    graph = {coordinate: set() for word in words for coordinate in word}
    for first, second in combinations(words, 2):
        coordinate = next(index for index in order if first[index] != second[index])
        a, b = first[coordinate], second[coordinate]
        graph[a].add(b)
        graph[b].add(a)
    return graph


def peeling(graph):
    degree = {vertex: len(neighbors) for vertex, neighbors in graph.items()}
    heap = [(value, vertex) for vertex, value in degree.items()]
    heapify(heap)
    ordered = []
    largest = 0
    while heap:
        d, vertex = heappop(heap)
        if degree.get(vertex) != d:
            continue
        largest = max(largest, d)
        ordered.append(vertex)
        del degree[vertex]
        for neighbor in graph[vertex]:
            if neighbor in degree:
                degree[neighbor] -= 1
                heappush(heap, (degree[neighbor], neighbor))
    assert len(ordered) == len(graph)
    return largest, ordered


def verify(words, graph, width, order):
    remaining = set(graph)
    measured = 0
    for vertex in order:
        assert vertex in remaining
        choices = sum(other in remaining for other in graph[vertex])
        assert choices == min(len(graph[key] & remaining) for key in remaining)
        measured = max(measured, choices)
        remaining.remove(vertex)
    assert measured == width and not remaining
    pairs = 0
    for a, b in combinations(words, 2):
        assert any(y in graph[x] for x, y in zip(a, b))
        pairs += 1
    return pairs


def certified(signatures, alphabet):
    counts = Counter(signatures)
    if max(counts.values()) > alphabet:
        return False, None
    unique = tuple(counts)
    degrees = []
    pair_checks = 0
    for priority in ORDERS:
        graph = inequality_graph(unique, priority)
        width, eliminate = peeling(graph)
        pair_checks += verify(unique, graph, width, eliminate)
        degrees.append(width)
    return min(degrees) < alphabet, {"degrees": degrees, "pair_checks": pair_checks}


def main():
    start = utc()
    wall = time.perf_counter()
    rng = random.Random(SEED + 5)
    literal_sat = 0
    certified_tiny = 0
    for _ in range(128):
        count, k, roots = rng.randrange(2, 8), rng.choice((2, 3)), rng.randrange(1, 7)
        signatures = [tuple(rng.randrange(roots) for _ in range(4)) for _ in range(count)]
        proof, _ = certified(signatures, k)
        literal = literal_feasibility(signatures, k)
        assert not proof or literal
        literal_sat += literal
        certified_tiny += proof
    raw = json.loads((OUTPUT / "book_partitions.json").read_text(encoding="utf-8"))["groups"]["5"]
    counts = {int(mask): Counter(value) for mask, value in raw.items()}
    _, physical = read_input()
    refinements = []
    for subset, table in counts.items():
        if not table["undecided"]:
            continue
        active = [body for index, body in enumerate(physical) if subset & (1 << index)]
        initial = table["undecided"]
        examined = 0
        for phase in product(range(2), repeat=len(active)):
            members = absolute_clusters(active, tuple(range(83)), 5, SCHEDULE, phase)
            before = [members[i:i + 2] + members[i + 3:i + 5] for i in range(0, len(members), 5)]
            if boundary_status(before, ALPHABET) != "undecided":
                continue
            examined += 1
            proof, evidence = certified(before, ALPHABET)
            refinements.append({"subset_mask": subset, "proved": proof,
                                "largest_boundary": max(Counter(before).values()), **evidence})
            if proof:
                table["undecided"] -= 1
                table["proved"] += 1
        assert examined == initial
    assert len(refinements) == 2
    report = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - wall,
              "control_seed": SEED + 5, "tiny_settings": 128, "tiny_literal_sat": literal_sat,
              "tiny_certified": certified_tiny, "eye_refinements": refinements,
              "updated_width5": classify_partitions(counts, 5)}
    save("refine_books.json", report)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
