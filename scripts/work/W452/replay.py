"""Physical and clock-first replays for the fixed header transfer screen."""

from collections import Counter
from math import comb


def physical_trigrams(rows):
    result = []
    visited = set()
    assert len(rows) % 2 == 0
    for upper in range(0, len(rows), 2):
        lower = upper + 1
        for column in range(0, max(len(rows[upper]), len(rows[lower])), 3):
            sites = (
                ((upper, column), (upper, column + 1), (lower, column)),
                ((lower, column + 2), (lower, column + 1), (upper, column + 2)),
            )
            for triangle in sites:
                available = tuple(site for site in triangle if site[1] < len(rows[site[0]]))
                if not available:
                    continue
                assert available == triangle
                assert visited.isdisjoint(triangle)
                visited.update(triangle)
                digits = "".join(str(rows[row][col]) for row, col in triangle)
                result.append((int(digits, 5), triangle, digits))
    assert len(visited) == sum(map(len, rows))
    return result


def clock_counts(bodies, intervals, clocks, minority):
    """Use label multiplicity, instead of testing a list of panel pairs."""
    within_hits = within_opportunities = across_hits = across_opportunities = 0
    for clock in clocks:
        left, right = Counter(), Counter()
        for panel, body in enumerate(bodies):
            if clock >= len(body) or any(start <= clock < end for start, end in intervals[panel]):
                continue
            side = left if panel in minority else right
            side[body[clock]] += 1
        n_left, n_right = sum(left.values()), sum(right.values())
        within_opportunities += comb(n_left, 2) + comb(n_right, 2)
        across_opportunities += n_left * n_right
        within_hits += sum(comb(n, 2) for counts in (left, right) for n in counts.values())
        across_hits += sum(n * right[value] for value, n in left.items())
    return within_hits, within_opportunities, across_hits, across_opportunities
