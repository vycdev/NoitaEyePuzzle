"""Add glyph-detected copy equalities to the exact Separator16 puzzle join."""
from itertools import combinations

from cm1959_model import Contradiction, ImpossibleCrib, move_domains, trie_crib
from jc1962_model import crib_geometry, crib_sites
from jl1966_model import IncrementalJoin, build as base_build, next_key
from mf1956_model import opening_tree


def glyph_map(left, right):
    forward = dict(zip(left, right, strict=True))
    reverse = dict(zip(right, left, strict=True))
    return forward if len(forward) == len(reverse) == len(set(zip(left, right))) else None


def chart(rows, window):
    i, s, j, t, width = window
    return glyph_map(rows[i][s:s + width], rows[j][t:t + width])


def overlap_conflicts(rows, windows):
    """Overlapping or touching true copies on one diagonal force a copied union."""
    for (a, first), (b, second) in combinations(enumerate(windows), 2):
        i, s, j, t, width = first
        l, u, r, v, other_width = second
        if (i, j, t - s) != (l, r, v - u) or max(s, u) > min(s + width, u + other_width):
            continue
        start = min(s, u)
        end = max(s + width, u + other_width)
        union = (i, start, j, start + t - s, end - start)
        if chart(rows, union) is None:
            yield a, b


class WindowJoin(IncrementalJoin):
    def __init__(self, case, geometry, preparation, mode, windows):
        rows = case["ciphertext"]
        self.windows = tuple(windows)
        for i, s, j, t, count in windows:
            assert 0 <= i < j < len(rows) and count > 0
            assert 0 <= s <= len(rows[i]) - count and 0 <= t <= len(rows[j]) - count
        self.charts = [chart(rows, w) for w in windows]
        self.conflicts = list(overlap_conflicts(rows, windows))
        self.selectors = []
        self.window_cells = 0
        self.chart_count = 0
        super().__init__(case, geometry, preparation, mode)
        solve = self.solver.solve_limited
        self.solver.solve_limited = lambda: solve(assumptions=self.selectors)

    def extend(self, horizon):
        previous = self.active
        super().extend(horizon)
        if not self.selectors:
            self.selectors = [self.f.new() for _ in self.windows]
            for flag, mapping in zip(self.selectors, self.charts, strict=True):
                if mapping is None:
                    self.f.add([-flag])
            for a, b in self.conflicts:
                self.f.add([-self.selectors[a], -self.selectors[b]])
        for window, flag, mapping in zip(self.windows, self.selectors, self.charts, strict=True):
            i, s, j, t, width = window
            start = max(s, t)
            if previous <= start < horizon and mapping:
                self.add_entry_chart(i, s, j, t, mapping, flag)
            for off in range(max(0, previous - start), min(width, horizon - start)):
                a, b = self.paths[i][s + off], self.paths[j][t + off]
                self.position_relation(self.hits[a], self.hits[b], 0, True, [-flag])
                self.window_cells += 1

    def add_entry_chart(self, i, s, j, t, mapping, flag):
        """Equal reads commute with a fixed relabelling at the entry decks."""
        left = self.decks[self.paths[i][s - 1] if s else -1]
        right = self.decks[self.paths[j][t - 1] if t else -1]
        for left_slot, right_slot in zip(left, right, strict=True):
            for a, b in mapping.items():
                for own, other, glyph, target in ((left_slot, right_slot, a, b),
                                                   (right_slot, left_slot, b, a)):
                    guards = [-flag, *(-bit if glyph >> d & 1 else bit
                                       for d, bit in enumerate(own))]
                    for digit, bit in enumerate(other):
                        self.f.add([*guards, bit if target >> digit & 1 else -bit])
        self.chart_count += 1

    def shape(self):
        return super().shape() | dict(engine="jc1969-v3", windows=len(self.windows),
                                      active_window_cells=self.window_cells,
                                      entry_charts=self.chart_count,
                                      overlap_conflicts=self.conflicts)

    def core(self):
        needed = set(self.solver.get_core() or ())
        return [i for i, flag in enumerate(self.selectors) if flag in needed]


def build(case, windows=(), mode="first"):
    if not windows:
        return base_build(case, mode)
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return WindowJoin(case, (cells, paths, internal, labels, boards, edges),
                          (domains, origin, delta, fixed, moves), mode, windows)
    except Contradiction as error:
        return ImpossibleCrib(error)
