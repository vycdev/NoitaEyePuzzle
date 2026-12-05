"""W352's settings and compressed catalogue of whole-row transpositions."""

from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W335'))

from w335 import (DEPTH, DIRECTIONS, FIT, P, RESERVE, TRADE, coordinates,
                  eligibility, flat, pin, read_edits, read_json, repair_cells,
                  repair_digest, write_json)
from common import CpuCap, cpu_cap

HERE = Path(__file__).resolve().parent
BULK = ROOT / 'generated/work_W352'
RESULTS = ROOT / 'results/work/W352'
NOTE = ROOT / 'notes/work/WORK_W352.md'
SEED = 20261205352
ARMS = ('w335', 'joint', 'row_major')
STRATA = ('strict', 'visible', 'affine', 'invisible')
LAWS = ('sum_cube', 'cube_sum', 'cube_linear')
CASE_CPU = 30.0
TOTAL_CPU = 3200.0


def possible_fit(cells, p=P):
    return set().union(*(repair_cells(cells, i, p)
                         for i in range(1+len(DIRECTIONS)*len(cells))))


class RowCatalogue:
    """A placement is one unordered raw row pair, with a mask of legal charts."""

    def __init__(self, parents, histogram):
        self.parents = parents
        self.histogram = histogram
        self.p = histogram.p
        self.pairs = tuple(combinations(range(self.p), 2))
        incident = [[] for _ in range(self.p)]
        for i, (a, b) in enumerate(self.pairs):
            incident[a].append((i, b))
            incident[b].append((i, a))
        self.incident = incident

    def fit(self, cells, raw):
        p = self.p
        repairs = [tuple(flat(point, p) for point in repair_cells(cells, i, p))
                   for i in range(1+len(DIRECTIONS)*len(cells))]
        filter_word = self.histogram.word_filter(raw)
        patterns = []
        combined = []
        for a, b in self.pairs:
            row_map = list(range(p))
            row_map[a], row_map[b] = b, a
            repaired = tuple(filter_word(tuple(self.parents[row_map[cell//p]*p+cell%p]
                                               for cell in variant)) for variant in repairs)
            union = 0
            for mask in set(repaired):
                union |= mask
            patterns.append(repaired)
            combined.append(union)
        return combined, repair_digest(patterns, p)

    def counts_all(self, masks):
        p = self.p
        packed = self.histogram.packed
        default = [0]*p
        profiles = [[] for _ in range(p)]
        for (a, b), mask in zip(self.pairs, masks):
            if mask:
                hist = packed(mask)
                default = [total+value for total, value in zip(default, hist)]
                profiles[a].append((b, hist))
                profiles[b].append((a, hist))
        parent_rows = [self.parents[i:i+p] for i in range(0, p*p, p)]
        result = []
        for row, patches in enumerate(profiles):
            original = parent_rows[row]
            counts = [default[z] for z in original]
            for other, hist in patches:
                counts = [total+hist[new]-hist[old] for total, new, old
                          in zip(counts, parent_rows[other], original)]
            result.extend(counts)
        return result

    def counts_at(self, masks, point):
        x, y = divmod(point, self.p)
        original = self.parents[point]
        packed = self.histogram.packed
        total = sum(packed(mask)[original] for mask in masks if mask)
        for i, other in self.incident[x]:
            if masks[i]:
                hist = packed(masks[i])
                total += hist[self.parents[other*self.p+y]] - hist[original]
        return total

    def update(self, masks, point, reply):
        p = self.p
        x, y = divmod(point, p)
        chart_filter = [filter_row[reply] for filter_row in self.histogram.replies]
        unchanged = chart_filter[self.parents[point]]
        result = [mask & unchanged for mask in masks]
        for i, other in self.incident[x]:
            result[i] = masks[i] & chart_filter[self.parents[other*p+y]]
        return result
