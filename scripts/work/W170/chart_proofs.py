"""Sparse certificates for equal-copy constraints on unnamed charts.

Each input equation connects two abstract inverse-chart slots. Neither this
forest elimination nor the full-equation check assigns any of those slots.
"""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Edge:
    left: tuple
    right: tuple
    source: tuple
    target: tuple

    @property
    def delta(self):
        return self.right[1] - self.left[1]


def add_scaled(destination, source, factor, modulus):
    for key, coefficient in source.items():
        value = (destination.get(key, 0) + factor * coefficient) % modulus
        if value:
            destination[key] = value
        else:
            destination.pop(key, None)


def paths_in_forest(edges, modulus):
    schema = defaultdict(list)
    for index, edge in edges.items():
        schema[edge.source].append((edge.target, index, 1))
        schema[edge.target].append((edge.source, index, -1))
    paths, components = {}, []
    for root in sorted(schema):
        if root in paths:
            continue
        todo = deque([root])
        paths[root] = {}
        component = []
        while todo:
            node = todo.popleft()
            component.append(node)
            for other, index, direction in schema[node]:
                if other not in paths:
                    paths[other] = paths[node].copy()
                    paths[other][index] = direction % modulus
                    todo.append(other)
        components.append(component)
    return paths, components


def offset_row(terms, edges, free_offsets, modulus):
    row = defaultdict(int)
    rhs = 0
    for index, coefficient in terms.items():
        edge = edges[index]
        if free_offsets:
            row[edge.left[0]] += coefficient
            row[edge.right[0]] -= coefficient
        rhs += coefficient * edge.delta
    return {name: value % modulus for name, value in row.items() if value % modulus}, rhs % modulus


def reduce_row(row, rhs, witness, basis, modulus):
    for column in sorted(basis):
        if column in row:
            prior, prior_rhs, prior_witness = basis[column]
            factor = -row[column]
            add_scaled(row, prior, factor, modulus)
            add_scaled(witness, prior_witness, factor, modulus)
            rhs = (rhs + factor * prior_rhs) % modulus
    return rhs


def certify(edges, free_offsets, modulus=83):
    paths, components = paths_in_forest(edges, modulus)
    basis = {}
    for index, edge in edges.items():
        witness = {index: 1}
        add_scaled(witness, paths[edge.source], 1, modulus)
        add_scaled(witness, paths[edge.target], -1, modulus)
        if not witness:
            continue
        row, rhs = offset_row(witness, edges, free_offsets, modulus)
        rhs = reduce_row(row, rhs, witness, basis, modulus)
        if not row:
            if rhs:
                return {'kind': 'inconsistent', 'terms': sorted(witness.items())}
            continue
        column = min(row)
        multiply = pow(row[column], -1, modulus)
        basis[column] = ({key: value * multiply % modulus for key, value in row.items()},
                         rhs * multiply % modulus,
                         {key: value * multiply % modulus for key, value in witness.items()})

    for component in components:
        signatures = {}
        for node in sorted(component):
            witness = paths[node].copy()
            row, rhs = offset_row(witness, edges, free_offsets, modulus)
            rhs = reduce_row(row, rhs, witness, basis, modulus)
            signature = (node[0], tuple(sorted(row.items())), rhs)
            if signature in signatures:
                other, prior_witness = signatures[signature]
                add_scaled(witness, prior_witness, -1, modulus)
                return {'kind': 'tie', 'terms': sorted(witness.items()), 'same_rank_nodes': [other, node]}
            signatures[signature] = (node, witness)
    return None


def reference_kind(edges, free_offsets, modulus=83):
    """Independent elimination on all slot columns and all active offsets."""
    symbols = set()
    bodies = sorted({cell[0] for edge in edges.values() for cell in (edge.left, edge.right)})
    body_index = {name: 2 * modulus + i for i, name in enumerate(bodies)}
    constant = 2 * modulus + len(bodies)
    matrix = {}

    def reduced(entries):
        vector = {k: v % modulus for k, v in entries.items() if v % modulus}
        for pivot in sorted(matrix):
            scale = vector.get(pivot, 0)
            if scale:
                for column, value in matrix[pivot].items():
                    side = (vector.get(column, 0) - scale * value) % modulus
                    if side:
                        vector[column] = side
                    else:
                        vector.pop(column, None)
        return vector

    for edge in edges.values():
        a = edge.source[0] * modulus + edge.source[1]
        b = edge.target[0] * modulus + edge.target[1]
        symbols.update((a, b))
        vector = Counter({b: 1, constant: edge.delta})
        vector[a] -= 1
        if free_offsets:
            vector[body_index[edge.right[0]]] -= 1
            vector[body_index[edge.left[0]]] += 1
        row = reduced(vector)
        if row:
            pivot = min(row)
            if pivot == constant:
                return 'inconsistent'
            denominator = pow(row[pivot], -1, modulus)
            matrix[pivot] = {column: (value * denominator) % modulus for column, value in row.items()}

    seen = set()
    for symbol in sorted(symbols):
        signature = (symbol // modulus, tuple(sorted(reduced({symbol: 1}).items())))
        if signature in seen:
            return 'tie'
        seen.add(signature)
    return None


def verify(proof, edges, free_offsets, modulus=83):
    support = [index for index, _ in proof['terms']]
    assert support and len(set(support)) == len(support)
    symbols, offsets = Counter(), Counter()
    rhs = 0
    for index, coefficient in proof['terms']:
        assert 0 < coefficient < modulus
        edge = edges[index]
        symbols[edge.source] -= coefficient
        symbols[edge.target] += coefficient
        offsets[edge.left[0]] += coefficient
        offsets[edge.right[0]] -= coefficient
        rhs += coefficient * edge.delta
    assert not free_offsets or all(value % modulus == 0 for value in offsets.values())
    remainder = {node: value % modulus for node, value in symbols.items() if value % modulus}
    if proof['kind'] == 'inconsistent':
        assert not remainder and rhs % modulus != 0
    else:
        assert proof['kind'] == 'tie'
        a, b = map(tuple, proof['same_rank_nodes'])
        assert a[0] == b[0] and a[1] != b[1]
        assert remainder == {a: modulus - 1, b: 1} and rhs % modulus == 0
