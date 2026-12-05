"""Two exact ways to count the source substitutions required by one wire row."""

from collections import Counter, defaultdict
from functools import lru_cache


def chart_matches(plain, wire, drive, modulus=83):
    """Retained positions via weighted matching on each connected component."""
    left = defaultdict(dict)
    right = defaultdict(set)
    for (glyph, rank), weight in Counter(
            (glyph, (p + i * drive) % modulus) for i, (p, glyph) in enumerate(zip(plain, wire))).items():
        left[glyph][rank] = weight
        right[rank].add(glyph)

    unseen = set(left)
    matched = 0
    while unseen:
        start = unseen.pop()
        component = [start]
        columns = set()
        for glyph in component:
            for rank in left[glyph]:
                if rank not in columns:
                    columns.add(rank)
                    neighbors = right[rank] & unseen
                    unseen.difference_update(neighbors)
                    component.extend(neighbors)
        if len(component) == 1:
            matched += max(left[start].values())
            continue
        if len(columns) == 1:
            matched += max(max(left[glyph].values()) for glyph in component)
            continue
        index = {rank: 1 << i for i, rank in enumerate(sorted(columns))}
        choices = [tuple((index[rank], weight) for rank, weight in left[glyph].items())
                   for glyph in sorted(component, key=lambda g: len(left[g]))]

        @lru_cache(None)
        def select(row, used):
            if row == len(choices):
                return 0
            keep = select(row + 1, used)
            for bit, weight in choices[row]:
                if not bit & used:
                    keep = max(keep, weight + select(row + 1, used | bit))
            return keep

        matched += select(0, 0)
    return matched


def graph_violations(plain, wire, drive, modulus=83):
    rotated = [(p + i * drive) % modulus for i, p in enumerate(plain)]
    neighbors = [0] * len(wire)
    for i, symbol in enumerate(wire):
        for j in range(i):
            if (wire[j] == symbol) != (rotated[j] == rotated[i]):
                neighbors[i] |= 1 << j
                neighbors[j] |= 1 << i
    return tuple(neighbors)


def repairs_possible(neighbors, allowed):
    """A retained chart-consistent subset is an independent set in this graph."""
    @lru_cache(None)
    def cover(mask, remaining):
        visible = mask
        degree = 0
        while visible:
            vertex = visible & -visible
            i = vertex.bit_length() - 1
            N = neighbors[i] & mask
            d = bin(N).count("1")
            if d > degree:
                degree = d
                edge = vertex, (N & -N)
            visible ^= vertex
        if degree == 0:
            return True
        if remaining == 0:
            return False
        return any(cover(mask ^ end, remaining - 1) for end in edge)

    return cover((1 << len(neighbors)) - 1, allowed)


def cost_matching(plain, wire, rates, cap):
    best = cap + 1
    for drive in rates:
        best = min(best, len(wire) - chart_matches(plain, wire, drive))
        if best == 0:
            break
    return best


def cost_cover(plain, wire, rates, cap):
    best = cap + 1
    for drive in rates:
        graph = graph_violations(plain, wire, drive)
        while best and repairs_possible(graph, best - 1):
            best -= 1
        if best == 0:
            break
    return best
