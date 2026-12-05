"""Rebuild January's columns and derive short transport collision supports."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W371'))
from run import CATALOGUE, eye_models, rebuild_csv
from run_transport import NAMES, diagonal_runs, runs

RESULTS = ROOT / 'results/work/W398'
GENERATED = ROOT / 'generated/work_W398'


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def bitmap(columns):
    return sum(1 << c for c in set(columns))


def save(path, result):
    body = json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n'
    assert path.parent != RESULTS or len(body.encode()) < 2 ** 20
    path.write_text(body, encoding='utf-8')


@dataclass(frozen=True)
class Column:
    id: int
    source: int
    target: int


def geometry(words, enumerate_runs=runs):
    spans = tuple(enumerate_runs(words))
    positions = []
    for p, t, q, u, size in spans:
        positions.append(tuple(((p, t + step + 1), (q, u + step + 1))
                               for step in range(-int(bool(t and u)), size)))
    keys = tuple(sorted({tuple(sorted(pair)) for span in positions for pair in span}))
    ids = {key: i for i, key in enumerate(keys)}
    return spans, keys, tuple(tuple(ids[tuple(sorted(pair))] for pair in span) for span in positions), positions


def bind(shape, rows):
    _, _, ids, positions = shape
    return tuple(tuple(Column(c, rows[p][i - 1], rows[q][j - 1])
                       for c, ((p, i), (q, j)) in zip(columns, span))
                 for columns, span in zip(ids, positions))


def reconstruct():
    physical, csv, origins, catalogue, stats = eye_models(CATALOGUE)
    assert physical.words == csv.words and physical.rows == csv.rows
    shape = geometry(physical.words)
    assert shape == geometry(csv.words, diagonal_runs)
    assert (len(catalogue), stats['instances'], len(origins.edges), len(physical.actions),
            len(physical.clauses), len(shape[0])) == (18, 39, 248, 862, 165, 10)
    return physical, shape


def independent_inventory():
    csv = rebuild_csv()
    shape = geometry(csv.words, diagonal_runs)
    return csv, shape, bind(shape, csv.rows)


def unique_edges(columns):
    by_edge = {}
    for cell in columns:
        by_edge.setdefault((cell.source, cell.target), cell)
    return tuple(by_edge.values())


def local_signs(columns, prime):
    """Return possible signs and a physical two-column reversal obstruction."""
    forward = {edge.source: edge.target for edge in columns}
    assert len(forward) == len({edge.target for edge in columns}) == len(columns)
    fixed = [edge for edge in columns if edge.source == edge.target]
    moved = len(columns) - len(fixed)
    obstruction = tuple(edge.id for edge in fixed[:2])
    if len(obstruction) < 2:
        obstruction = ()
        inverse_union = {}
        for edge in columns:
            for a, b in ((edge.source, edge.target), (edge.target, edge.source)):
                previous = inverse_union.get(a)
                if previous is not None and previous[0] != b:
                    obstruction = tuple(sorted((previous[1], edge.id)))
                    break
                inverse_union[a] = (b, edge.id)
            if obstruction:
                break
    rotation = not (fixed and moved)
    if moved and not fixed and len(columns) < prime:
        # A partial injection consisting entirely of paths is the only
        # incomplete possibility for a nonzero rotation of prime order.
        visited = set()
        for start in forward.keys() - set(forward.values()):
            while start in forward:
                visited.add(start)
                start = forward[start]
        rotation = len(visited) == len(forward)
    elif moved and not fixed:
        start = next(iter(forward))
        end, size = forward[start], 1
        while end != start:
            end, size = forward[end], size + 1
        rotation = size == prime
    return (rotation, not obstruction), obstruction


def retained(columns, deleted):
    return unique_edges(cell for cell in columns if not deleted >> cell.id & 1)


def combine(terms, *scaled_terms):
    combined = Counter(terms)
    for scale, row in scaled_terms:
        for index, coefficient in row.items():
            combined[index] += scale * coefficient
    return {i: k for i, k in combined.items() if k}


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def coefficient_lift(vector, basis, prime):
    if not basis:
        assert all(v % prime == 0 for v in vector)
        return ()
    if len(basis) == 1:
        (u,) = basis
        i = 0 if u[0] % prime else 1
        out = (vector[i] * pow(u[i], -1, prime) % prime,)
    else:
        u, v = basis
        inverse = pow(det(u, v), -1, prime)
        out = det(vector, v) * inverse % prime, det(u, vector) * inverse % prime
    return tuple(k if k <= prime // 2 else k - prime for k in out)


def forest(selected, prime, first_only):
    """Eliminate chart differences along a forest, then offset cycle equations."""
    edges = [(r, cell) for r, columns in enumerate(selected) for cell in columns]
    neighbours = defaultdict(list)
    for index, (r, cell) in enumerate(edges):
        a, b = cell.source, cell.target
        neighbours[a].append((b, r, 1, index))
        neighbours[b].append((a, r, -1, index))
    potential, parents, components = {}, {}, []
    tree = set()
    for root in sorted(neighbours):
        if root in potential:
            continue
        potential[root] = (0, 0)
        queue = deque([root])
        component = [root]
        while queue:
            a = queue.popleft()
            x, y = potential[a]
            for b, r, direction, index in neighbours[a]:
                if b in potential:
                    continue
                potential[b] = (x + (direction if r == 0 else 0),
                                y + (direction if r == 1 else 0))
                parents[b] = (a, index, direction)
                tree.add(index)
                component.append(b)
                queue.append(b)
        components.append(component)
    basis, origins = [], []
    for index, (r, cell) in enumerate(edges):
        if index in tree:
            continue
        a, b = cell.source, cell.target
        vector = (potential[b][0] - potential[a][0] - (r == 0),
                  potential[b][1] - potential[a][1] - (r == 1))
        if not any(k % prime for k in vector):
            continue
        if not basis or det(basis[0], vector) % prime:
            basis.append(vector)
            origins.append((index, a, b))
            if len(basis) == 2:
                break

    def path(glyph):
        terms = {}
        while glyph in parents:
            glyph, row, coefficient = parents[glyph]
            terms[row] = coefficient
        return terms

    collisions = []
    for component in components:
        groups = defaultdict(list)
        for glyph in sorted(component):
            vector = potential[glyph]
            if not basis:
                key = tuple(k % prime for k in vector)
            elif len(basis) == 1:
                key = det(vector, basis[0]) % prime
            else:
                key = 0
            groups[key].append(glyph)
        for group in groups.values():
            if len(group) < 2:
                continue
            if not first_only:
                collisions.extend(combinations(group, 2))
                continue
            a, b = group[:2]
            vector = tuple(y - x for x, y in zip(potential[a], potential[b]))
            weights = coefficient_lift(vector, basis, prime)
            terms = combine(path(b), (-1, path(a)))
            for weight, (edge, source, target) in zip(weights, origins):
                cycle = combine({edge: 1}, (-1, path(target)), (1, path(source)))
                terms = combine(terms, (weight, cycle))
            return (a, b), tuple((edges[i][0], edges[i][1].id, k) for i, k in sorted(terms.items()))
    return None if first_only else tuple(sorted(collisions))


class Inventory:
    def __init__(self, maps, prime):
        self.maps = maps
        self.prime = prime
        self.domains = tuple(bitmap(edge.id for edge in columns) for columns in maps)
        self.domain = bitmap(c for columns in maps for c in (edge.id for edge in columns))
        self.subsets = tuple((i,) for i in range(len(maps))) + tuple(combinations(range(len(maps)), 2))

    def subset(self, selection, deleted, first_only=True):
        retained_runs, signs, obstructions = [], [], []
        for r in selection:
            columns = retained(self.maps[r], deleted)
            options, obstruction = local_signs(columns, self.prime)
            retained_runs.append(columns)
            signs.append(options)
            obstructions.append(obstruction)
        if not all(options == (True, False) for options in signs):
            return None if first_only else ()
        collision = forest(retained_runs, self.prime, first_only)
        if not first_only or collision is None:
            return collision
        glyphs, row_terms = collision
        terms = tuple((selection[r], column, coefficient) for r, column, coefficient in row_terms)
        support = bitmap([column for _, column, _ in terms] + [c for obs in obstructions for c in obs])
        return {'runs': selection, 'collision': glyphs, 'terms': terms,
                'orientations': tuple(obstructions), 'support': tuple(bits(support))}

    def census(self, deleted):
        return tuple(self.subset(selection, deleted, first_only=False) for selection in self.subsets)


def incidence_receipt(shape):
    spans, keys, ids, _ = shape
    return {'spans': [[NAMES[p], t + 1, NAMES[q], u + 1, size] for p, t, q, u, size in spans],
            'columns': [[[NAMES[p], i], [NAMES[q], j]] for (p, i), (q, j) in keys],
            'run_column_ids': ids}
