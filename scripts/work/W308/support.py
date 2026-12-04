"""Exact support of a fixed-position, distinct-label block in a directed trail."""

import argparse
import sys
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations, permutations
from math import factorial, prod
from pathlib import Path
from random import Random
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.exact import labelled_count
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.screen import bigrams
from work.W308.framing import dump, independent_matching, load_eye, matching, timestamp


class Capped(RuntimeError):
    pass


def completion_count(edges, first, last):
    labelled = labelled_count(edges, first, last)
    if not labelled:
        return 0
    unlabelled, remainder = divmod(labelled, prod(factorial(n) for n in edges.values()))
    assert remainder == 0
    return unlabelled


def emit(edges, first, last):
    """Re-emit a witness by splicing cycles, independently of the count."""
    departures = defaultdict(list)
    for (a, b), multiplicity in sorted(edges.items(), reverse=True):
        departures[a].extend([b] * multiplicity)
    stack, reverse = [first], []
    while stack:
        vertex = stack[-1]
        if departures[vertex]:
            stack.append(departures[vertex].pop())
        else:
            reverse.append(stack.pop())
    trail = tuple(reversed(reverse))
    assert trail[0] == first and trail[-1] == last and bigrams(trail) == +edges
    return trail


def graph_paths(table, width):
    forward = defaultdict(set)
    for a, b in table:
        forward[a].add(b)

    def extend(path):
        if len(path) == width:
            yield path
            return
        for nxt in sorted(forward[path[-1]]):
            if nxt not in path:
                yield from extend((*path, nxt))

    return {path for first in sorted(forward) for path in extend((first,))}


def replay_paths(table, width):
    """Build the same paths backwards by iterative joins of edge types."""
    partial = set(table)
    for _ in range(2, width):
        partial = {(a, *path) for a, b in table for path in partial if b == path[0] and a not in path}
    return partial


class PositionCounter:
    def __init__(self, run, deadline):
        self.run = run
        self.edges = bigrams(run)
        self.deadline = deadline
        self.visits = 0
        self.anywhere_cache = {}

    def check_time(self):
        if process_time() > self.deadline:
            raise Capped("900 aggregate CPU seconds")

    def count(self, order, offset, make_witness=True):
        self.check_time()
        width = len(order)
        assert 0 <= offset <= len(self.run) - width
        assert len(set(order)) == width
        if any(not self.edges[edge] for edge in zip(order, order[1:])):
            return 0, None
        if order not in self.anywhere_cache:
            contracted = self.edges.copy()
            contracted.subtract(zip(order, order[1:]))
            contracted[order[0], order[-1]] += 1
            self.anywhere_cache[order] = bool(labelled_count(contracted, self.run[0], self.run[-1]))
        if not self.anywhere_cache[order]:
            return 0, None

        flipped = offset > len(self.run) - offset - width
        if flipped:
            sequence = self.run[::-1]
            motif = order[::-1]
            position = len(self.run) - offset - width
        else:
            sequence, motif, position = self.run, order, offset
        residual = bigrams(sequence)
        residual.subtract(zip(motif, motif[1:]))
        assert all(multiplicity >= 0 for multiplicity in residual.values())
        edges = tuple(sorted(+residual))
        initial = tuple(residual[e] for e in edges)
        departures, arrivals = defaultdict(list), defaultdict(list)
        for e, (a, b) in enumerate(edges):
            departures[a].append((b, e))
            arrivals[b].append(a)
        distances = {motif[0]: 0}
        pending = deque([motif[0]])
        while pending:
            vertex = pending.popleft()
            for prev in arrivals[vertex]:
                if prev not in distances:
                    distances[prev] = 1 + distances[vertex]
                    pending.append(prev)

        @lru_cache(maxsize=32_768)
        def visit(current, left, stock):
            self.visits += 1
            if self.visits % 256 == 0:
                self.check_time()
            if distances.get(current, left + 1) > left:
                return 0
            if not left:
                assert current == motif[0]
                return completion_count(Counter(dict(zip(edges, stock))), motif[-1], sequence[-1])
            return sum(visit(nxt, left - 1, stock[:e] + (stock[e] - 1,) + stock[e + 1:])
                       for nxt, e in departures[current] if stock[e])

        try:
            count = visit(sequence[0], position, initial)
            if not count or not make_witness:
                return count, None
            current, stock = sequence[0], initial
            prefix = []
            for left in range(position, 0, -1):
                prefix.append(current)
                for nxt, e in departures[current]:
                    if stock[e]:
                        reduced = stock[:e] + (stock[e] - 1,) + stock[e + 1:]
                        if visit(nxt, left - 1, reduced):
                            current, stock = nxt, reduced
                            break
                else:
                    raise AssertionError("positive count but no viable prefix edge")
            suffix = emit(Counter(dict(zip(edges, stock))), motif[-1], sequence[-1])
            trail = (*prefix, *motif, *suffix[1:])
            if flipped:
                trail = trail[::-1]
            assert trail[offset:offset + width] == order
            assert trail[0] == self.run[0] and trail[-1] == self.run[-1]
            assert bigrams(trail) == self.edges
            return count, trail
        finally:
            visit.cache_clear()


def pair_support(table):
    pairs = {}
    for key, panels in sorted(table.items()):
        for a, b in combinations(sorted(panels), 2):
            differing = [(x, y) for x in sorted(panels[a]) for y in sorted(panels[b]) if x != y]
            if differing:
                pairs[key, a, b] = differing
    return pairs


def support_summary(pairs):
    edges = tuple(sorted({(a, b) for _, a, b in pairs}))
    maximum = matching(edges)
    assert maximum == independent_matching(edges)
    return {"matching": maximum, "key_count": len({key for key, _, _ in pairs}),
            "panel_edges": edges,
            "witnesses": [[key, a, b, orders] for (key, a, b), orders in pairs.items()]}


def support_for_width(bodies, runs, starts, width, budget=900, batch=None, cpu_clock=process_time):
    started = cpu_clock()
    deadline = started + budget
    raw_table, possible, certified = (defaultdict(lambda: defaultdict(set)) for _ in range(3))
    counts = {}
    details = []
    runs_to_check = []
    for panel, (body, spans, selected) in enumerate(zip(bodies, runs, starts)):
        for lo, hi in spans:
            run = body[lo:hi]
            table = bigrams(run)
            paths = graph_paths(table, width)
            assert paths == replay_paths(table, width)
            positions = [pos for pos in selected if lo <= pos and pos + width <= hi]
            if positions:
                for order in paths:
                    raw_table[tuple(sorted(order))][panel].add(order)
            runs_to_check.append((panel, lo, hi, run, paths, positions))
    raw_pairs = pair_support(raw_table)
    needed = defaultdict(set)
    for (_, a, b), alternatives in raw_pairs.items():
        for x, y in alternatives:
            needed[a].add(x)
            needed[b].add(y)
    for panel, lo, hi, run, paths, positions in runs_to_check:
        counter = PositionCounter(run, deadline)
        legs = Counter()
        batch_states = 0
        positive_orders = set()
        candidate_orders = paths & needed[panel] if positions else set()
        for order in sorted(candidate_orders):
            key = tuple(sorted(order))
            if batch:
                try:
                    computed, visited = batch(run, order, {pos - lo for pos in positions}, deadline)
                except Capped:
                    computed = {}
                else:
                    batch_states += visited
            for pos in positions:
                try:
                    if batch:
                        if pos - lo not in computed:
                            raise Capped("batched position count unresolved")
                        n = computed[pos - lo]
                    else:
                        n, _ = counter.count(order, pos - lo)
                except Capped:
                    possible[key][panel].add(order)
                    legs["unresolved"] += 1
                    continue
                if n:
                    possible[key][panel].add(order)
                    certified[key][panel].add(order)
                    positive_orders.add(order)
                    counts[panel, pos, order] = n
                    legs["positive"] += 1
                else:
                    legs["zero"] += 1
        assert sum(legs.values()) == len(candidate_orders) * len(positions)
        details.append({"panel": panel, "run": [lo, hi], "positions": positions, "graph_paths": len(paths),
                        "candidate_orders": len(candidate_orders),
                        "positive_orders": len(positive_orders), "prefix_visits": counter.visits + batch_states,
                        "positive": legs["positive"], "zero": legs["zero"], "unresolved": legs["unresolved"]})
    possible_pairs, certified_pairs = map(pair_support, (possible, certified))
    assert certified_pairs.keys() <= possible_pairs.keys() <= raw_pairs.keys()
    relevant = {(panel, order) for (_, a, b), orders in certified_pairs.items()
                for x, y in orders for panel, order in ((a, x), (b, y))}
    return {
        "width": width,
        "runs": details,
        "unresolved": sum(row["unresolved"] for row in details),
        "graph_only": support_summary(raw_pairs),
        "upper": support_summary(possible_pairs),
        "certified": support_summary(certified_pairs),
        "certified_cross_positions": [[panel, pos, order, n] for (panel, pos, order), n in sorted(counts.items())
                                      if (panel, order) in relevant],
        "cpu_seconds": cpu_clock() - started,
    }


def audit():
    stream = Random("W308|tiny|00")
    cases = list(FIXTURES)
    while len(cases) < 48:
        length = stream.randint(5, 10)
        run = [stream.randrange(5)]
        for _ in range(length - 1):
            run.append(stream.choice([v for v in range(5) if v != run[-1]]))
        cases.append(tuple(run))
    grades = Counter()
    for run in cases:
        trails = tuple(unlabelled_trails(run))
        assert completion_count(bigrams(run), run[0], run[-1]) == len(trails)
        assert len(trails) == len(set(trails))
        counter = PositionCounter(run, float("inf"))
        grades["trails"] += len(trails)
        for width in (4, 5):
            paths = graph_paths(counter.edges, width)
            assert paths == replay_paths(counter.edges, width)
            exact = Counter((pos, trail[pos:pos + width]) for trail in trails
                            for pos in range(len(run) - width + 1)
                            if len(set(trail[pos:pos + width])) == width)
            assert all(order in paths for _, order in exact)
            for order in permutations(sorted(set(run)), width):
                for pos in range(len(run) - width + 1):
                    count, witness = counter.count(order, pos)
                    assert count == exact[pos, order]
                    assert witness is None if count == 0 else witness in trails
                    grades["position_counts"] += 1
                    grades["positive_position_counts"] += bool(count)
                    grades["edge_only_false_options"] += count == 0 and order in paths
    return {"cases": len(cases), **grades}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    stage = parser.parse_args().stage
    start_utc, start = timestamp(), perf_counter()
    if stage == "audit":
        receipt = audit()
    else:
        bodies, _, _, runs, _, starts = load_eye()
        receipt = {"widths": {}}
        for width in starts:
            data = support_for_width(bodies, runs, starts[width], width, 700 if width == 4 else 900)
            receipt["widths"][width] = data
            print(width, {key: data[key]["matching"] for key in ("graph_only", "upper", "certified")},
                  "unresolved", data["unresolved"], "CPU", round(data["cpu_seconds"], 3), flush=True)
    receipt.update(start_utc=start_utc, end_utc=timestamp(), elapsed_seconds=perf_counter() - start)
    dump(f"support_{stage}", receipt)
    print(stage, receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
