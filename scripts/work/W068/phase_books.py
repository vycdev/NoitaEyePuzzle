"""Check two shared codebooks used on alternating token phases."""

from collections import Counter, defaultdict
from itertools import permutations, product
import json
from math import isqrt
import random
import time

from closure import analyze
from refine_books import inequality_graph, peeling, verify
from replay import absolute_clusters
from screen import SCHEDULE, SEED, cyclic_plant, read_input, save, utc

ORDERS = tuple(permutations(range(3)))


def chart_labels(bodies, phases, n):
    return [tuple(label + n * ((cell + phase) & 1) for cell, label in enumerate(body))
            for body, phase in zip(bodies, phases)]


def physical_labels(bodies, phases, n):
    result = []
    for body, start in zip(bodies, phases):
        physical_read = []
        offset = n if start else 0
        for label in body:
            physical_read.append(label + offset)
            offset = n - offset
        result.append(tuple(physical_read))
    return result


def constrained_words(vector, width, n):
    roles = ((0, 1, width - 1), (0, width - 2, width - 1))
    sizes = Counter(vector)
    results = []
    for phase in range(2):
        words = []
        for label in range(n):
            base = (phase * n + label) * width
            words.append(tuple(vector[base + coord] for coord in roles[phase]))
            assert all(sizes[vector[base + coord]] == 1 for coord in range(width) if coord not in roles[phase])
        results.append(words)
    return results


def least_degeneracy(chart_words):
    unique = [tuple(dict.fromkeys(chart)) for chart in chart_words]
    result = float("inf")
    for priority in ORDERS:
        combined = defaultdict(set)
        for chart in unique:
            for vertex, neighbors in inequality_graph(chart, priority).items():
                combined[vertex].update(neighbors)
        degree, order = peeling(combined)
        for chart in unique:
            verify(chart, combined, degree, order)
        result = min(result, degree)
    return result


def literal_small(bodies, phases, width):
    words = tuple(product(range(2), repeat=width))
    pairs = tuple(permutations(words, 2))
    equations = {(left, right, 1 + ((clock + phase) % 2))
                 for body, phase in zip(bodies, phases)
                 for clock, (left, right) in enumerate(zip(body, body[1:]))}
    for zero in pairs:
        for one in pairs:
            if all((zero[a][-1:] == one[b][:1] if r == 1 else one[a][-2:] == zero[b][:2])
                   for a, b, r in equations):
                return True
    return False


def controls():
    rng = random.Random(SEED + 10)
    count = 0
    for _ in range(48):
        bodies = [tuple(rng.randrange(2) for _ in range(rng.randrange(3, 10))) for _ in range(2)]
        phases = tuple(rng.randrange(2) for _ in bodies)
        mapped = physical_labels(bodies, phases, 2)
        for width in (3, 4, 5):
            vector = absolute_clusters(mapped, tuple(range(4)), width, SCHEDULE, phases)
            words = [vector[start:start + width] for start in range(0, len(vector), width)]
            predicted = len(set(words[:2])) == 2 and len(set(words[2:])) == 2
            assert predicted == literal_small(bodies, phases, width)
            count += 1
    for width in (3, 4, 5):
        for _ in range(2):
            bodies, book, phases, _ = cyclic_plant(width, rng)
            physical = physical_labels(bodies, phases, 83)
            vector = absolute_clusters(physical, tuple(range(166)), width, SCHEDULE, phases)
            assert len(book) == 83
            assert all(len({vector[label * width:(label + 1) * width] for label in chart}) == 83
                       for chart in (range(83), range(83, 166)))
    return {"seed": SEED + 10, "tiny_literal_phase_book_settings": count, "full_inventory_plants": 6}


def main():
    start = utc()
    begin = time.perf_counter()
    control_report = controls()
    bodies, physical = read_input()
    n = 83
    labels = tuple(range(2 * n))
    histograms = {width: Counter() for width in (3, 4, 5)}
    rows = []
    for mask in range(256):
        phases = tuple((mask >> index) & 1 for index in range(len(bodies)))
        mapped = chart_labels(bodies, phases, n)
        independent = physical_labels(physical, phases, n)
        record = {"phase_mask": mask}
        constraint_degree = None
        previous = None
        for width in (3, 4, 5):
            vector = analyze(mapped, labels, width, SCHEDULE, phases).component_vector()
            assert vector == absolute_clusters(independent, labels, width, SCHEDULE, phases)
            if width == 3:
                words = [vector[start:start + width] for start in range(0, len(vector), width)]
                distinct = [len(set(words[:n])), len(set(words[n:]))]
                histograms[3][f"{distinct[0]}_{distinct[1]}"] += 1
                record["3"] = {"distinct_signatures_by_chart": distinct}
                continue
            chart_words = constrained_words(vector, width, n)
            sizes = [max(Counter(words).values()) for words in chart_words]
            if width == 4:
                constraint_degree = least_degeneracy(chart_words)
                previous = sizes
            else:
                assert sizes == previous
            largest = max(sizes)
            lower = largest if width == 4 else 1 + isqrt(largest - 1)
            upper = min(83 if width == 4 else 10, max(lower, constraint_degree + 1))
            histograms[width][f"{lower}_{upper}"] += 1
            record[str(width)] = {"largest_cohorts": sizes, "minimum_alphabet_interval": [lower, upper],
                                  "inequality_graph_min_degeneracy": constraint_degree}
        rows.append(record)
    report = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - begin,
              "controls": control_report, "physical_partitions": 3 * len(rows),
              "histograms": histograms, "phase_rows": rows}
    save("phase_books.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "phase_rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
