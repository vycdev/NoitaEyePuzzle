"""Independent set reconstruction and implication proof for the clock roles."""

from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W086"))
from replay import physical_panels


def physical_bodies():
    return tuple(tuple(cell[3] for cell in cells[1:]) for cells in physical_panels().values())


def supports(packet, period, origins):
    observed = [set() for _ in range(period)]
    for body, origin in zip(packet, origins):
        for index, glyph in enumerate(body):
            observed[(index + origin) % period].add(glyph)
    return tuple(observed)


def intersections(observed):
    return tuple(left.intersection(right) for left, right in zip(observed, (*observed[1:], observed[0])))


class Implications:
    def __init__(self, size):
        self.outgoing = [[] for _ in range(size)]
        self.incoming = [[] for _ in range(size)]

    def imply(self, left, right):
        self.outgoing[left].append(right)
        self.incoming[right].append(left)

    def forbid(self, left, right):
        self.imply(left, right ^ 1)
        if left != right:
            self.imply(right, left ^ 1)

    def solve(self):
        finished = []
        seen = set()

        def finish(node):
            seen.add(node)
            for other in self.outgoing[node]:
                if other not in seen:
                    finish(other)
            finished.append(node)

        for node in range(len(self.outgoing)):
            if node not in seen:
                finish(node)

        component = [-1] * len(self.outgoing)

        def assign(node, number):
            component[node] = number
            for other in self.incoming[node]:
                if component[other] == -1:
                    assign(other, number)

        for number, node in enumerate(reversed(finished)):
            if component[node] == -1:
                assign(node, number)
        if any(component[i] == component[i + 1] for i in range(0, len(component), 2)):
            return None
        return tuple(component[i + 1] > component[i] for i in range(0, len(component), 2))


def check_roles(observed, alphabet, roles=False):
    if any(len(channel) > alphabet for channel in observed):
        return "capacity", None
    overlap = intersections(observed)
    if max(map(len, overlap)) > 2:
        return "intersection", None
    neighbors = list(zip((*overlap[-1:], *overlap[:-1]), overlap))
    for incoming, outgoing in neighbors:
        if len(incoming) == len(outgoing) == 2 and len(incoming.intersection(outgoing)) != 1:
            return "two_two", None
    glyphs = [(phase, glyph) for phase, channel in enumerate(overlap) for glyph in sorted(channel)]
    variables = {pair: 2 * index for index, pair in enumerate(glyphs)}
    graph = Implications(2 * len(variables))
    for phase, channel in enumerate(overlap):
        if len(channel) == 2:
            first, second = (variables[phase, glyph] for glyph in channel)
            graph.forbid(first, second)
            graph.forbid(first + 1, second + 1)
    for phase, (incoming, outgoing) in enumerate(neighbors):
        previous = (phase - 1) % len(observed)
        for old, new in product(incoming, outgoing):
            left = variables[previous, old]
            right = variables[phase, new]
            if old == new:
                # Only the incoming end and outgoing start of B can be the same glyph.
                graph.forbid(left + 1, left + 1)
                graph.forbid(right, right)
            else:
                # Distinct glyphs cannot both claim B.
                graph.forbid(left, right + 1)
    solutions = graph.solve()
    if solutions is None:
        return "roles", None
    return "passes", dict(zip(glyphs, solutions)) if roles else None


class Literal:
    def __init__(self, packet, period, alphabet):
        self.period = period
        self.alphabet = alphabet
        self.tables = tuple(
            tuple(tuple(local[(phase - origin) % period] for phase in range(period))
                  for origin in range(period))
            for local in (tuple(frozenset(body[q::period]) for q in range(period)) for body in packet)
        )

    @staticmethod
    def merge(left, right):
        return tuple(a.union(b) for a, b in zip(left, right))

    def check(self, occupied):
        return check_roles(occupied, self.alphabet)[0]


def describe(packet, period, origins, alphabet):
    observed = supports(packet, period, origins)
    overlap = intersections(observed)
    status, roles = check_roles(observed, alphabet, roles=True)
    bad_middle = [
        phase for phase, right in enumerate(overlap)
        if len(right) == len(overlap[phase - 1]) == 2 and len(right & overlap[phase - 1]) != 1
    ]
    return {
        "origins": origins,
        "status": status,
        "support_sizes": list(map(len, observed)),
        "intersections": [sorted(shared) for shared in overlap],
        "over_two": [q for q, shared in enumerate(overlap) if len(shared) > 2],
        "bad_two_two_middles": bad_middle,
        "role_choices": len(roles) if roles is not None else None,
    }
