"""Exact interval and run constraints for two exchanging banks."""

from collections import defaultdict
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Partition:
    separators: Optional[tuple]
    ways: int

    @property
    def count(self):
        return None if self.separators is None else len(self.separators)


def odd_returns(glyphs):
    """Return all closed odd-distance equal-glyph intervals in right-end order."""
    earlier = defaultdict(lambda: ([], []))
    intervals = []
    for right, glyph in enumerate(glyphs):
        parity = right % 2
        previous = earlier[glyph]
        intervals.extend((left, right) for left in previous[1 - parity])
        previous[parity].append(right)
    return intervals


def stab(intervals):
    positions = []
    forced = []
    last = -1
    for left, right in intervals:
        if last < left:
            positions.append(right)
            forced.append((left, right))
            last = right
    return tuple(positions), forced


def graph(glyphs, capacity=None, *, offbank=False, destination=None):
    """Use one-based separator nodes, with sentinel nodes 0 and n+1."""
    n = len(glyphs)
    predecessors = [[] for _ in range(n + 2)]
    for start in range(n + 1):
        support = (set(), set())
        fixed_offbank = destination == "J" and start > 0
        prior_glyph = glyphs[start - 1] if start else None
        if start and destination in ("A", "B"):
            support[destination == "B"].add(prior_glyph)
        for end in range(start, n + 1):
            if end == n:
                predecessors[end + 1].append(start)
                break
            glyph = glyphs[end]
            parity = (end - start) % 2
            if fixed_offbank:
                reads_offbank = glyph == prior_glyph
            else:
                reads_offbank = glyph not in support[0] and glyph not in support[1]
            if not (offbank or destination) or reads_offbank:
                predecessors[end + 1].append(start)
            if glyph in support[1 - parity] or (fixed_offbank and glyph == prior_glyph):
                break
            support[parity].add(glyph)
            if capacity is not None and len(support[parity]) > capacity:
                break
    return predecessors


def minimum(predecessors):
    terminal = len(predecessors) - 1
    costs = [0]
    ways = [1]
    parents = [None]
    for node in range(1, terminal + 1):
        candidates = [p for p in predecessors[node] if ways[p]]
        if not candidates:
            costs.append(None)
            ways.append(0)
            parents.append(None)
            continue
        parent = min(candidates, key=costs.__getitem__)
        costs.append(costs[parent] + (node != terminal))
        ways.append(sum(ways[p] for p in candidates if costs[p] == costs[parent]))
        parents.append(parent)

    if not ways[terminal]:
        return Partition(None, 0)
    positions = []
    node = parents[terminal]
    while node:
        positions.append(node - 1)
        node = parents[node]
    return Partition(tuple(reversed(positions)), ways[terminal])


def count_masks(predecessors, count):
    """Count complete paths containing exactly count real separator nodes."""
    terminal = len(predecessors) - 1
    ways = [[1] + [0] * count]
    for node in range(1, terminal):
        ways.append([0] + [
            sum(ways[p][k - 1] for p in predecessors[node])
            for k in range(1, count + 1)
        ])
    return sum(ways[p][count] for p in predecessors[terminal])


def direct_runs(glyphs, separators):
    """Read each run as a slice and keep its terminating separator if present."""
    start = 0
    for end in (*separators, len(glyphs)):
        yield glyphs[start:end], end
        start = end + 1


def direct_check(glyphs, separators, capacity=None, offbank=False):
    for run, end in direct_runs(glyphs, separators):
        first, second = set(run[::2]), set(run[1::2])
        if first & second:
            return False
        if capacity is not None and max(len(first), len(second)) > capacity:
            return False
        if offbank and end < len(glyphs) and glyphs[end] in run:
            return False
    return True
