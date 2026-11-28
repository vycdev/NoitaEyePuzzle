"""Space constraints and exact forest counts for the Separator practice sheets."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, pairwise
from math import log2

from jp1746_model import Components
from wb2008_model import prefix_schedule
from ds2017_schedules import opening_nodes

MAX_WORD = 20
SCALE = 64


def edges(windows):
    return sorted({((i, s + d), (j, t + d)) for i, s, j, t, n in windows for d in range(n)})


def prefix_edges(forks):
    return sorted({((i, t), (j, t)) for i, j, depth in forks for t in range(depth)})


def ends_for(glyphs, windows):
    flags = prefix_schedule({"windows": windows}, glyphs)
    return [sum(flag >= 0 for flag in row) for row in flags]


class Schedule:
    def __init__(self, glyphs, ends, opening, copies, fork_cells=(), max_word=MAX_WORD):
        assert all(0 <= end <= len(row) for row, end in zip(glyphs, ends, strict=True))
        self.max_word = max_word
        self.cells = [(i, t) for t in range(max(ends, default=0)) for i, n in enumerate(ends) if t < n]
        members = Components()
        for a, b in (*opening, *copies):
            members.join(a, b)
        groups = {}
        for cell in self.cells:
            groups.setdefault(members.root(cell), []).append(cell)
        self.groups = list(groups.values())
        self.at = {cell: v for v, group in enumerate(self.groups) for cell in group}
        self.paths = [[self.at[i, t] for t in range(n)] for i, n in enumerate(ends)]
        self.parent = [self.at[i, t - 1] if t else -1 for i, t in (g[0] for g in self.groups)]
        assert all(p < v for v, p in enumerate(self.parent))
        self.children = [[] for _ in self.groups]
        self.roots = []
        for v, p in enumerate(self.parent):
            if p == -1:
                self.roots.append(v)
            else:
                self.children[p].append(v)
        self.fork_nodes = sorted({self.at[c] for c in fork_cells if c in self.at})
        adjacent = {tuple(sorted((a, b))) for row in self.paths for a, b in pairwise(row)
                    if self.parent[b] != a and self.parent[a] != b}
        self.extra_adjacent = sorted(set(tuple(sorted(set(pair))) for pair in adjacent))
        self.cap = [False] * len(self.groups)
        extra = set()
        for row in self.paths:
            for t in range(len(row) - max_word):
                run = row[t:t + max_word + 1]
                if all(self.parent[b] == a for a, b in pairwise(run)):
                    self.cap[run[-1]] = True
                else:
                    extra.add(tuple(sorted(set(run))))
        # A nonforest window may still be identical to a forest window in reverse order.
        implied = set()
        for v, enabled in enumerate(self.cap):
            if enabled:
                chain = [v]
                for _ in range(max_word):
                    chain.append(self.parent[chain[-1]])
                implied.add(tuple(sorted(chain)))
        self.extra_word = sorted(extra - implied)

    def truth(self, plain, space=26):
        bits = []
        for group in self.groups:
            used = {int(plain[i][t] == space) for i, t in group}
            assert len(used) == 1
            bits.append(used.pop())
        return bits

    def legal(self, bits):
        for row in self.paths:
            age = 0
            preceding_space = False
            for v in row:
                if bits[v]:
                    if preceding_space:
                        return False
                    age = 0
                else:
                    age += 1
                    if age > self.max_word:
                        return False
                preceding_space = bool(bits[v])
        return True

    def transitions(self, v, age):
        # -1 applies only before the first cell. max_word+1 is saturated.
        ordinary = min(age + 1 if age >= 0 else 1, self.max_word + 1)
        if ordinary <= self.max_word or not self.cap[v]:
            yield 0, ordinary
        if age:
            yield 1, 0

    def uniform_counter(self):
        """Exact forest counts with arbitrary pins, reusing unaffected subtrees."""
        descendants = [1 << v for v in range(len(self.groups))]
        for v in reversed(range(len(self.groups))):
            if self.parent[v] >= 0:
                descendants[self.parent[v]] |= descendants[v]

        @lru_cache(maxsize=250_000)
        def count(v, state, ones, zeros):
            answer = 0
            for bit, next_age in self.transitions(v, state):
                if ((zeros if bit else ones) >> v) & 1:
                    continue
                branch = 1
                for child in self.children[v]:
                    mask = descendants[child]
                    branch *= count(child, next_age, ones & mask, zeros & mask)
                answer += branch
            return answer

        def all_roots(ones=0, zeros=0):
            if ones & zeros:
                return 0
            answer = 1
            for v in self.roots:
                mask = descendants[v]
                answer *= count(v, -1, ones & mask, zeros & mask)
            return answer

        return all_roots

    def count(self):
        """Exact forest/adjacency counts and Bonferroni bounds for nonforest runs."""
        forest = self.uniform_counter()
        masks = [sum(1 << v for v in pair) for pair in self.extra_adjacent]
        terms = defaultdict(int, {0: 1})
        for mask in masks:
            for pins, weight in list(terms.items()):
                terms[pins | mask] -= weight
        terms = {pins: weight for pins, weight in terms.items() if weight}

        def adjacent(zeros=0):
            return sum(weight * forest(pins, zeros) for pins, weight in terms.items())

        total = adjacent()
        word_masks = [sum(1 << v for v in row) for row in self.extra_word]
        singles = [(mask, adjacent(mask)) for mask in word_masks]
        singles = [(mask, count) for mask, count in singles if count]
        if not singles:
            return total, total, dict(extra_adjacent=len(masks), extra_word=len(word_masks))
        # A clause with a smaller set of zero pins subsumes a superset.
        singles = [(a, count) for a, count in singles
                   if not any(b != a and a & b == b for b, _ in singles)]
        first = sum(count for _, count in singles)
        # A maximum-weight spanning forest of pair intersections gives Hunter's
        # union upper bound. Using a sparse subset of edges leaves it valid.
        overlaps = []
        for (a, _), (b, _) in combinations(singles, 2):
            if (a & b).bit_count() >= max(2, self.max_word - 4):
                overlaps.append((adjacent(a | b), a, b))
        membership = Components()
        deducted = 0
        for count, a, b in sorted(overlaps, reverse=True):
            if membership.root(a) != membership.root(b):
                deducted += count
                membership.join(a, b)
        lower = max(0, total - first + deducted)
        upper = total - max(count for _, count in singles)
        return lower, upper, dict(extra_adjacent=len(masks), extra_word=len(word_masks),
                                  exact_with_forest_word_limit_and_all_adjacencies=total,
                                  omitted_word_union_upper=first - deducted,
                                  omitted_word_union_lower=total - upper)


def clock_cut(glyphs, ends, plain, k):
    """Use the historical clock/body order and stop on the kth shared-prefix space."""
    if k is None:
        return list(ends), None
    result = [0] * len(ends)
    spaces = 0
    for t, bodies in opening_nodes(glyphs, ends):
        for i in bodies:
            result[i] = t + 1
        spaces += plain[bodies[0]][t] == 26
        if spaces == k:
            return result, t
    return None, None


def fork_cells(tree):
    return [(child[0], depth) for depth, children in tree for child in children]


def transition_table(probabilities, fork_ratio, max_word=MAX_WORD):
    """Word-length bigram hazards (four previous-length bins and beginning)."""
    cost = {}
    next_state = {}
    # State 0 is beginning. Later states carry previous word bin and current age.
    stride = max_word + 2
    bins = (3, 6, 10, max_word + 1)
    size = 1 + 5 * stride
    for state in range(size):
        prev, age = (-1, -1) if state == 0 else divmod(state - 1, stride)
        h = probabilities[0][0] if state == 0 else probabilities[prev][age]
        for space in (0, 1):
            if space:
                group = 0 if age < 0 else 1 + next(b for b, stop in enumerate(bins) if age <= stop)
                target = 1 + stride * group
            else:
                target = 1 + stride * (max(prev, 0)) + min(max(age + 1, 1), max_word + 1)
            next_state[state, space] = target
            probability = h if space else 1 - h
            for fork in (0, 1):
                bonus = fork_ratio[space or age <= 1] if fork else 1
                score = -SCALE * log2(max(1e-12, probability * bonus))
                cost[fork, state, space] = round(score)
    return size, next_state, cost


def score_bits(model, bits, table):
    _, next_state, costs = table
    states = [0] * len(bits)
    forks = set(model.fork_nodes)
    score = 0
    for v, (p, bit) in enumerate(zip(model.parent, bits, strict=True)):
        state = states[p] if p >= 0 else 0
        score += costs[int(v in forks), state, bit]
        states[v] = next_state[state, bit]
    return score


def wire(model, threshold, count, seed, table):
    states, next_state, costs = table
    cap = model.max_word
    lines = [[len(model.groups), cap, SCALE, states, threshold, count, seed,
              len(model.extra_adjacent), len(model.extra_word)]]
    for state in range(states):
        age = -1 if state == 0 else (state - 1) % (cap + 2)
        lines.append([age, *(next_state[state, b] for b in (0, 1)),
                      *(costs[f, state, b] for f in (0, 1) for b in (0, 1))])
    forks = set(model.fork_nodes)
    lines.extend([p, int(model.cap[v]), int(v in forks)] for v, p in enumerate(model.parent))
    for clause in (*model.extra_adjacent, *model.extra_word):
        lines.append([len(clause), *clause])
    return '\n'.join(' '.join(map(str, row)) for row in lines) + '\n'
