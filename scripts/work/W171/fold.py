"""Fold complete observation paths and retain an ordered equality proof."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Edge:
    source: int
    target: int
    label: int
    ref: tuple


def observation_paths(words, rows):
    cards = {card: index for index, card in enumerate(sorted(set().union(*rows)), 1)}
    next_node = len(cards) + 1
    reset_base = max(max(word) for word in words) + 1
    edges = []
    for panel, (word, row) in enumerate(zip(words, rows)):
        assert len(word) == len(row)
        for observed, card in enumerate(row, 1):
            source = 0
            for position in range(observed, 0, -1):
                edges.append(Edge(source, next_node, word[position - 1],
                                  (panel, observed, position)))
                source = next_node
                next_node += 1
            edges.append(Edge(source, cards[card], reset_base + panel,
                              (panel, observed, 0)))
    return cards, next_node, edges


class ObservationFold:
    def __init__(self, words, rows):
        self.cards, count, edges = observation_paths(words, rows)
        self.parent = list(range(count))
        sizes = [1] * count
        outgoing = [{} for _ in range(count)]
        signed = tuple(
            (edge.source, edge.target) if direction == 1 else (edge.target, edge.source)
            for edge in edges for direction in (1, -1)
        )
        self.edges = edges
        self.signed = signed
        pending = deque()
        for edge_id, edge in enumerate(edges):
            for parity, label in enumerate((edge.label, -edge.label)):
                directed_id = 2 * edge_id + parity
                source, _ = signed[directed_id]
                prior = outgoing[source].setdefault(label, directed_id)
                if prior != directed_id:
                    pending.append((prior, directed_id))

        self.merges = []
        self.first = None
        glyph_at_root = {node: card for card, node in self.cards.items()}
        while pending:
            left, right = pending.popleft()
            source_a, target_a = signed[left]
            source_b, target_b = signed[right]
            assert self.root(source_a) == self.root(source_b)
            a, b = self.root(target_a), self.root(target_b)
            if a == b:
                continue
            if sizes[a] < sizes[b]:
                a, b = b, a
            self.parent[b] = a
            sizes[a] += sizes[b]
            self.merges.append((left, right))
            if b in glyph_at_root:
                card = glyph_at_root.pop(b)
                previous = glyph_at_root.setdefault(a, card)
                if previous != card and self.first is None:
                    self.first = tuple(sorted((previous, card)))
            for label, edge in outgoing[b].items():
                prior = outgoing[a].setdefault(label, edge)
                if prior != edge:
                    pending.append((prior, edge))
            outgoing[b].clear()
        self.node_count = count
        self.class_count = count - len(self.merges)
        self.pair_count = sum(
            self.root(a) == self.root(b) for a, b in combinations(self.cards.values(), 2)
        )
        assert bool(self.pair_count) == (self.first is not None)

    def root(self, node):
        while self.parent[node] != node:
            self.parent[node] = self.parent[self.parent[node]]
            node = self.parent[node]
        return node

    def certificate(self):
        """Retain just the merge-tree dependencies of the first glyph merge."""
        assert self.first is not None
        forest = defaultdict(list)
        for index, (left, right) in enumerate(self.merges):
            a, b = self.signed[left][1], self.signed[right][1]
            forest[a].append((b, index))
            forest[b].append((a, index))

        depth = {}
        parent = {}
        for seed in forest:
            if seed in parent:
                continue
            depth[seed] = 0
            parent[seed] = (None, None)
            todo = [seed]
            while todo:
                node = todo.pop()
                for neighbor, event in forest[node]:
                    if neighbor not in parent:
                        parent[neighbor] = (node, event)
                        depth[neighbor] = depth[node] + 1
                        todo.append(neighbor)

        selected = set()
        checks = [(*map(self.cards.get, self.first), len(self.merges))]
        while checks:
            a, b, before = checks.pop()
            while a != b:
                if depth[a] < depth[b]:
                    a, b = b, a
                a, index = parent[a]
                assert index is not None and index < before
                if index not in selected:
                    selected.add(index)
                    left, right = self.merges[index]
                    checks.append((self.signed[left][0], self.signed[right][0], index))

        def signed_ref(edge_id):
            return (*self.edges[edge_id // 2].ref, (1, -1)[edge_id % 2])

        return {
            "cards": self.first,
            "merges": [[signed_ref(edge) for edge in self.merges[index]]
                       for index in sorted(selected)],
        }


def needed_operation_links(proof):
    links = set()
    for (p, _, i, _), (q, _, j, _) in proof["merges"]:
        if i and j and (p, i) != (q, j):
            links.add(tuple(sorted(((p, i), (q, j)))))
    return sorted(links)
