"""Bounded exact cyclic-isotope completion through letter forms and component offsets."""

from collections import Counter
from itertools import combinations
import sys
from time import process_time

from common import ROOT

sys.path.insert(0, str(ROOT / "scripts/work/W076"))
from linear import add_scaled, echelon, reduce_coefficients


class SearchLimit(Exception):
    """The search cut off before proving existence or nonexistence."""


class Budget:
    def __init__(self, nodes, deadline):
        self.limit = nodes
        self.deadline = deadline
        self.letter_nodes = 0
        self.offset_nodes = 0

    def visit(self, letter):
        if self.letter_nodes + self.offset_nodes >= self.limit or process_time() >= self.deadline:
            raise SearchLimit
        if letter:
            self.letter_nodes += 1
        else:
            self.offset_nodes += 1


def rotate(mask, offset, p):
    return ((mask << offset) | (mask >> (p - offset))) & ((1 << p) - 1)


def bits(mask):
    while mask:
        value = mask & -mask
        yield value.bit_length() - 1
        mask ^= value


def forest(cells, p, reverse):
    adjacency = {}
    for x, b, y in cells:
        adjacency.setdefault(x, []).append((p + y, b, 1))
        adjacency.setdefault(p + y, []).append((x, b, -1))
    potentials, components = {}, []
    for root in sorted(adjacency, reverse=reverse):
        if root in potentials:
            continue
        potentials[root] = {}
        vertices = [root]
        pending = [root]
        while pending:
            vertex = pending.pop()
            for other, letter, sign in sorted(adjacency[vertex], reverse=reverse):
                if other not in potentials:
                    expression = dict(potentials[vertex])
                    add_scaled(expression, {letter: 1}, sign, p)
                    potentials[other] = expression
                    pending.append(other)
                    vertices.append(other)
        components.append(tuple(sorted(vertices)))

    equations = []
    for x, b, y in (reversed(cells) if reverse else cells):
        cycle = dict(potentials[x])
        add_scaled(cycle, {b: 1}, 1, p)
        add_scaled(cycle, potentials[p + y], -1, p)
        equations.append(cycle)
    return potentials, components, equations


def reduce_packet(cells, p, reverse):
    potentials, components, equations = forest(cells, p, reverse)
    labels = sorted({b for _, b, _ in cells})
    constant = p
    if labels:
        equations.append({labels[0]: 1})
    if len(labels) >= 2:
        equations.append({labels[1]: 1, constant: p - 1})
    basis, _ = echelon(equations, p)
    if constant in basis:
        return None
    reduced = {v: reduce_coefficients(expression.copy(), basis, p) for v, expression in potentials.items()}
    letters = {b: reduce_coefficients({b: 1}, basis, p) for b in labels}
    groups = [list(letters.values())]
    for component in components:
        groups.extend([[reduced[v] for v in component if bool(v < p) == side] for side in (True, False)])

    inequalities = []
    for group in groups:
        for left, right in combinations(group, 2):
            diff = dict(left)
            add_scaled(diff, right, -1, p)
            constant_value = diff.pop(constant, 0)
            if not diff:
                if not constant_value:
                    return None
                continue
            inequalities.append((diff, constant_value))
    free = sorted(set(labels) - basis.keys())
    return reduced, components, letters, inequalities, free


def compile_inequalities(inequalities, free, p, reverse):
    frequency = Counter(label for expression, _ in inequalities for label in expression)
    order = sorted(free, key=lambda b: (frequency[b], b), reverse=reverse)
    index = {label: i for i, label in enumerate(order)}
    grouped = {label: {} for label in order}
    for terms, constant in inequalities:
        last = max(terms, key=index.__getitem__)
        inverse = pow(terms[last], -1, p)
        prefix = tuple(sorted((label, -coefficient * inverse % p)
                              for label, coefficient in terms.items() if label != last))
        mask = grouped[last].get(prefix, 0)
        grouped[last][prefix] = mask | 1 << (-constant * inverse % p)
    return order, grouped


def component_patterns(potentials, components, values, p):
    shapes = []
    coordinates = {}
    for component in components:
        row_bits = output_bits = 0
        for vertex in component:
            coord = sum(values[b] * coefficient for b, coefficient in potentials[vertex].items()) % p
            coordinates[vertex] = coord
            if vertex < p:
                assert not row_bits & (1 << coord)
                row_bits |= 1 << coord
            else:
                assert not output_bits & (1 << coord)
                output_bits |= 1 << coord
        shapes.append((row_bits, output_bits))
    return shapes, coordinates


def place_components(shapes, components, p, reverse, budget):
    if not shapes:
        return {}
    anchor = max(range(len(shapes)), key=lambda k: (len(components[k]), k if reverse else -k))
    base_x, base_y = shapes[anchor]
    shifts = list(range(p - 1, -1, -1) if reverse else range(p))
    options = {
        index: [(offset, rx, ry) for offset in shifts
                for rx, ry in [(rotate(x, offset, p), rotate(y, offset, p))]
                if not (rx & base_x or ry & base_y)]
        for index, (x, y) in enumerate(shapes) if index != anchor
    }

    def pack(remaining, used_x, used_y):
        budget.visit(letter=False)
        if not remaining:
            return {}
        best, available = None, None
        for index in remaining:
            possible = [(offset, x, y) for offset, x, y in options[index] if not (x & used_x or y & used_y)]
            if not possible:
                return None
            if available is None or len(possible) < len(available):
                best, available = index, possible
        following = tuple(index for index in remaining if index != best)
        for offset, x, y in available:
            tail = pack(following, used_x | x, used_y | y)
            if tail is not None:
                tail[best] = offset
                return tail
        return None

    offsets = pack(tuple(sorted(options, reverse=reverse)), base_x, base_y)
    if offsets is not None:
        offsets[anchor] = 0
    return offsets


def extend_chart(partial, p):
    unused = iter(sorted(set(range(p)) - set(partial.values())))
    return [partial[i] if i in partial else next(unused) for i in range(p)]


def replay_chart(cells, chart, p):
    row, letters, output = (chart[name] for name in ("row", "letter", "output"))
    assert set(row) == set(letters) == set(output) == set(range(p))
    glyph_for_coord = {coordinate: glyph for glyph, coordinate in enumerate(output)}
    assert all(glyph_for_coord[(row[x] + letters[b]) % p] == y for x, b, y in cells)


def complete(cells, p, reverse, node_limit, deadline):
    budget = Budget(node_limit, deadline)
    prepared = reduce_packet(cells, p, reverse)
    if prepared is None:
        return {"status": "UNSAT", "reason": "linear", "letter_nodes": 0, "offset_nodes": 0}
    potentials, components, letters, inequalities, free = prepared
    order, grouped = compile_inequalities(inequalities, free, p, reverse)
    values = {p: 1}
    full_mask = (1 << p) - 1

    def search(depth):
        budget.visit(letter=True)
        if depth == len(order):
            shapes, coord = component_patterns(potentials, components, values, p)
            shifts = place_components(shapes, components, p, reverse, budget)
            if shifts is None:
                return None
            charted = {v: (coord[v] + shifts[i]) % p for i, component in enumerate(components) for v in component}
            ranked = {b: sum(values[v] * weight for v, weight in terms.items()) % p for b, terms in letters.items()}
            return {
                "row": extend_chart({v: n for v, n in charted.items() if v < p}, p),
                "letter": extend_chart(ranked, p),
                "output": extend_chart({v - p: n for v, n in charted.items() if v >= p}, p),
            }
        label = order[depth]
        forbidden = 0
        for expression, base in grouped[label].items():
            offset = sum(coefficient * values[earlier] for earlier, coefficient in expression) % p
            forbidden |= rotate(base, offset, p)
            if forbidden == full_mask:
                return None
        possible = list(bits(full_mask ^ forbidden))
        for value in (reversed(possible) if reverse else possible):
            values[label] = value
            witness = search(depth + 1)
            if witness is not None:
                return witness
        return None

    details = {
        "letter_dimensions": len(free), "components": len(components),
        "largest_component": max(map(len, components), default=0),
        "inequalities": len(inequalities), "groups": sum(map(len, grouped.values())),
    }
    try:
        witness = search(0)
    except SearchLimit:
        status = "UNKNOWN"
        witness = None
    else:
        status = "SAT" if witness else "UNSAT"
        if witness:
            replay_chart(cells, witness, p)
    return {
        "status": status, "reason": "search", "chart": witness, **details,
        "letter_nodes": budget.letter_nodes, "offset_nodes": budget.offset_nodes,
    }
