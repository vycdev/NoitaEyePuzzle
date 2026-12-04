"""Build and compare unfolded and trie representations of reset graphs."""

import sys
from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W193"))
from graph import Graph, RECIPES, action_words, build_graph, catalogue, csv_rows
from graph import independent_catalogue, replay_incidence, w160
from returns import fold_arcs

LAWS = ("common", "side", "independent")
TARGET = (6, 68)
RESULTS = ROOT / "results/work/W286"
GENERATED = ROOT / "generated/work_W286"


def reset_groups(law, panel_count):
    if law == "common":
        return (0,) * panel_count
    if law == "side":
        return tuple(panel % 2 for panel in range(panel_count))
    assert law == "independent"
    return tuple(range(panel_count))


class Classes:
    def __init__(self, count):
        self.parent = list(range(count))
        self.size = [1] * count

    def root(self, node):
        while self.parent[node] != node:
            self.parent[node] = self.parent[self.parent[node]]
            node = self.parent[node]
        return node

    def join(self, a, b):
        a, b = self.root(a), self.root(b)
        if a == b:
            return None
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return a, b


class Unfolded:
    def __init__(self, words, rows, groups):
        assert len(words) == len(rows) == len(groups)
        self.cards = {glyph: i for i, glyph in enumerate(sorted(set().union(*rows)), 1)}
        self.reset_base = max(g for word in words for g in word) + 1
        self.arcs = []
        self.refs = []
        self.count = len(self.cards) + 1
        for panel, (word, row, group) in enumerate(zip(words, rows, groups)):
            assert len(word) == len(row)
            for time, card in enumerate(row, 1):
                vertex = 0
                for position in range(time, 0, -1):
                    self.arcs.append((vertex, word[position - 1], self.count))
                    self.refs.append((panel, time, position))
                    vertex = self.count
                    self.count += 1
                self.arcs.append((vertex, self.reset_base + group, self.cards[card]))
                self.refs.append((panel, time, 0))


def signed_arcs(arcs):
    return [(u, g, v) for a, label, b in arcs
            for u, g, v in ((a, label, b), (b, -label, a))]


class Fold:
    """Event-driven signed fold with one primitive inference per successful merge."""

    def __init__(self, unfolded):
        self.unfolded = unfolded
        self.arcs = signed_arcs(unfolded.arcs)
        self.classes = Classes(unfolded.count)
        transitions = [{} for _ in range(unfolded.count)]
        pending = deque()
        for edge, (source, label, _) in enumerate(self.arcs):
            earlier = transitions[source].setdefault(label, edge)
            if earlier != edge:
                pending.append((earlier, edge))
        self.events = []
        while pending:
            left, right = pending.popleft()
            u, g, v = self.arcs[left]
            x, h, y = self.arcs[right]
            assert g == h and self.root(u) == self.root(x)
            merged = self.classes.join(v, y)
            if merged is None:
                continue
            keep, drop = merged
            self.events.append((left, right))
            for label, edge in transitions[drop].items():
                earlier = transitions[keep].setdefault(label, edge)
                if earlier != edge:
                    pending.append((earlier, edge))
            transitions[drop].clear()
        self.edges = {(self.root(a), g, self.root(b)) for a, g, b in unfolded.arcs}
        self.endpoints = {card: self.root(node) for card, node in unfolded.cards.items()}
        self.collisions = [(a, b) for a, b in combinations(self.endpoints, 2)
                           if self.endpoints[a] == self.endpoints[b]]

    def root(self, node):
        return self.classes.root(node)

    def proof(self):
        """A shared DAG for every merged distinct-glyph pair, with original references."""
        adjacency = defaultdict(list)
        for time, (left, right) in enumerate(self.events):
            a, b = self.arcs[left][2], self.arcs[right][2]
            adjacency[a].append((b, time))
            adjacency[b].append((a, time))
        forest = {}
        for node in adjacency:
            if node in forest:
                continue
            forest[node] = (0, None, None)
            pending = [node]
            while pending:
                parent = pending.pop()
                for child, event in adjacency[parent]:
                    if child not in forest:
                        forest[child] = (forest[parent][0] + 1, parent, event)
                        pending.append(child)

        needed = set()
        cards = self.unfolded.cards
        pending = [(cards[a], cards[b], len(self.events)) for a, b in self.collisions]
        while pending:
            a, b, before = pending.pop()
            while a != b:
                if forest[a][0] < forest[b][0]:
                    a, b = b, a
                _, a, event = forest[a]
                assert event < before
                if event not in needed:
                    needed.add(event)
                    left, right = self.events[event]
                    pending.append((self.arcs[left][0], self.arcs[right][0], event))

        def ref(edge):
            return (*self.unfolded.refs[edge // 2], 1 if edge % 2 == 0 else -1)

        return {"pairs": self.collisions,
                "merges": [[ref(edge) for edge in self.events[time]] for time in sorted(needed)]}


@dataclass(frozen=True)
class Trie:
    prefixes: dict
    resets: dict
    positions: dict
    cards: dict
    signed: dict
    roots: list
    rounds: int


def trie_from_csv(words, rows, groups):
    """Independent construction where reverse words share literal prefixes before folding."""
    cards = {glyph: i for i, glyph in enumerate(sorted(set().union(*rows)), 1)}
    next_id = len(cards) + 1
    reset_base = max(map(max, words)) + 1
    prefix_edges, reset_edges, positions = {}, {}, {}
    for panel in range(len(rows)):
        for index, card in enumerate(rows[panel], 1):
            vertex = 0
            for offset, label in enumerate(words[panel][:index][::-1]):
                key = vertex, label
                if key not in prefix_edges:
                    prefix_edges[key] = next_id
                    next_id += 1
                vertex = prefix_edges[key]
                positions[panel, index, index - offset] = vertex
            positions[panel, index, 0] = cards[card]
            reset_edges[panel, index] = (vertex, reset_base + groups[panel], cards[card])
    arcs = [(a, g, b) for (a, g), b in prefix_edges.items()] + list(reset_edges.values())
    transitions, rounds, roots = fold_arcs(signed_arcs(arcs), next_id)
    return Trie(prefix_edges, reset_edges, positions, cards, transitions, roots, rounds)


def match_fold(unfolded, fold, trie):
    """Crosswalk all original incidences and require both signed edge sets to match."""
    roots = trie.roots
    to_primary = {roots[0]: fold.root(0)}
    to_trie = {fold.root(0): roots[0]}
    assert len(unfolded.arcs) == len(trie.positions)
    for (a, g, b), ref in zip(unfolded.arcs, unfolded.refs):
        p, t, j = ref
        v = trie.positions[ref]
        u = 0 if j == t else trie.positions[p, t, j + 1]
        if j:
            assert trie.prefixes[u, g] == v
        else:
            assert trie.resets[p, t] == (u, g, v)
        for primary, other in ((fold.root(a), roots[u]), (fold.root(b), roots[v])):
            assert to_primary.setdefault(other, primary) == primary
            assert to_trie.setdefault(primary, other) == other
    assert len(to_primary) == len(to_trie) == len(set(roots))
    assert len(to_primary) == unfolded.count - len(fold.events)
    assert {card: to_primary[roots[node]] for card, node in trie.cards.items()} == fold.endpoints
    independently = {(to_primary[u], g, to_primary[v]) for (u, g), v in trie.signed.items()}
    assert independently == set(signed_arcs(fold.edges))
    graph = None if fold.collisions else Graph(
        tuple(sorted(to_trie)), tuple(fold.endpoints.values()), fold.root(0), tuple(sorted(fold.edges))
    )
    return graph, to_primary


def eye_inputs():
    framed = w160.load_rows()
    csv = csv_rows()
    assert framed == csv
    return framed, csv


def catalogue_inputs(framed, csv, name):
    primary, stats = catalogue(framed, RECIPES[name])
    other, _, _ = independent_catalogue(csv, RECIPES[name])
    assert primary == other
    origins = build_graph(framed, primary, "all", TARGET, False)
    incidence = replay_incidence(csv, other, "all", TARGET, False)
    assert origins.labels == incidence.labels
    assert origins.components[TARGET] == (TARGET,)
    assert all(TARGET not in column for column in incidence.columns.values())
    assert all(sources == incidence.origins(*cells) for cells, sources in origins.edges.items())
    assert all(pair in origins.edges for cells in incidence.columns.values()
               for pair in combinations(sorted(cells), 2))
    return (action_words(framed, origins.labels), action_words(csv, incidence.labels),
            origins, other, stats)
