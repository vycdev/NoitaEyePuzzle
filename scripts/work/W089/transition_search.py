"""Optimize a trigram score over a directed bigram inventory."""

import heapq
import itertools
import math
import time
from collections import Counter


SCALE = 10**9


def minimum_assignment(cost):
    """Return column indices for a minimum-cost perfect matching, or None."""
    n = len(cost)
    if not n:
        return []
    row_potential = [0] * (n + 1)
    col_potential = [0] * (n + 1)
    matched_row = [0] * (n + 1)
    predecessor = [0] * (n + 1)
    for row in range(1, n + 1):
        matched_row[0] = row
        col = 0
        slack = [math.inf] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[col] = True
            current_row = matched_row[col]
            step = math.inf
            next_col = None
            for dest in range(1, n + 1):
                if used[dest]:
                    continue
                weight = cost[current_row - 1][dest - 1]
                if weight is not None:
                    reduced = weight - row_potential[current_row] - col_potential[dest]
                    if reduced < slack[dest]:
                        slack[dest] = reduced
                        predecessor[dest] = col
                if slack[dest] < step:
                    step = slack[dest]
                    next_col = dest
            if next_col is None:
                return None
            for dest in range(n + 1):
                if used[dest]:
                    row_potential[matched_row[dest]] += step
                    col_potential[dest] -= step
                else:
                    slack[dest] -= step
            col = next_col
            if not matched_row[col]:
                break
        while col:
            prior = predecessor[col]
            matched_row[col] = matched_row[prior]
            col = prior
    result = [0] * n
    for col in range(1, n + 1):
        result[matched_row[col] - 1] = col - 1
    return result


class TransitionGraph:
    def __init__(self, inventory, start, end, trigram_weight):
        self.bigrams = sorted(inventory)
        self.closing = len(self.bigrams)
        self.size = self.closing + 1
        self.counts = [inventory[pair] for pair in self.bigrams] + [1]
        self.head = [pair[1] for pair in self.bigrams] + [start]
        self.tail = [pair[0] for pair in self.bigrams] + [end]
        self.groups = {}
        self.weights = {}
        self.cache = {}
        for center in sorted(set(self.head)):
            rows = [i for i in range(self.size) if self.head[i] == center]
            cols = [i for i in range(self.size) if self.tail[i] == center]
            assert sum(self.counts[i] for i in rows) == sum(self.counts[i] for i in cols)
            self.groups[center] = (rows, cols)
            self.cache[center] = {}
            for left, right in itertools.product(rows, cols):
                if left == right == self.closing:
                    continue
                weight = 0 if self.closing in (left, right) else trigram_weight(
                    self.bigrams[left] + self.bigrams[right][1]
                )
                self.weights[left, right] = weight

    def solve_group(self, center, required, prohibited):
        key = (required, prohibited)
        cache = self.cache[center]
        if key in cache:
            return cache[key]
        rows, cols = self.groups[center]
        used_rows = Counter(left for left, _ in required)
        used_cols = Counter(right for _, right in required)
        if any(self.counts[i] < n for i, n in itertools.chain(used_rows.items(), used_cols.items())):
            return None
        row_labels = [i for i in rows for _ in range(self.counts[i] - used_rows[i])]
        col_labels = [i for i in cols for _ in range(self.counts[i] - used_cols[i])]
        matrix = []
        for left in row_labels:
            row = []
            for right in col_labels:
                pair = (left, right)
                weight = self.weights.get(pair)
                row.append(None if weight is None or pair in prohibited else -weight)
            matrix.append(row)
        assignment = minimum_assignment(matrix)
        if assignment is None:
            cache[key] = None
            return None
        flow = Counter(required)
        flow.update((left, col_labels[col]) for left, col in zip(row_labels, assignment))
        total = self.objective(flow)
        cache[key] = (total, flow)
        return total, flow

    def relaxation(self, required, prohibited):
        total = 0
        flow = Counter()
        for center in self.groups:
            sub_required = frozenset(pair for pair in required if self.head[pair[0]] == center)
            sub_prohibited = frozenset(pair for pair in prohibited if self.head[pair[0]] == center)
            result = self.solve_group(center, sub_required, sub_prohibited)
            if result is None:
                return None
            total += result[0]
            flow.update(result[1])
        return total, flow

    def objective(self, flow):
        return sum(self.weights[edge] * n for edge, n in flow.items())

    def components(self, flow):
        adjacent = [set() for _ in range(self.size)]
        for left, right in flow:
            adjacent[left].add(right)
            adjacent[right].add(left)
        groups, seen = [], set()
        for node in range(self.size):
            if node in seen:
                continue
            group = {node}
            stack = [node]
            while stack:
                current = stack.pop()
                fresh = adjacent[current] - group
                group.update(fresh)
                stack.extend(fresh)
            groups.append(group)
            seen.update(group)
        return groups

    def patch(self, base):
        flow = base.copy()
        components = self.components(flow)
        while len(components) > 1:
            component_of = {node: j for j, nodes in enumerate(components) for node in nodes}
            by_center = {center: [] for center in self.groups}
            for left, right in sorted(flow):
                by_center[self.head[left]].append((left, right))
            choices = []
            for edges in by_center.values():
                for (a, b), (c, d) in itertools.combinations(edges, 2):
                    if component_of[a] == component_of[c]:
                        continue
                    new = [(a, d), (c, b)]
                    if any(pair not in self.weights for pair in new):
                        continue
                    gain = self.weights[a, d] + self.weights[c, b] - self.weights[a, b] - self.weights[c, d]
                    choices.append((-gain, a, b, c, d))
            if not choices:
                raise ValueError("Supplied bigram graph has no connected replay")
            _, a, b, c, d = min(choices)
            for edge in ((a, b), (c, d)):
                flow[edge] -= 1
                if flow[edge] == 0:
                    del flow[edge]
            flow[a, d] += 1
            flow[c, b] += 1
            joined = self.components(flow)
            assert len(joined) == len(components) - 1
            components = joined
        return flow

    def text(self, flow):
        exits = [[] for _ in range(self.size)]
        for (left, right), n in sorted(flow.items(), reverse=True):
            exits[left].extend([right] * n)
        stack, reverse = [self.closing], []
        while stack:
            node = stack[-1]
            if exits[node]:
                stack.append(exits[node].pop())
            else:
                reverse.append(stack.pop())
        assert not any(exits) and reverse[0] == reverse[-1] == self.closing
        real = reverse[-2:0:-1]
        assert len(real) == sum(self.counts) - 1
        return self.bigrams[real[0]] + "".join(self.bigrams[node][1] for node in real[1:])

    def branch(self, components, prohibited):
        cuts = []
        for group in components:
            if self.closing in group:
                continue
            crossing = sorted(
                edge for edge in self.weights
                if edge[0] in group and edge[1] not in group and edge not in prohibited
            )
            cuts.append((len(crossing), crossing))
        _, edges = min(cuts)
        return sorted(edges, key=lambda e: (-self.weights[e], e))

    def optimize(self, cap=2000, seconds=3):
        started = time.monotonic()
        empty = frozenset()
        root_bound, root = self.relaxation(empty, empty)
        root_components = len(self.components(root))
        best_flow = self.patch(root)
        lower = self.objective(best_flow)
        root_patch = lower
        subproblems = 1
        queue = [(-root_bound, subproblems, root, empty, empty)]
        pending = None
        cap_reason = None
        while queue:
            negative, _, flow, required, prohibited = heapq.heappop(queue)
            bound = -negative
            if bound <= lower:
                break
            components = self.components(flow)
            if len(components) == 1:
                lower, best_flow = bound, flow
                break
            for edge in self.branch(components, prohibited):
                if subproblems >= cap or time.monotonic() - started >= seconds:
                    pending = bound
                    cap_reason = "subproblems" if subproblems >= cap else "elapsed"
                    break
                must = required | {edge}
                child = self.relaxation(must, prohibited)
                subproblems += 1
                if child is not None and child[0] > lower:
                    heapq.heappush(queue, (-child[0], subproblems, child[1], must, prohibited))
                prohibited = prohibited | {edge}
            if pending is not None:
                break
        upper = lower if pending is None else max(lower, pending, -queue[0][0] if queue else lower)
        return dict(
            text=self.text(best_flow),
            lower=lower,
            upper=upper,
            root_bound=root_bound,
            root_patch=root_patch,
            root_components=root_components,
            assignment_subproblems=subproblems,
            cap_reason=cap_reason,
        )
