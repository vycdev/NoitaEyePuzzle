"""Find hitting masks and construct a finite cardinality branch cover."""

from itertools import islice
from time import process_time

from column_transport import bits


def cardinality(mask):
    return bin(mask).count('1')  # The host Python also supports 3.9.


class ExhaustedBudget(Exception):
    pass


class HittingCover:
    def __init__(self, supports, deadline):
        order = sorted(set(supports), key=lambda support: (cardinality(support), support))
        irredundant = []
        for support in order:
            assert support
            if not any(previous & support == previous for previous in irredundant):
                irredundant.append(support)
        self.supports = tuple(irredundant)
        self.incidence = {}
        for i, support in enumerate(self.supports):
            for c in bits(support):
                self.incidence[c] = self.incidence.get(c, 0) | 1 << i
        self.conflicts = tuple(self.covered(support) for support in self.supports)
        self.full = (1 << len(self.supports)) - 1
        self.deadline = deadline
        self.failed = {}
        self.nodes = []
        self.visits = 0

    def covered(self, columns):
        hits = 0
        for c in bits(columns):
            hits |= self.incidence.get(c, 0)
        return hits

    def pack(self, remaining, skip=0):
        disjoint = []
        if skip:
            i = tuple(islice(bits(remaining), skip, skip + 1))
            if i:
                disjoint.append(i[0])
                remaining &= ~self.conflicts[i[0]]
        while remaining:
            first = (remaining & -remaining).bit_length() - 1
            disjoint.append(first)
            remaining &= ~self.conflicts[first]
        return disjoint

    def greedy(self, remaining, forced=0):
        deleted = forced
        remaining &= ~self.covered(forced)
        while remaining:
            column = max(self.incidence, key=lambda c: (cardinality(remaining & self.incidence[c]), -c))
            deleted |= 1 << column
            remaining &= ~self.incidence[column]
        for c in reversed(tuple(bits(deleted & ~forced))):
            candidate = deleted ^ (1 << c)
            if self.covered(candidate) == self.full:
                deleted = candidate
        return deleted

    def branch(self, remaining):
        candidates = tuple(islice(bits(remaining), 16))
        size = cardinality(self.supports[candidates[0]])
        candidates = [i for i in candidates if cardinality(self.supports[i]) == size]

        def score(edge):
            return sum(cardinality(self.incidence[c] & remaining) for c in bits(self.supports[edge]))

        return max(candidates, key=score)

    def freeze_failure(self, remaining, budget, row):
        index = len(self.nodes)
        self.nodes.append(row)
        self.failed[remaining, budget] = index
        return None, index

    def solve(self, budget, remaining=None):
        if remaining is None:
            remaining = self.full
        self.visits += 1
        if self.visits % 64 == 1 and process_time() >= self.deadline:
            raise ExhaustedBudget
        if not remaining:
            return 0, None
        key = remaining, budget
        if key in self.failed:
            return None, self.failed[key]
        for seed in range(4):
            packing = self.pack(remaining, seed)
            if len(packing) > budget:
                return self.freeze_failure(remaining, budget, ['pack', packing[:budget + 1]])
        chosen = self.branch(remaining)
        options = sorted(bits(self.supports[chosen]),
                         key=lambda c: (-cardinality(self.incidence[c] & remaining), c))
        children = {}
        for c in options:
            uncovered = remaining & ~self.incidence[c]
            solution, failure = self.solve(budget - 1, uncovered)
            if solution is not None:
                return solution | (1 << c), None
            children[c] = failure
        return self.freeze_failure(remaining, budget, ['branch', chosen, sorted(children.items())])


def verify_cover(supports, nodes, root, budget):
    """Check all exits and all branching choices against original support IDs."""
    listed = tuple(frozenset(support) for support in supports)
    all_supports = frozenset(range(len(listed)))
    visited = {}

    def check(index, active, left):
        assert 0 <= index < len(nodes) and left >= 0 and active
        if index in visited:
            assert visited[index] == (active, left)
            return
        visited[index] = active, left
        tag, *entry = nodes[index]
        if tag == 'pack':
            picked, = entry
            assert len(picked) > left and set(picked) <= active
            assert sum(len(listed[i]) for i in picked) == len(set().union(*(listed[i] for i in picked)))
            return
        assert tag == 'branch' and left > 0
        pivot, children = entry
        assert pivot in active
        assert len(children) == len(listed[pivot]) and {c for c, _ in children} == listed[pivot]
        for column, child in children:
            assert child < index
            check(child, frozenset(i for i in active if column not in listed[i]), left - 1)

    check(root, all_supports, budget)
    return len(visited)


def trim_cover(nodes, root):
    """Drop search states outside the proof rooted at the final lower bound."""
    remap, trimmed = {}, []

    def emit(index):
        if index in remap:
            return remap[index]
        node = nodes[index]
        if node[0] == 'branch':
            node = ['branch', node[1], [(c, emit(child)) for c, child in node[2]]]
        remap[index] = len(trimmed)
        trimmed.append(node)
        return remap[index]

    return emit(root), trimmed
