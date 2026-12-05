"""Exact supplied-chart feasibility and independent forward-bank replay."""

from collections import Counter
from functools import reduce
from itertools import product
from operator import and_
from pathlib import Path
import sys
from time import process_time

W395 = Path(__file__).resolve().parents[1] / "W395"
sys.path.insert(0, str(W395))
import starts395
import wire395


PERIOD = 34
SIZE = 83
START_OFFSET = 17
NODE_CAP = 100_000
ROUTE_CPU_CAP = 1.5
SCOPE_CPU_CAP = 10.0


def members(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def starts(mask, panel_count, offset=START_OFFSET, menu_panels=9):
    return starts395.binary_starts(mask, menu_panels, offset)[:panel_count]


class BitGeometry:
    """Intersect shift masks on ciphertext ranks and record edge differences."""

    def __init__(self, ranked_rows, period, size, width):
        self.period = period
        self.size = size
        self.full = (1 << size) - 1
        allowed = [sum(1 << ((rank - letter) % size) for letter in range(width)) for rank in range(size)]
        self.domains = [
            [reduce(and_, (allowed[r] for r in row[1 + phase::period]), self.full) for phase in range(period)]
            for row in ranked_rows
        ]
        self.differences = []
        for row in ranked_rows:
            by_phase = [set() for _ in range(period)]
            for index, (left, right) in enumerate(zip(row[1:], row[2:])):
                by_phase[index % period].add((right - left) % size)
            self.differences.append(by_phase)

    def geometry(self, origins, adjacency=True):
        domains = [[*members(reduce(and_, (row[(p - start) % self.period]
                                           for row, start in zip(self.domains, origins)), self.full))]
                   for p in range(self.period)]
        if not adjacency or not all(domains):
            return domains, None
        links = []
        for phase in range(self.period):
            differences = set().union(*(row[(phase - start) % self.period]
                                        for row, start in zip(self.differences, origins)))
            links.append({(a, b) for a, b in product(domains[phase], domains[(phase + 1) % self.period])
                          if (b - a) % self.size not in differences})
        return domains, links


class ForwardGeometry:
    """Rebuild constraints by taking forward images of the allowed rank bank."""

    def __init__(self, wire, chart, period, width):
        self.period = period
        self.chart = tuple(chart)
        self.width = width
        self.banks = [tuple((chart[s:] + chart[:s])[:width]) for s in range(len(chart))]
        bank_sets = list(map(set, self.banks))
        self.rows = []
        for row in wire:
            columns = [set() for _ in range(period)]
            adjacent = [set() for _ in range(period)]
            for index in range(1, len(row)):
                phase = (index - 1) % period
                columns[phase].add(row[index])
                if index + 1 < len(row):
                    adjacent[phase].add((row[index], row[index + 1]))
            domains = [
                {shift for shift, bank in enumerate(bank_sets) if column <= bank}
                for column in columns
            ]
            self.rows.append((domains, adjacent))

    def geometry(self, origins, adjacency=True):
        domains = []
        for phase in range(self.period):
            observations = [row[(phase - start) % self.period] for (row, _), start in zip(self.rows, origins)]
            domains.append(sorted(set.intersection(*observations)))
        if not adjacency or not all(domains):
            return domains, None
        links = []
        edges = self.observed_edges(origins)
        for phase, observed in enumerate(edges):
            neighbor = domains[(phase + 1) % self.period]
            links.append({(s, t) for s, t in product(domains[phase], neighbor)
                          if observed.isdisjoint(zip(self.banks[s], self.banks[t]))})
        return domains, links

    def observed_edges(self, origins):
        return [
            set.union(*(row[(phase - start) % self.period] for (_, row), start in zip(self.rows, origins)))
            for phase in range(self.period)
        ]

    def replay(self, origins, shifts, multiplicity):
        assert len(shifts) == self.period
        assert all(0 <= shift < len(self.chart) for shift in shifts)
        assert set(Counter(shifts).values()) == {multiplicity}
        edges = self.observed_edges(origins)
        for phase, shift in enumerate(shifts):
            for (domains, _), start in zip(self.rows, origins):
                assert shift in domains[(phase - start) % self.period]
            following = shifts[(phase + 1) % self.period]
            assert edges[phase].isdisjoint(zip(self.banks[shift], self.banks[following]))


class Budget:
    def __init__(self):
        self.start = process_time()
        self.nodes = 0

    def seconds(self):
        return process_time() - self.start

    def node(self):
        self.nodes += 1
        if self.nodes > NODE_CAP or self.seconds() >= ROUTE_CPU_CAP:
            raise wire395.SearchCap


def distinct_cover(domains, links, budget):
    """Cover phases once with single-shift options, deleting conflicting options."""
    length = len(domains)
    choices = [(phase, shift) for phase, values in enumerate(domains) for shift in values]
    by_phase = [0] * length
    by_shift = Counter()
    option = {}
    for i, (phase, shift) in enumerate(choices):
        bit = 1 << i
        by_phase[phase] |= bit
        by_shift[shift] |= bit
        option[phase, shift] = bit

    conflicts = []
    for phase, shift in choices:
        before, after = (phase - 1) % length, (phase + 1) % length
        exclude = by_phase[phase] | by_shift[shift]
        for s in domains[before]:
            if (s, shift) not in links[before]:
                exclude |= option[before, s]
        for s in domains[after]:
            if (shift, s) not in links[phase]:
                exclude |= option[after, s]
        conflicts.append(exclude)

    exhausted = set()

    def visit(phases, allowed):
        budget.node()
        if not phases:
            return []
        state = (phases, allowed)
        if state in exhausted:
            return None
        options = min((allowed & by_phase[p] for p in members(phases)), key=lambda m: bin(m).count("1"))
        for index in members(options):
            phase, _ = choices[index]
            rest = visit(phases ^ (1 << phase), allowed & ~conflicts[index])
            if rest is not None:
                return [index, *rest]
        exhausted.add(state)
        return None

    selected = visit((1 << length) - 1, (1 << len(choices)) - 1)
    if selected is None:
        return None
    return [shift for _, shift in sorted(choices[i] for i in selected)]


def phasewise(domains, links, multiplicity, budget):
    """Assign one phase at a time with a finite-capacity supply check."""
    size = len(domains)
    selected, counts = [None] * size, Counter()

    def options(phase):
        before, after = (phase - 1) % size, (phase + 1) % size
        left, right = selected[before], selected[after]
        return [s for s in domains[phase] if counts[s] < multiplicity
                and (left is None or (left, s) in links[before])
                and (right is None or (s, right) in links[phase])]

    def visit(left):
        budget.node()
        if not left:
            return selected.copy() if all(n in (0, multiplicity) for n in counts.values()) else None
        pools = {p: options(p) for p in left}
        supply = Counter(s for pool in pools.values() for s in pool)
        if any(0 < n < multiplicity and n + supply[s] < multiplicity for s, n in counts.items()):
            return None
        for pool in pools.values():
            pool[:] = [s for s in pool if counts[s] + supply[s] >= multiplicity]
        phase = min(left, key=lambda p: (len(pools[p]), p))
        remaining = tuple(p for p in left if p != phase)
        for shift in sorted(pools[phase], key=lambda s: (-counts[s], s)):
            selected[phase] = shift
            counts[shift] += 1
            witness = visit(remaining)
            if witness is not None:
                return witness
            counts[shift] -= 1
            selected[phase] = None
        return None

    return visit(tuple(range(size)))


def check_routes(forward, origins, multiplicity, geometries):
    """Replay witnesses with forward banks. Require two complete negatives."""
    (domains, links), (alternate, other_links) = geometries
    cover = wire395.triple_cover if multiplicity == 2 else distinct_cover
    outputs = []
    for search, values, edges in (
        (cover, domains, links),
        (lambda ds, es, cap: phasewise(ds, es, multiplicity, cap), alternate, other_links),
    ):
        budget = Budget()
        try:
            witness = search(values, edges, budget)
        except wire395.SearchCap:
            outputs.append({"status": "cap", "nodes": budget.nodes, "cpu_seconds": budget.seconds()})
            continue
        detail = {"status": "admit" if witness else "exclude", "nodes": budget.nodes, "cpu_seconds": budget.seconds()}
        if witness:
            forward.replay(origins, witness, multiplicity)
            assert all(s in d for s, d in zip(witness, domains))
            assert all((s, witness[(p + 1) % len(witness)]) in links[p] for p, s in enumerate(witness))
            detail["witness"] = witness
        outputs.append(detail)
    statuses = {result["status"] for result in outputs}
    assert not {"admit", "exclude"} <= statuses
    status = "admit" if "admit" in statuses else "cap" if "cap" in statuses else "exclude"
    return {"status": status, "routes": outputs}


def screen(primary, forward, panel_count, menu_panels=9, offset=START_OFFSET, use_w395=None):
    """Check all declared masks; cache equivalent projections in shorter views."""
    conflicts, effective, branches = [], {}, {1: {}, 2: {}}
    consumed = Counter()
    for mask in range(1 << (menu_panels - 1)):
        origin = tuple(starts(mask, panel_count, offset, menu_panels))
        alternate_origin = tuple(offset if digit == "1" else 0 for digit in format(mask, f"0{menu_panels}b"))[:panel_count]
        assert origin == alternate_origin
        if origin not in effective:
            rebuilt = (primary.geometry(origin), forward.geometry(alternate_origin))
            assert rebuilt[0] == rebuilt[1], (origin, rebuilt)
            if use_w395 is not None:
                wire, chart, width = use_w395
                blocks = list(wire395.fragments(wire, origin, "full"))
                scalar, scalar_links = wire395.rank_geometry(blocks, chart, primary.period, width)
                assert scalar == rebuilt[0][0]
                if rebuilt[0][1] is not None:
                    assert scalar_links == rebuilt[0][1]
            effective[origin] = rebuilt
        first = effective[origin][0]
        empty = next((p for p, domain in enumerate(first[0]) if not domain), None)
        conflicts.append(empty)
        if empty is not None:
            continue
        for multiplicity, records in branches.items():
            first_mask = mask & ~((1 << (menu_panels - panel_count)) - 1)
            if first_mask not in records:
                available = SCOPE_CPU_CAP - consumed[multiplicity]
                if available < 2 * ROUTE_CPU_CAP + 0.1:
                    records[first_mask] = {"status": "cap", "reason": "scope CPU cap"}
                else:
                    start = process_time()
                    records[first_mask] = check_routes(forward, origin, multiplicity, effective[origin])
                    consumed[multiplicity] += process_time() - start
    repeat = 1 << (menu_panels - panel_count)
    return {
        "masks": len(conflicts),
        "effective_masks": len(effective),
        "first_empty": conflicts,
        "empty_phase_counts": sorted(Counter(p for p in conflicts if p is not None).items()),
        "effective_domain_size_histogram": sorted(Counter(len(d) for (ds, _), _ in effective.values() for d in ds).items()),
        "multiplicity": {
            str(m): {
                "counts": dict(Counter({"empty": sum(p is not None for p in conflicts)}) +
                               Counter({status: n * repeat for status, n in Counter(r["status"] for r in rs.values()).items()})),
                "search_cpu_seconds": consumed[m],
                "survivors": rs,
            }
            for m, rs in branches.items()
        },
    }
