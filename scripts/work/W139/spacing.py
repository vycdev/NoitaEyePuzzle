"""Count and sample the fixed-bank W117 spacing DAG with exact integers."""

from itertools import combinations, product
from math import prod
from pathlib import Path
import sys

W117 = Path(__file__).resolve().parents[1] / "W117"
sys.path.insert(0, str(W117))
from bank_pair import exit_edges, mask_conflict
from fixed_j import certificate as fixed_j_certificate


class SpacingDAG:
    """An edge is one W117 run. Link overlapping edges by their J possibilities."""

    def __init__(self, glyphs, capacity):
        self.terminal = len(glyphs) + 1
        self.digit_width = self.terminal
        self.digit_mask = (1 << self.digit_width) - 1
        self.edges = exit_edges(glyphs, capacity, "B")

    def options(self, start, middle):
        """For each following node give a bit mask of the incoming banks it allows."""
        if start == middle == 0:
            return [(end, 3) for end in self.edges[0]]
        (a, b), _ = self.edges[start][middle]
        return [
            (end, bool(a & j) | (bool(b & j) << 1))
            for end, (_, j) in self.edges[middle].items()
        ]

    def menu(self, route):
        return CountedPaths(self, route)


class CountedPaths:
    """Suffix counts for one route, or for the intersection of both routes."""

    def __init__(self, dag, route):
        self.dag = dag
        self.route = route
        terminal, width = dag.terminal, dag.digit_width
        # Each coefficient is bounded by the number of subsets of a body, so
        # packed addition cannot carry into the next separator-count digit.
        weights = [{} for _ in range(terminal + 1)]
        for middle in range(terminal - 1, 0, -1):
            weights[middle][terminal] = 1
            for start in range(middle):
                if middle not in dag.edges[start]:
                    continue
                total = sum(
                    weights[middle][end] << (width if end != terminal else 0)
                    for end, supported in dag.options(start, middle)
                    if supported & route == route
                )
                weights[start][middle] = total
        weights[0][terminal] = 1
        self.weights = weights

    def choices(self, start, middle, remaining):
        if middle == self.dag.terminal:
            return
        for end, supported in self.dag.options(start, middle):
            count = remaining - (end != self.dag.terminal)
            if count >= 0 and supported & self.route == self.route:
                ways = self.weights[middle][end] >> (count * self.dag.digit_width)
                if ways & self.dag.digit_mask:
                    yield end, count, ways & self.dag.digit_mask

    def population(self, count):
        return sum(ways for _, _, ways in self.choices(0, 0, count))

    def unrank(self, count, rank):
        start = middle = 0
        mask = []
        while middle != self.dag.terminal:
            for end, remaining, ways in self.choices(start, middle, count):
                if rank < ways:
                    start, middle, count = middle, end, remaining
                    if end != self.dag.terminal:
                        mask.append(end - 1)
                    break
                rank -= ways
            else:
                raise ValueError("mask rank outside spacing population")
        assert rank == 0 and count == 0
        return tuple(mask)


def routes_for_mask(bodies, masks, capacity):
    return sum(
        1 << route
        for route, bank in enumerate("AB")
        if all(mask_conflict(glyphs, mask, capacity, bank, "B") is None
               for glyphs, mask in zip(bodies, masks))
    )


def packet_decoys(bodies, truth, capacity, rng, limit=12, proposals_cap=10000):
    dags = [SpacingDAG(glyphs, capacity) for glyphs in bodies]
    counts = [len(mask) for mask in truth]
    menus = [[dag.menu(route) for dag in dags] for route in (1, 2, 3)]
    sizes = [[menu.population(count) for menu, count in zip(group, counts)] for group in menus]
    a, b, both = map(prod, sizes)
    population = a + b - both
    assert population >= 1 and routes_for_mask(bodies, truth, capacity)
    wanted = min(limit, population - 1)
    decoys = []
    used = {truth}
    attempts = 0
    while len(decoys) < wanted and attempts < proposals_cap:
        attempts += 1
        route = int(rng.randrange(a + b) >= a)
        mask = tuple(
            menu.unrank(count, rng.randrange(size))
            for menu, count, size in zip(menus[route], counts, sizes[route])
        )
        if mask in used:
            continue
        routes = routes_for_mask(bodies, mask, capacity)
        assert routes & (1 << route)
        if routes == 3 and rng.randrange(2):
            continue
        used.add(mask)
        decoys.append(mask)
    return decoys, {
        "population": str(population), "route_populations": list(map(str, (a, b, both))),
        "proposals": attempts, "available_wrong": str(population - 1),
        "decoys_drawn": len(decoys), "proposal_cap": len(decoys) < wanted,
    }


def audit_paths():
    """Compare every counted path and rank with literal W117 fixed-bank replay."""
    cases = 0
    sequence_count = 0
    for width in range(6):
        for glyphs in product(range(3), repeat=width):
            sequence_count += 1
            dag = SpacingDAG(glyphs, 1)
            menus = [dag.menu(route) for route in (1, 2, 3)]
            for count in range(width + 1):
                expected = [[], [], []]
                for mask in combinations(range(width), count):
                    legal = routes_for_mask([glyphs], [mask], 1)
                    for route in (1, 2, 3):
                        if legal & route == route:
                            expected[route - 1].append(mask)
                    cases += 1
                for index, menu in enumerate(menus):
                    population = menu.population(count)
                    assert population == len(expected[index])
                    assert [menu.unrank(count, rank) for rank in range(population)] == expected[index]
    # The first repeating pair forces a hit in {0,1,2,3}, the second in {4,5,6,7}.
    # Their disjoint labels rule out a single fixed J card. A positive control
    # requires the same J glyph in both intervals.
    negative = (0, 1, 2, 0, 3, 4, 5, 3)
    positive = (0, 1, 2, 0, 3, 4, 2, 3)
    assert fixed_j_certificate(negative)
    assert fixed_j_certificate(positive) is None
    return {"sequences": sequence_count, "partitions": cases, "route_arms": 3,
            "fixed_j_invariant_controls": 2}
