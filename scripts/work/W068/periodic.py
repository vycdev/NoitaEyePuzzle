"""Exhaust primitive short periodic overlap schedules with prefix proofs."""

from collections import Counter
from itertools import product
import json
import random
import time

from closure import analyze
from replay import absolute_clusters, clusters
from screen import SEED, read_input, save, utc

CAP_SECONDS = 120
WIDTHS = (3, 4, 5)


def schedules():
    for period in range(3, 7):
        for pattern in product((1, 2), repeat=period):
            rotations = [pattern[offset:] + pattern[:offset] for offset in range(period)]
            if len(set(rotations)) == period and pattern == min(rotations):
                yield pattern


class BoundaryClosure:
    def __init__(self, label_count):
        self.parent = list(range(4 * label_count))
        self.sizes = [1] * len(self.parent)
        self.history = []

    def root(self, vertex):
        while vertex != self.parent[vertex]:
            vertex = self.parent[vertex]
        return vertex

    def add(self, edges):
        for a, b in edges:
            a = self.root(a)
            b = self.root(b)
            if a == b:
                continue
            if self.sizes[a] < self.sizes[b]:
                a, b = b, a
            self.parent[b] = a
            self.sizes[a] += self.sizes[b]
            self.history.append((a, b))

    def reset(self, mark):
        while len(self.history) > mark:
            a, b = self.history.pop()
            self.parent[b] = b
            self.sizes[a] -= self.sizes[b]

    def signature(self):
        return tuple(self.root(vertex) for vertex in range(len(self.parent)))


def largest_boundary(membership, width):
    offsets = (0, 1, width - 2, width - 1)
    groups = Counter(tuple(membership[index + slot] for slot in offsets)
                     for index in range(0, len(membership), width))
    return max(groups.values())


def distinct_count(membership, width):
    return len({membership[offset:offset + width] for offset in range(0, len(membership), width)})


def primary_options(bodies, labels, schedule):
    body_options = []
    for body in bodies:
        rotations = []
        for phase in range(len(schedule)):
            local = analyze((body,), labels, 4, schedule, (phase,))
            rotations.append([(vertex, root) for vertex, root in enumerate(local.component_vector()) if vertex != root])
        body_options.append(rotations)
    return body_options


def physical_options(bodies, labels, schedule):
    tables = {}
    for width in WIDTHS:
        tables[width] = []
        for body in bodies:
            rotations = []
            for phase in range(len(schedule)):
                vector = absolute_clusters((body,), labels, width, schedule, (phase,))
                rotations.append([(root, vertex) for vertex, root in enumerate(vector) if vertex != root])
            tables[width].append(rotations)
    return tables


def physical_terminal(tables, labels, alphabet, phases):
    result = {}
    biggest = None
    for width in WIDTHS:
        graph = [[] for _ in range(width * len(labels))]
        for options, phase in zip(tables[width], phases):
            for a, b in options[phase]:
                graph[a].append(b)
                graph[b].append(a)
        vector = clusters(graph)
        if width == 5:
            largest = largest_boundary(vector, width)
            assert largest == biggest and distinct_count(vector, width) == len(labels)
            result[width] = largest > alphabet
        elif width == 4:
            biggest = largest_boundary(vector, width)
            result[width] = biggest > 1
        else:
            result[width] = distinct_count(vector, width) < len(labels)
    return result, biggest


def search(bodies, physical, labels, schedule, alphabet, cap_seconds):
    clock = time.perf_counter()
    order = sorted(range(len(bodies)), key=lambda index: -len(bodies[index]))
    bodies = tuple(bodies[index] for index in order)
    physical = tuple(physical[index] for index in order)
    primary = primary_options(bodies, labels, schedule)
    independent = physical_options(physical, labels, schedule)
    period = len(schedule)
    powers = [period ** remaining for remaining in range(len(bodies) + 1)]
    closure = BoundaryClosure(len(labels))
    counts = Counter()
    survivors = {width: 0 for width in WIDTHS}
    terminals = 0
    visited = 0
    max_unresolved = None

    def visit(phases):
        nonlocal terminals, visited, max_unresolved
        visited += 1
        depth = len(phases)
        represented = powers[len(bodies) - depth]
        if time.perf_counter() - clock >= cap_seconds:
            counts["cap"] += represented
            return
        largest = largest_boundary(closure.signature(), 4)
        if largest > alphabet or depth == len(bodies):
            observed, physical_biggest = physical_terminal(independent, labels, alphabet, phases)
            assert physical_biggest == largest and observed[4] == (largest > 1)
            terminals += 1
            for width in WIDTHS:
                survivors[width] += 0 if observed[width] else represented
            if largest > alphabet:
                assert all(observed.values())
                counts["all_three_reject"] += represented
            else:
                counts["evaluated_individually"] += represented
                max_unresolved = max(largest, max_unresolved or 0)
            return
        mark = len(closure.history)
        for phase, edges in enumerate(primary[depth]):
            closure.add(edges)
            visit(phases + (phase,))
            closure.reset(mark)

    visit(())
    assert sum(counts.values()) == powers[-1]
    return {"schedule": "".join(map(str, schedule)), "planned_choices": powers[-1],
            "counts": counts, "survivors": survivors, "visited_prefixes": visited,
            "physically_replayed_terminals": terminals, "max_unresolved_width5_cohort": max_unresolved,
            "seconds": time.perf_counter() - clock}


def verify_cycle_plant(width, schedule, rng):
    period = len(schedule)
    count = (82 // period) * period
    starts = [0]
    for index in range(count):
        starts.append(starts[-1] + width - schedule[index % period])
    source_length = starts.pop()
    for _ in range(100):
        source = tuple(rng.randrange(30) for _ in range(source_length))
        repeated = source + source[:width - 1]
        book = [repeated[start:start + width] for start in starts]
        if len(set(book)) == count:
            break
    else:
        raise AssertionError("could not plant a distinct cycle")
    starts_at = rng.sample(range(count), 8)
    phases = tuple(offset % period for offset in starts_at)
    bodies = []
    for index, offset in enumerate(starts_at):
        body = tuple((offset + position) % count for position in range(90 + index))
        if len(book) < 83:
            last = book[body[-1]]
            new = next(last[:-1] + (letter,) for letter in range(30) if last[:-1] + (letter,) not in book)
            body = body[:-1] + (len(book),)
            book.append(new)
        bodies.append(body)
    assert len(set(book)) == 83 and set().union(*map(set, bodies)) == set(range(83))
    for body, phase in zip(bodies, phases):
        for cell, (a, b) in enumerate(zip(body, body[1:])):
            overlap = schedule[(cell + phase) % period]
            assert book[a][-overlap:] == book[b][:overlap]
    vector = absolute_clusters(bodies, tuple(range(83)), width, schedule, phases)
    assert distinct_count(vector, width) == 83
    if width == 5:
        assert largest_boundary(vector, width) <= 30


def tiny_controls(menu):
    rng = random.Random(SEED + 6)
    labels = tuple(range(5))
    checked = 0
    for _ in range(8):
        bodies = [tuple(rng.choice(labels) for _ in range(rng.randrange(6, 12))) for _ in range(3)]
        for schedule in menu:
            answer = search(bodies, bodies, labels, schedule, 2, float("inf"))
            exhaustive = Counter()
            for phases in product(range(len(schedule)), repeat=len(bodies)):
                for width in WIDTHS:
                    vector = absolute_clusters(bodies, labels, width, schedule, phases)
                    valid = largest_boundary(vector, width) <= 2 if width == 5 else distinct_count(vector, width) == len(labels)
                    exhaustive[width] += valid
                checked += 1
            assert answer["survivors"] == dict(exhaustive)
    for schedule in menu:
        for width in WIDTHS:
            verify_cycle_plant(width, schedule, rng)
    return {"seed": SEED + 6, "synthetic_phase_sets": checked,
            "literal_width_checks": checked * 3, "full_inventory_plants": len(menu) * len(WIDTHS)}


def main():
    start = utc()
    clock = time.perf_counter()
    menu = tuple(schedules())
    assert Counter(map(len, menu)) == {3: 2, 4: 3, 5: 6, 6: 9}
    controls = tiny_controls(menu)
    print(json.dumps(controls, sort_keys=True), flush=True)
    bodies, physical = read_input()
    runs = []
    for schedule in menu:
        result = search(bodies, physical, tuple(range(83)), schedule, 30, CAP_SECONDS)
        runs.append(result)
        print(json.dumps(result, sort_keys=True), flush=True)
    result = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - clock,
              "search_cap_seconds_per_schedule": CAP_SECONDS, "controls": controls, "schedules": runs}
    save("periodic.json", result)


if __name__ == "__main__":
    main()
