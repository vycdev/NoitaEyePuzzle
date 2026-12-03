"""Build W193's fixed-top partial bijections and replay their colorings."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W171"))
from audit import RECIPES, action_words, build_graph, catalogue, independent_catalogue
from audit import replay_incidence, w160
from finite_bound import adjacency, color as greedy_color
from returns import fold_arcs
from transport import breadth_first, crosswalk, quotient, trie_quotient

RESULTS = ROOT / "results/work/W193"
GENERATED = ROOT / "generated/work_W193"
CSV_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


@dataclass(frozen=True)
class Graph:
    vertices: tuple
    glyphs: tuple
    top: int
    edges: tuple

    def induced(self):
        fixed = {self.top, *self.glyphs}
        selected = fixed | set(sorted(set(self.vertices) - fixed)[:200])
        return Graph(tuple(sorted(selected)), self.glyphs, self.top,
                     tuple(edge for edge in self.edges if edge[0] in selected and edge[2] in selected))

    def oriented(self):
        out = {node: {} for node in self.vertices}
        for u, g, v in self.edges:
            assert out[u].setdefault(g, v) == v
            assert out[v].setdefault(-g, u) == u
        return out

    def check(self, colors, limit):
        assert colors.keys() == set(self.vertices)
        assert all(type(c) is int and 0 <= c < limit for c in colors.values())
        assert len({colors[v] for v in self.glyphs}) == len(self.glyphs)
        return verify_arcs((colors[u], g, colors[v]) for u, g, v in self.edges)


def verify_arcs(arcs):
    """Scan independently by sorting integer triples on each side."""
    arcs = tuple(arcs)
    for edges in (arcs, tuple((v, g, u) for u, g, v in arcs)):
        ordered = sorted((g, u, v) for u, g, v in edges)
        for (g, a, b), (h, c, d) in zip(ordered, ordered[1:]):
            assert (g, a) != (h, c) or b == d
    return len(arcs)


def csv_rows():
    rows = {name: [] for name in CSV_NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for item in csv.DictReader(handle):
            seq = rows[item["message"]]
            assert int(item["index"]) == len(seq)
            a, b, c = map(int, item["digits_base5"])
            value = (a * 5 + b) * 5 + c
            assert value == int(item["value"])
            seq.append(value)
    return tuple(tuple(rows[name]) for name in CSV_NAMES)


def eye_graph(framed, csv_framed, recipe):
    patterns, stats = catalogue(framed, recipe)
    alternative, _, _ = independent_catalogue(csv_framed, recipe)
    assert patterns == alternative
    primary = build_graph(framed, patterns, "all", w160.TARGET, False)
    incidence = replay_incidence(csv_framed, alternative, "all", w160.TARGET, False)
    assert primary.labels == incidence.labels
    assert primary.components[w160.TARGET] == (w160.TARGET,)
    assert all(w160.TARGET not in column for column in incidence.columns.values())
    assert all(origins == incidence.origins(*cells) for cells, origins in primary.edges.items())
    assert all(pair in primary.edges for col in incidence.columns.values()
               for pair in combinations(sorted(col), 2))
    words = action_words(framed, primary.labels)
    alt_words = action_words(csv_framed, incidence.labels)
    assert words == alt_words
    rows = tuple(row[1:] for row in framed)
    csv_body = tuple(row[1:] for row in csv_framed)
    folded, outgoing, card_nodes = quotient(words, rows)
    assert len(card_nodes) == 83
    trie = trie_quotient(alt_words, csv_body)
    back, rounds = crosswalk(folded, trie, outgoing, card_nodes)
    graph = Graph(tuple(sorted(back.values())), tuple(card_nodes.values()), folded.root(0),
                  tuple(sorted((u, g, v) for u, out in outgoing.items() for g, v in out.items() if g > 0)))
    assert len(graph.vertices) == folded.class_count
    details = {
        "patterns": stats["patterns"], "instances": stats["instances"],
        "columns": len(incidence.columns), "operation_classes": len(set().union(*words)),
        "original_edges": len(folded.edges), "trie_passes": rounds,
        "unlinked_action": words[w160.TARGET[0]][w160.TARGET[1] - 1],
    }
    return graph, words, rows, folded, trie, back, details


def replay_eye(graph, colors, trie, back):
    graph.check(colors, 83)
    transitions, positions, glyphs, roots, _ = trie
    available = colors.keys()
    observed = {back[roots[node]] for node in glyphs.values()}
    assert observed == set(graph.glyphs)
    physical = (
        (colors[back[u]], g, colors[back[v]])
        for (u, g), v in transitions.items()
        if g > 0 and back[u] in available and back[v] in available
    )
    incidence_edges = {(back[u], g, back[v]) for (u, g), v in transitions.items()
                       if g > 0 and back[u] in available and back[v] in available}
    assert incidence_edges == set(graph.edges)
    count = verify_arcs(physical)
    assert count == len(graph.edges)
    return count, len(positions)


def projected_coloring(graph):
    pairs, _ = breadth_first(graph.oriented(), graph.glyphs)
    glyphs = set(graph.glyphs)
    physical = set(graph.vertices) - glyphs
    assert all((u in glyphs) == (v in glyphs) for u, v in pairs)
    difference = adjacency((u, v) for u, v in pairs if u in physical)
    for v in sorted(physical):
        difference.setdefault(v, set())
    order, classes, count = greedy_color(difference, physical)
    colors = {node: i - 1 for node, i in zip(order, classes)}
    colors.update({node: i for i, node in enumerate(graph.glyphs)})
    assert len(colors) == len(graph.vertices)
    assert all(colors[a] != colors[b] for a, b in pairs)
    failures = 0
    forward = {}
    inverse = {}
    for a, generator, b in graph.edges:
        x, y = colors[a], colors[b]
        failures += forward.setdefault((generator, x), y) != y
        failures += inverse.setdefault((generator, y), x) != x
    return colors, {
        "transported_pairs": len(pairs) - len(glyphs) * (len(glyphs) - 1) // 2,
        "physical_colors": count,
        "all_colors": max(count, len(glyphs)),
        "first_entry_transition_conflicts": failures,
    }


def run_graph(runs, cards):
    """Trie fold for words with a possible observation before the first action."""
    top = 0
    glyphs = {card: i for i, card in enumerate(cards, 1)}
    next_vertex = 1 + len(cards)
    reset_base = max((label for word, _ in runs for label in word), default=0) + 1
    prefix_edges = {}
    resets = []
    for run, (word, observed) in enumerate(runs):
        assert len(observed) == len(word) + 1
        for index, card in enumerate(observed):
            if card is None:
                continue
            vertex = top
            for label in reversed(word[:index]):
                key = vertex, label
                destination = prefix_edges.setdefault(key, next_vertex)
                next_vertex += destination == next_vertex
                vertex = destination
            resets.append((vertex, reset_base + run, glyphs[card]))
    positive = [(a, g, b) for (a, g), b in prefix_edges.items()] + resets
    oriented = positive + [(b, -g, a) for a, g, b in positive]
    transitions, _, roots = fold_arcs(oriented, next_vertex)
    glyph_nodes = tuple(roots[x] for x in glyphs.values())
    if len(set(glyph_nodes)) != len(glyph_nodes):
        return None, reset_base
    return Graph(tuple(sorted(set(roots))), glyph_nodes, roots[top],
                 tuple(sorted((u, g, v) for (u, g), v in transitions.items() if g > 0))), reset_base


@dataclass(frozen=True)
class Run:
    panel: int
    cut: int
    word: tuple
    observed: tuple


def split_runs(words, rows):
    frequencies = Counter(label for word in words for label in word)
    runs = []
    for panel, (word, observed) in enumerate(zip(words, rows)):
        cuts = [i for i, g in enumerate(word, 1) if frequencies[g] == 1]
        boundaries = (0, *cuts, len(word) + 1)
        for left, right in zip(boundaries, boundaries[1:]):
            readings = ((None, *observed[:right - 1]) if left == 0
                        else observed[left - 1:right - 1])
            runs.append(Run(panel, left, word[left:right - 1], readings))
    assert sum(sum(card is not None for card in r.observed) for r in runs) == sum(map(len, rows))
    assert len(runs) == len(words) + sum(n == 1 for n in frequencies.values())
    return runs


def components(runs):
    """Group runs that share an action, leaving empty runs as singleton factors."""
    memberships = defaultdict(set)
    for i, run in enumerate(runs):
        for g in run.word:
            memberships[g].add(i)
    seen = set()
    factors = []
    for i in range(len(runs)):
        if i in seen:
            continue
        factor = {i}
        seen.add(i)
        pending = [i]
        while pending:
            for g in runs[pending.pop()].word:
                new = memberships[g] - seen
                seen.update(new)
                factor.update(new)
                pending.extend(new)
        factors.append(tuple(sorted(factor)))
    owner = {}
    for group, indices in enumerate(factors):
        for i in indices:
            for g in runs[i].word:
                assert owner.setdefault(g, group) == group
    return sorted(factors, key=lambda ids: (-sum(len(runs[i].word) for i in ids), ids))
