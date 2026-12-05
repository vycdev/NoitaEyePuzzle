"""Verify unwrapped certificates from raw cells and a reverse-order search."""

from itertools import combinations


def buckets(tapes, period):
    support = [[set() for _ in range(period)] for _ in tapes]
    for row, tape in zip(support, tapes):
        for offset, rank in enumerate(tape):
            row[offset % period].add(rank)
    return support


def occupied(tapes, period, origins):
    assert len(tapes) == len(origins)
    phases = [[] for _ in range(period)]
    for panel, (tape, start) in enumerate(zip(tapes, origins)):
        for position, rank in enumerate(tape, 1):
            phases[(position + start - 1) % period].append((rank, panel, position))
    return phases


def verify_producer(tapes, period, cap, common, decision):
    if "starts" in decision:
        starts = decision["starts"]
        assert len(starts) == len(tapes) and starts[0] == 0
        assert all(0 <= start < period and (not common or start == 0) for start in starts)
        actual = occupied(tapes, period, starts)
        assert len(actual) == len(decision["phases"])
        for cells, envelope in zip(actual, decision["phases"]):
            if not cells:
                assert envelope is None
                continue
            lo, hi = envelope
            assert lo in cells and hi in cells
            values = [cell[0] for cell in cells]
            assert sorted(values)[0] == lo[0] and sorted(values)[-1] == hi[0]
            assert hi[0] - lo[0] < cap
        return 0

    intervals = []
    for prefix, phase, lo, hi in decision["proof"]:
        assert 1 <= len(prefix) <= len(tapes) and prefix[0] == 0
        assert 0 <= phase < period
        for value, panel, position in (lo, hi):
            assert 0 <= panel < len(prefix) and 1 <= position <= len(tapes[panel])
            assert tapes[panel][position - 1] == value
            assert (position + prefix[panel] - 1) % period == phase
        assert hi[0] - lo[0] >= cap

        # A prefix covers one consecutive interval in lexicographic tuple order.
        index = 0
        for start in prefix:
            assert 0 <= start < period and (not common or start == 0)
            index = index * period + start
        size = 1 if common else period ** (len(tapes) - len(prefix))
        intervals.append((index * size, (index + 1) * size))

    covered = 0
    for left, right in sorted(intervals):
        assert left == covered and left < right
        covered = right
    assert covered == (1 if common else period ** (len(tapes) - 1))
    return covered


def reverse_decide(support, cap, common=False):
    """Derive exact pair constraints and branch in reverse panel order."""
    period = len(support[0])

    def out_of_range(values):
        return bool(values and max(values) - min(values) >= cap)

    for panel in support:
        if any(out_of_range(values) for values in panel):
            return None, 0

    allowed = {}
    for i, j in combinations(range(len(support)), 2):
        left, right = support[i], support[j]
        allowed[i, j] = frozenset(
            delta for delta in range(period)
            if all(not out_of_range(left[r] | right[(r - delta) % period])
                   for r in range(period))
        )

    assigned = {0: 0}
    visited = 0

    def visit(panel):
        nonlocal visited
        if panel == 0:
            return tuple(assigned[i] for i in range(len(support)))
        for start in (0,) if common else range(period):
            visited += 1
            if any((start - other) % period not in allowed[i, panel]
                   if i < panel else (other - start) % period not in allowed[panel, i]
                   for i, other in assigned.items()):
                continue
            assigned[panel] = start
            result = visit(panel - 1)
            if result is not None:
                return result
            del assigned[panel]
        return None

    return visit(len(support) - 1), visited


def verify_reverse(tapes, support, cap, common, keep):
    period = len(support[0])
    origins, nodes = reverse_decide(support, cap, common)
    assert (origins is not None) == keep
    if origins is not None:
        for cells in occupied(tapes, period, origins):
            if cells:
                values = [cell[0] for cell in cells]
                assert max(values) - min(values) < cap
    return nodes
