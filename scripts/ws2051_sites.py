"""Anonymous reader-site assumptions and exact separated-bank counts."""
from itertools import combinations

from jl1966_model import IncrementalJoin
from wc2048_worker import build as frozen_build
from wj1969_model import WindowJoin


def build(case, windows, sites=(), mode="first"):
    """Preserve the k=0 formula. For k>0 order the selected and free classes separately."""
    if not sites:
        return frozen_build(case, windows, mode, separated=True)
    n = case["n"]
    ordinary = case["reader_count"] - 1
    if any(case["prefixes"]) or len(sites) > ordinary:
        raise ValueError("Site cubes require zero opening pattern cells")
    if tuple(sorted(set(sites))) != tuple(sites) or any(not 0 < p < n for p in sites):
        raise ValueError("Use a sorted subset of nonzero reader sites")

    model = frozen_build(dict(case, pinned_sites=sites), windows, mode, separated=True)
    if isinstance(model, IncrementalJoin):
        # The inherited builder fixes the first k domains and switches off
        # ordinary-class ordering. Restore it among the remaining classes only.
        for left, right in zip(model.site[len(sites):ordinary - 1],
                               model.site[len(sites) + 1:ordinary], strict=True):
            for p, a in left.items():
                for q, b in right.items():
                    if p >= q:
                        model.f.add([-a, -b])
    return model


def selectors(model):
    return model.selectors if isinstance(model, WindowJoin) else []


def base_view(model):
    """Reader domains before the windows and SAT propagation."""
    if not isinstance(model, IncrementalJoin):
        return []
    return [sorted(row) for row in model.site]


def initial_ranks(n, ordinary):
    """All ranks that could occur in a bank separated from space at site zero."""
    return [list(range(2 * (a + 1), n - 1 - 2 * (ordinary - 1 - a)))
            for a in range(ordinary)] + [[0]]


class SeparatedBanks:
    """Project the recorded restrictions onto subsets of ordinary coordinates.

    States are bit masks of achievable reader counts at each site. A state
    remembers whether the last selected site is one, two, or more places back.
    A requested subset is counted once if it has any full-bank completion.
    """

    def __init__(self, n, domains, occupied=(), empty=(), forbidden_gap_two=()):
        self.n = n
        self.goal = 1 << (len(domains) - 1)
        self.occupied = frozenset(occupied) - {0}
        blocked = set(empty)
        forbidden = set(map(tuple, forbidden_gap_two))
        self.allowed = [0] * n
        for rank, values in enumerate(domains[:-1]):
            for p in values:
                if 2 <= p <= n - 2 and p not in blocked:
                    self.allowed[p] |= 1 << rank
        if (0, 2) in forbidden:
            self.allowed[2] = 0
        if (n - 2, 0) in forbidden:
            self.allowed[n - 2] = 0
        self.positions = tuple(p for p in range(2, n - 1) if self.allowed[p])
        self.advance = [(p, self.allowed[p], (p - 2, p) in forbidden)
                        for p in range(2, n - 1)]

    def extends(self, subset):
        mandatory = self.occupied.union(subset)
        if any(not 2 <= p <= self.n - 2 or not self.allowed[p] for p in mandatory):
            return False
        free, two, one = 1, 0, 0
        for p, mask, gap_forbidden in self.advance:
            pick = ((free if gap_forbidden else free | two) & mask) << 1
            if p in mandatory:
                free, two, one = 0, 0, pick
            else:
                free, two, one = free | two, one, pick
            if not (free | two | one):
                return False
        return bool((free | two | one) & self.goal)

    def cubes(self, k):
        for subset in combinations(self.positions, k):
            if self.extends(subset):
                yield subset

    def counts(self):
        return {str(k): sum(1 for _ in self.cubes(k)) for k in (1, 2, 3)}


def banks_from_probe(row):
    return SeparatedBanks(row["cards"], row["surviving_ranks"], row["forced_occupied"],
                          row["forced_empty"], row["forbidden_gap_two"])
