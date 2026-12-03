"""Equality closure and physical-edge certificates for static codewords."""

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Edge:
    body: int
    cell: int
    overlap: int
    offset: int

    def as_list(self):
        return [self.body, self.cell, self.overlap, self.offset]


class Closure:
    def __init__(self, labels, width):
        self.labels = tuple(labels)
        self.width = width
        self.label_index = {label: index for index, label in enumerate(labels)}
        self.parent = list(range(len(labels) * width))
        self.sizes = [1] * len(self.parent)
        self.forest = [[] for _ in self.parent]

    def vertex(self, label, component):
        return self.label_index[label] * self.width + component

    def root(self, vertex):
        while vertex != self.parent[vertex]:
            self.parent[vertex] = self.parent[self.parent[vertex]]
            vertex = self.parent[vertex]
        return vertex

    def merge(self, left, right, edge):
        left_root, right_root = self.root(left), self.root(right)
        if left_root == right_root:
            return
        self.forest[left].append((right, edge))
        self.forest[right].append((left, edge))
        if self.sizes[left_root] < self.sizes[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self.sizes[left_root] += self.sizes[right_root]

    def add_adjacency(self, body, cell, a, b, overlap):
        for offset in range(overlap):
            left = self.vertex(a, self.width - overlap + offset)
            right = self.vertex(b, offset)
            self.merge(left, right, Edge(body, cell, overlap, offset))

    def add_body(self, body_index, body, schedule, phase):
        for cell, (a, b) in enumerate(zip(body, body[1:])):
            overlap = schedule[(cell + phase) % len(schedule)]
            self.add_adjacency(body_index, cell, a, b, overlap)

    def component_vector(self):
        minimum = {}
        return tuple(minimum.setdefault(self.root(vertex), vertex) for vertex in range(len(self.parent)))

    def evidence(self, labels, coordinates):
        """Return the union of tree paths joining the selected label coordinates."""
        edges = set()
        for component in coordinates:
            target = {self.vertex(label, component) for label in labels[1:]}
            start = self.vertex(labels[0], component)
            predecessor = {start: (None, None)}
            queue = deque([start])
            while queue and not target.issubset(predecessor):
                current = queue.popleft()
                for neighbor, edge in self.forest[current]:
                    if neighbor not in predecessor:
                        predecessor[neighbor] = (current, edge)
                        queue.append(neighbor)
            for vertex in target:
                while vertex != start:
                    vertex, edge = predecessor[vertex]
                    edges.add(edge)
        return sorted([edge.as_list() for edge in edges])


@dataclass
class Decision:
    duplicate: Optional[list]
    distinct_words: int
    largest_boundary: Optional[list]

    @property
    def overflow(self):
        if self.largest_boundary is not None and len(self.largest_boundary) > 30:
            return self.largest_boundary[:31]
        return None

    @property
    def survives(self):
        return self.duplicate is None and self.overflow is None


def decide(labels, width, components):
    groups = defaultdict(list)
    boundary = defaultdict(list)
    for index, label in enumerate(labels):
        word = components[index * width:(index + 1) * width]
        groups[word].append(label)
        if width == 5:
            boundary[word[:2] + word[3:]].append(label)
    duplicate = next((group[:2] for group in groups.values() if len(group) > 1), None)
    return Decision(duplicate, len(groups), max(boundary.values(), key=len, default=None))


def analyze(bodies, labels, width, schedule, phases):
    closure = Closure(labels, width)
    for index, (body, phase) in enumerate(zip(bodies, phases)):
        closure.add_body(index, body, schedule, phase)
    return closure
