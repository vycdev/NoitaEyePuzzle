"""Independent physical decoder and two-jump parity-graph replay."""

import json
from collections import defaultdict, deque

from wheel import LENGTHS, MESSAGES, SOURCES


def from_physical_rows():
    records = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    bodies = []
    for name in SOURCES:
        record = records[name]
        rows = record["rows"]
        glyphs = []
        for upper, lower in zip(rows[::2], rows[1::2]):
            triples = (
                ("up", zip(upper[::3], upper[1::3], lower[::3])),
                ("down", zip(lower[2::3], lower[1::3], upper[2::3])),
            )
            interleaved = {}
            covered = 0
            for kind, sequence in triples:
                for column, (a, b, c) in enumerate(sequence):
                    index = 2 * column + (kind == "down")
                    interleaved[index] = (5 * a + b) * 5 + c
                    covered += 3
            assert covered == len(upper) + len(lower)
            glyphs.extend(interleaved[i] for i in range(len(interleaved)))
        assert glyphs == record["values"]
        bodies.append(tuple(glyphs[1:]))
    assert tuple(map(len, bodies)) == LENGTHS
    return tuple(bodies)


def directed_jump(chart, left, right):
    left_coordinate = chart.index(left)
    right_coordinate = chart.index(right)
    positive = (right_coordinate - left_coordinate) % len(chart)
    negative = (left_coordinate - right_coordinate) % len(chart)
    assert positive != negative and positive and negative
    if negative < positive:
        return negative, 1
    return positive, 0


def physical_trace(bodies, chart):
    return tuple(
        tuple(directed_jump(chart, left, right) for left, right in zip(body, body[1:]))
        for body in bodies
    )


def certificate(positions, bodies, chart, common):
    """Expand each selected prefix directly from adjacent physical glyphs."""
    terms = defaultdict(int)
    sign_xor = 0
    cells = []
    for body, jump in positions:
        row = bodies[body]
        distance, sign = directed_jump(chart, row[jump], row[jump + 1])
        sign_xor ^= sign
        terms["orientation", distance] += 1
        terms["start", 0 if common else body] += 1
        for earlier in range(jump):
            prior, _ = directed_jump(chart, row[earlier], row[earlier + 1])
            terms["toggle", prior] += 1
        cells.append({
            "body": body, "body_cells": [jump, jump + 1],
            "raw_cells": [jump + 1, jump + 2], "glyphs": list(row[jump:jump + 2]),
            "magnitude": distance, "sign": sign,
        })
    assert all(value % 2 == 0 for value in terms.values()) and sign_xor == 1
    return cells


class ParityGraph:
    def __init__(self, magnitudes, known, half, common):
        vertices = [
            (kind, d) for kind in ("A", "B") for d in range(1, half + 1)
        ] + [("S", b) for b in range(1 if common else len(magnitudes))]
        adjacency = {node: [] for node in vertices}

        def link(left, right, parity):
            adjacency[left].append((right, parity))
            adjacency[right].append((left, parity))

        for b, lengths in enumerate(magnitudes):
            if (b, 0) in known:
                link(("B", lengths[0]), ("S", 0 if common else b), known[b, 0])
            for i, (earlier, later) in enumerate(zip(lengths, lengths[1:])):
                if (b, i + 1) in known:
                    link(("A", earlier), ("B", later), known[b, i] ^ known[b, i + 1])

        self.components = {}
        self.potential = {}
        self.feasible = True
        self.rank = 0
        self.free = 0
        for root in vertices:
            if root in self.components:
                continue
            self.free += 1
            todo = deque([root])
            self.components[root] = root
            self.potential[root] = 0
            while todo:
                node = todo.popleft()
                for neighbor, parity in adjacency[node]:
                    required = self.potential[node] ^ parity
                    if neighbor not in self.components:
                        self.components[neighbor] = root
                        self.potential[neighbor] = required
                        self.rank += 1
                        todo.append(neighbor)
                    elif required != self.potential[neighbor]:
                        self.feasible = False
        self.solutions = (1 << self.free) if self.feasible else 0
        self.magnitudes = magnitudes
        self.common = common

    def forecast(self, known, training):
        if not self.feasible:
            return []
        forecasts = []
        for b in range(training, len(self.magnitudes)):
            lengths = self.magnitudes[b]
            dependencies = set()
            sign = 0

            def add(node):
                nonlocal sign
                sign ^= self.potential[node]
                dependencies.symmetric_difference_update([self.components[node]])

            add(("S", 0 if self.common else b))
            add(("B", lengths[0]))
            for i, distance in enumerate(lengths):
                if i:
                    add(("A", lengths[i - 1]))
                    add(("B", distance))
                if (b, i) not in known and not dependencies:
                    forecasts.append([b, i, sign])
        return forecasts

    def replay(self, traces):
        assert self.feasible
        for b, trace in enumerate(traces):
            direction = self.potential["S", 0 if self.common else b]
            for distance, sign in trace:
                orientation = self.potential["B", distance]
                assert (orientation ^ direction) == sign
                direction ^= self.potential["A", distance] ^ orientation
