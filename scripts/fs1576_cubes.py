"""Exact partitions of the legal L1249 move row for one practice letter."""
from collections import Counter
from dataclasses import dataclass
from itertools import chain, combinations, groupby
from random import Random

from ds1484_packets import legal_row
from sc1409_replay_sat import FALSE, TRUE


def frequency_order(case):
    counts = Counter(chain.from_iterable(case.crib))
    assert None not in counts
    return sorted(counts, key=lambda letter: (-counts[letter], letter)), counts


def encode(row):
    sites = [i for i, old in enumerate(row) if i != old]
    return bytes(sites + [row[i] for i in sites])


def expand(code, n):
    k = len(code) // 2
    row = list(range(n))
    for i, old in zip(code[:k], code[k:], strict=True):
        row[i] = old
    return row


def moves_from_masks(masks, fixed=None):
    """Enumerate the identity, both triangle directions and three swap pairings."""
    n = len(masks)
    assert n < 256
    diagonal = [bool(mask & (1 << ((i + 1) % n))) for i, mask in enumerate(masks)]
    if fixed is not None:
        assert all(masks[i] & (1 << ((old + 1) % n)) for i, old in enumerate(fixed))
        return [encode(fixed)]
    needed = sum(1 << i for i, possible in enumerate(diagonal) if not possible)
    result = [b""] if not needed else []
    allowed = [[bool(mask & (1 << ((old + 1) % n))) for old in range(n)] for mask in masks]
    for a, b, c in combinations(range(n), 3):
        if needed & ~((1 << a) | (1 << b) | (1 << c)):
            continue
        if allowed[a][b] and allowed[b][c] and allowed[c][a]:
            result.append(bytes((a, b, c, b, c, a)))
        if allowed[a][c] and allowed[b][a] and allowed[c][b]:
            result.append(bytes((a, b, c, c, a, b)))
    reciprocal = [[allowed[i][j] and allowed[j][i] for j in range(n)] for i in range(n)]
    for a, b, c, d in combinations(range(n), 4):
        if needed & ~((1 << a) | (1 << b) | (1 << c) | (1 << d)):
            continue
        if reciprocal[a][b] and reciprocal[c][d]:
            result.append(bytes((a, b, c, d, b, a, d, c)))
        if reciprocal[a][c] and reciprocal[b][d]:
            result.append(bytes((a, b, c, d, c, d, a, b)))
        if reciprocal[a][d] and reciprocal[b][c]:
            result.append(bytes((a, b, c, d, d, c, b, a)))
    return result


def root_masks(case, root, letter):
    """Root pull masks in advanced coordinates, intersected with the reader rule."""
    offset = letter * case.n
    masks = root["root_domains"][offset:offset + case.n]
    assert len(masks) == case.n
    forbid = ~(1 << case.readers[letter])
    for site in case.readers:
        masks[site] &= forbid
    return masks


def model_masks(move):
    return [sum(1 << old for old in incoming) for incoming in move.inverse]


def sample_large(case, root, letter, truth, count, seed):
    """Rejection sampling over legal root-compatible rows without a large row table."""
    from math import comb

    rng = Random(seed)
    n = case.n
    triangles = 2 * comb(n, 3)
    space = 1 + triangles + 3 * comb(n, 4)
    masks = root_masks(case, root, letter)
    missing_diagonals = {i for i, mask in enumerate(masks) if not mask & (1 << ((i + 1) % n))}
    rows = {}
    for _ in range(500_000):
        draw = rng.randrange(space)
        k = 0 if not draw else 3 if draw <= triangles else 4
        sites = rng.sample(range(n), k)
        if not missing_diagonals.issubset(sites):
            continue
        old = sites[1:] + sites[:1] if k == 3 else [sites[i ^ 1] for i in range(k)]
        if not all(masks[i] & (1 << ((j + 1) % n)) for i, j in zip(sites, old, strict=True)):
            continue
        row = list(range(n))
        for i, j in zip(sites, old, strict=True):
            row[i] = j
        if row != truth:
            assert legal_row(row, letter, case.readers, n)
            rows[encode(row)] = None
            if len(rows) == count:
                return list(rows)
    raise RuntimeError("Insufficient root-compatible wrong rows for the transfer pilot")


@dataclass(frozen=True)
class Cube:
    kind: int
    prefix: tuple = ()
    row: bytes | None = None

    def contains(self, code):
        return (len(code) == 2 * self.kind and tuple(code[:len(self.prefix)]) == self.prefix
                and (self.row is None or self.row == code))

    def receipt(self):
        return dict(moved_count=self.kind, prefix=list(self.prefix),
                    row=self.row.hex() if self.row is not None else None)


@dataclass(frozen=True)
class Part:
    cube: Cube
    start: int
    stop: int

    @property
    def size(self):
        return self.stop - self.start


def single(code):
    return Cube(len(code) // 2, row=code)


def type_parts(bank):
    start = 0
    for k, group in groupby(bank, key=lambda code: len(code) // 2):
        end = start + sum(1 for _ in group)
        yield Part(Cube(k), start, end)
        start = end


def split(bank, part):
    cube = part.cube
    assert part.size > 1 and cube.row is None
    depth = len(cube.prefix)
    if depth == cube.kind:
        return [Part(single(bank[i]), i, i + 1) for i in range(part.start, part.stop)]
    start = part.start
    children = []
    for card, group in groupby(range(start, part.stop), key=lambda i: bank[i][depth]):
        end = start + sum(1 for _ in group)
        children.append(Part(Cube(cube.kind, (*cube.prefix, card)), start, end))
        start = end
    return children


def logic(formula, lits, conjunction):
    """Define an AND or OR, folding constants while retaining both implications."""
    yes, no = (TRUE, FALSE) if conjunction else (FALSE, TRUE)
    if no in lits:
        return no
    used = list(dict.fromkeys(x for x in lits if x != yes))
    if len(used) <= 1:
        return used[0] if used else yes
    out = formula.fresh()
    sign = 1 if conjunction else -1
    for lit in used:
        formula.add(-sign * out, sign * lit)
    formula.add(sign * out, *(-sign * lit for lit in used))
    return out


class RowAtoms:
    def __init__(self, model, letter, types=True):
        self.move = model.moves[letter]
        self.n = model.n
        self.moved = [-self.move.inverse[i].get((i + 1) % self.n, FALSE) for i in range(self.n)]
        self.types = {}
        if types:
            with model.formula.section("cube_definitions"):
                self.define_types(model.formula)

    def define_types(self, formula):
        # Exact prefix thresholds: at least j sites moved so far.
        prev = [TRUE, FALSE, FALSE, FALSE, FALSE]
        for lit in self.moved:
            prev = [TRUE] + [logic(formula, [prev[j], logic(formula, [lit, prev[j-1]], True)],
                                   False) for j in range(1, 5)]
        self.types = {0: -prev[1], 3: logic(formula, [prev[1], -prev[4]], True), 4: prev[4]}

    def row_lits(self, code):
        if not code:
            return [-lit for lit in self.moved]
        k = len(code) // 2
        return [self.move.inverse[i].get((old + 1) % self.n, FALSE)
                for i, old in zip(code[:k], code[k:], strict=True)]

    def literals(self, cube):
        if cube.row is not None:
            if not cube.row and self.types:
                return [self.types[0]]
            return self.row_lits(cube.row)
        signs = []
        if cube.prefix:
            selected = set(cube.prefix)
            signs = [self.moved[i] if i in selected else -self.moved[i]
                     for i in range(cube.prefix[-1] + 1)]
        return [self.types[cube.kind], *signs]


def assumptions(lits):
    return [lit for lit in dict.fromkeys(lits) if lit != TRUE]


def exclude(formula, lits):
    """Record the proven complement so capped subtrees inherit every refutation."""
    with formula.section("cube_refutations"):
        formula.add(*(-lit for lit in lits))


def pin_row(formula, atoms, row):
    with formula.section("inferred_row"):
        for lit in atoms.row_lits(row):
            assert lit != FALSE
            formula.add(lit)
