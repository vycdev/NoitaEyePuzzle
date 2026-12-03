"""Exact equality graphs, provenance, and a separate incidence replay."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations

from catalogues import Cell, gap_columns, gap_signature, glyph_pattern, name

Edge = tuple[Cell, Cell]
Origin = tuple[str, int]
LITERAL_SECTION = "literal_section"


def cells_of(rows):
    return tuple((panel, index) for panel, row in enumerate(rows) for index in range(len(row)))


def ordered_pair(a, b):
    return (a, b) if a < b else (b, a)


def add_column(edges, origin, cells):
    for a, b in combinations(sorted(cells), 2):
        edges[a, b].add(origin)


@dataclass
class Graph:
    edges: dict[Edge, set[Origin]]
    adjacency: dict[Cell, set[Cell]]
    components: dict[Cell, tuple[Cell, ...]]
    labels: dict[Cell, Cell]

    @property
    def pairs(self):
        return {pair for group in self.components.values() for pair in combinations(group, 2)}

    def route(self, start, end):
        queue = deque([start])
        predecessor = {start: None}
        while queue and end not in predecessor:
            pivot = queue.popleft()
            for neighbor in sorted(self.adjacency[pivot] - predecessor.keys()):
                predecessor[neighbor] = pivot
                queue.append(neighbor)
        if end not in predecessor:
            return []
        chain = []
        cursor = end
        while cursor is not None:
            chain.append(cursor)
            cursor = predecessor[cursor]
        return chain[::-1]


def build_graph(rows, patterns, scope, omit=None, prefix=False, *, mask=frozenset(), literal=False):
    edges = defaultdict(set)
    for pattern in patterns:
        for column in pattern.core:
            if scope == "anchor" and pattern.signature[column] == ".":
                continue
            cells = [
                (panel, start + column) for panel, start in pattern.starts
                if (panel, start + column) != omit
                and (pattern.signature, (panel, start), column) not in mask
            ]
            add_column(edges, (pattern.signature, column), cells)
    if prefix:
        for left, right in combinations(range(len(rows)), 2):
            for index in range(1, min(len(rows[left]), len(rows[right]))):
                if rows[left][index] != rows[right][index]:
                    break
                add_column(edges, ("", index), [(left, index), (right, index)])
    if literal:
        for left, right in combinations(range(len(rows)), 2):
            start = 0
            stop = min(len(rows[left]), len(rows[right]))
            for index in range(stop + 1):
                if index == stop or rows[left][index] != rows[right][index]:
                    if index - start >= 2:
                        for col in range(start, index):
                            add_column(edges, (LITERAL_SECTION, col), [(left, col), (right, col)])
                    start = index + 1

    vertices = cells_of(rows)
    adjacency = {cell: set() for cell in vertices}
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    labels = {}
    groups = {}
    for seed in vertices:
        if seed in labels:
            continue
        reachable = {seed}
        queue = [seed]
        while queue:
            pivot = queue.pop()
            new = adjacency[pivot] - reachable
            reachable.update(new)
            queue.extend(new)
        groups[seed] = tuple(sorted(reachable))
        labels.update(dict.fromkeys(reachable, seed))
    return Graph(dict(edges), adjacency, groups, labels)


@dataclass
class Incidence:
    memberships: dict[Cell, set[Origin]]
    columns: dict[Origin, set[Cell]]
    labels: dict[Cell, Cell]

    def distance(self, start, end):
        if self.labels[start] != self.labels[end]:
            return None
        queue = deque([(start, 0)])
        seen_cells = {start}
        seen_columns = set()
        while queue:
            current, distance = queue.popleft()
            if current == end:
                return distance
            for key in self.memberships[current] - seen_columns:
                seen_columns.add(key)
                for cell in self.columns[key] - seen_cells:
                    seen_cells.add(cell)
                    queue.append((cell, distance + 1))
        raise AssertionError("independent closure and shortest path disagree")

    def origins(self, a, b):
        # Literal columns use one key per exact prefix, reduced to their index
        # only after intersecting the two cells' memberships.
        return {(label, col) for label, col, *_ in self.memberships[a] & self.memberships[b]}


def replay_incidence(rows, patterns, scope, omit=None, prefix=False, *, mask=frozenset(), literal=False):
    columns = defaultdict(set)
    vertices = cells_of(rows)
    for pattern in patterns:
        width = len(pattern.signature)
        for panel, start in pattern.starts:
            gaps = gap_signature(rows[panel][start:start + width])
            assert glyph_pattern(gaps) == pattern.signature
            repeated = gap_columns(gaps)
            offsets = range(min(repeated), max(repeated) + 1) if scope == "all" else repeated
            for offset in offsets:
                cell = (panel, start + offset)
                if cell != omit and (pattern.signature, (panel, start), offset) not in mask:
                    columns[(pattern.signature, offset)].add(cell)
    if prefix:
        for panel, index in vertices:
            if index > 0:
                columns[("", index, rows[panel][1:index + 1])].add((panel, index))
    if literal:
        # A cell lies in an eligible run exactly when it lies in an
        # equal two-card block. Short-block incidence avoids the run parser.
        for panel, row in enumerate(rows):
            for start in range(len(row) - 1):
                block = row[start:start + 2]
                for index in (start, start + 1):
                    columns[(LITERAL_SECTION, index, start, block)].add((panel, index))

    memberships = defaultdict(set)
    parent = {cell: cell for cell in vertices}

    def root(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for key, column in columns.items():
        first = min(column)
        for cell in column:
            memberships[cell].add(key)
            left, right = sorted((root(first), root(cell)))
            parent[right] = left
    return Incidence(memberships, columns, {cell: root(cell) for cell in vertices})


def checked_graph(rows, patterns, scope, omit=None, prefix=False, *, mask=frozenset(), literal=False):
    graph = build_graph(rows, patterns, scope, omit, prefix, mask=mask, literal=literal)
    replay = replay_incidence(rows, patterns, scope, omit, prefix, mask=mask, literal=literal)
    assert graph.labels == replay.labels
    # Compare every positive edge and independent column pair. This validates
    # missing edges even when the remaining edges imply the same closure.
    for a, b in graph.edges:
        assert graph.edges[a, b] == replay.origins(a, b)
    for column in replay.columns.values():
        for a, b in combinations(column, 2):
            assert ordered_pair(a, b) in graph.edges
    return graph, replay


def describe_path(rows, graphs, a, b):
    graph, replay = graphs
    chain = graph.route(a, b)
    assert replay.distance(a, b) == (len(chain) - 1 if chain else None)
    if not chain:
        return {"path": [], "components": [name(replay.labels[a]), name(replay.labels[b])]}
    steps = []
    for left, right in zip(chain, chain[1:]):
        edge = ordered_pair(left, right)
        sources = []
        assert graph.edges[edge] == replay.origins(left, right)
        for pattern, column in sorted(graph.edges[edge]):
            if pattern == LITERAL_SECTION:
                sources.append([LITERAL_SECTION, column, None])
            elif pattern:
                starts = [name((panel, index - column)) for panel, index in (left, right)]
                sources.append([pattern, column, starts])
            else:
                sources.append(["literal_prefix", column, None])
        steps.append(sources)
    return {
        "path": list(map(name, chain)),
        "cards": [rows[p][i] for p, i in chain],
        "component": name(replay.labels[a]),
        "provenance": steps,
    }


def describe_difference(rows, left, right):
    left_graph = left[0]
    right_graph = right[0]
    left_pairs, right_pairs = left_graph.pairs, right_graph.pairs
    left_only = left_pairs - right_pairs
    right_only = right_pairs - left_pairs
    left_edges, right_edges = set(left_graph.edges), set(right_graph.edges)
    left_edge_only = left_edges - right_edges
    right_edge_only = right_edges - left_edges

    def first_record(pairs):
        if not pairs:
            return None
        a, b = min(pairs)
        return {
            "cells": [name(a), name(b)],
            "left": describe_path(rows, left, a, b),
            "right": describe_path(rows, right, a, b),
        }

    # The first differences are also checked in the incidence model. Positive
    # edge equality within each build and full label equality justify minimality.
    provenance_changes = sum(
        left_graph.edges[edge] != right_graph.edges[edge] for edge in left_edges & right_edges
    )
    return {
        "left_only_pairs": len(left_only), "right_only_pairs": len(right_only),
        "first_left_only_pair": first_record(left_only),
        "first_right_only_pair": first_record(right_only),
        "left_only_edges": len(left_edge_only), "right_only_edges": len(right_edge_only),
        "first_left_only_edge": first_record(left_edge_only),
        "first_right_only_edge": first_record(right_edge_only),
        "shared_edges_with_changed_provenance": provenance_changes,
    }


def linked_runs(rows, graph, left, right, width):
    """Test aligned top returns only along uninterrupted equality runs."""
    a_panel, a_start = left
    b_panel, b_start = right
    linked = [
        graph.labels[a_panel, a_start + col] == graph.labels[b_panel, b_start + col]
        for col in range(width)
    ]
    runs = []
    offset = 0
    while offset < width:
        if not linked[offset]:
            offset += 1
            continue
        start = offset
        while offset < width and linked[offset]:
            offset += 1
        a_top = rows[a_panel][a_start + start - 1]
        b_top = rows[b_panel][b_start + start - 1]
        disagreement = []
        for col in range(start, offset):
            a_card = rows[a_panel][a_start + col]
            b_card = rows[b_panel][b_start + col]
            if (a_card == a_top) != (b_card == b_top):
                disagreement.append({"column": col, "cards": [a_card, b_card]})
        runs.append({
            "columns": [start, offset],
            "preceding_cells": [name((a_panel, a_start + start - 1)), name((b_panel, b_start + start - 1))],
            "preceding_cards": [a_top, b_top],
            "return_disagreements": disagreement,
        })
    return linked, runs
