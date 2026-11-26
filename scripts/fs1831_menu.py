"""The finite Noita frame checksum menu, with full-glyph comparisons."""

from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import permutations, product
import json
from math import comb, perm

import numpy as np

from fs1831_frame import N, NAMES, digest

RADIX = (25, 5, 1)
MAPS = tuple(permutations(range(5)))
ORDERS = tuple(permutations(range(3)))
VIEWS = tuple(product(MAPS, ORDERS))
DIGIT_VIEWS = tuple(product(MAPS, range(3)))
RAW = 0
TARGETS = ('first', 'last')
BARS = {'plain': 5, 'shared': 6}
MODULI = (83, 125)
LINEAR = ('sum', 'alternate', 'weighted0', 'weighted1', 'difference')
PACKED_OPS = (*LINEAR, 'luhn5')
INDEX_ORDERS = (np.arange(len(NAMES)), np.array([sorted(NAMES).index(name) for name in NAMES]))


@dataclass(frozen=True)
class Formula:
    target: str
    trim: int
    op: str
    kind: str = 'packed'
    view: int = RAW
    modulus: int = N
    output: int = RAW
    arg: int = 0
    plain: bool = True

    def metadata(self):
        if self.kind == 'packed':
            mapping, order = VIEWS[self.view]
        elif self.kind == 'digit':
            mapping, axis = DIGIT_VIEWS[self.view]
            order = (axis,)
        else:
            mapping, order = MAPS[0], ORDERS[0]
        return dict(target=self.target, trim=self.trim, op=self.op, input=self.kind,
                    map=''.join(map(str, mapping)), order=''.join(map(str, order)),
                    modulus=self.modulus, output='raw' if self.output == RAW else 'same',
                    arg=self.arg)


def formulas():
    for target in TARGETS:
        for trim in (0, 1):
            for op in PACKED_OPS:
                for view, modulus in product(range(len(VIEWS)), MODULI):
                    old = target == 'last' and trim == 1 and view == RAW and op == 'sum' and modulus == N
                    yield Formula(target, trim, op, view=view, modulus=modulus, plain=not old)
                    if view != RAW:
                        yield Formula(target, trim, op, view=view, modulus=modulus, output=view)
                for view, modulus in product(range(len(DIGIT_VIEWS)), MODULI):
                    yield Formula(target, trim, op, 'digit', view, modulus)
            for modulus in MODULI:
                yield Formula(target, trim, 'luhn10', 'raw', modulus=modulus)
            for view in range(len(VIEWS)):
                yield Formula(target, trim, 'quinary_sum', view=view, modulus=125)
            lookups = () if trim else ('first', 'second')
            for op in ('distinct', 'last', *lookups):
                yield Formula(target, trim, op, 'raw')
            for label in range(N):
                yield Formula(target, trim, 'count', 'raw', arg=label)
        for order, view in product(range(len(INDEX_ORDERS)), range(len(VIEWS))):
            yield Formula(target, 0, 'index', view=view, modulus=N if view == RAW else 125, arg=order)


@cache
def menu():
    return tuple(formulas())


@cache
def coordinates():
    values = np.arange(125, dtype=np.int32)
    digits = np.column_stack((values // 25, values // 5 % 5, values % 5))
    mapped = np.array(MAPS, dtype=np.int32)[:, digits]
    ordered = np.stack([mapped[i, :, list(order)].T for i in range(len(MAPS)) for order in ORDERS])
    packed = ordered @ np.array(RADIX, dtype=np.int32)
    single = np.stack([mapped[i, :, axis] for i in range(len(MAPS)) for axis in range(3)])
    assert np.array_equal(packed[RAW], values)
    assert all(len(set(row)) == 125 for row in packed)
    return digits, ordered, packed, single


def bound(k, tier, modulus=N):
    """Union bound under an independent uniform distinct 83-glyph target vector."""
    factor = modulus if tier == 'shared' else 1
    return factor * comb(len(NAMES), k) / perm(N, k)


def active(formula, tier):
    return tier == 'shared' or formula.plain


def inventory():
    rows = menu()
    serialized = [[f.metadata(), f.plain] for f in rows]
    counts = dict(entries=len(rows), sha256=digest(json.dumps(serialized, separators=(',', ':')).encode()))
    for tier, bar in BARS.items():
        counts[tier] = {}
        for target in (*TARGETS, 'both'):
            eligible = [f for f in rows if active(f, tier) and (target == 'both' or f.target == target)]
            by_mod = Counter(f.modulus for f in eligible)
            counts[tier][target] = dict(count=len(eligible), by_modulus=dict(sorted(by_mod.items())),
                                        expected_false_bound=sum(n * bound(bar, tier, m)
                                                                 for m, n in by_mod.items()))
        assert counts[tier]['both']['expected_false_bound'] < .01
    return counts


def sums(bodies, weight):
    return np.array([np.bincount(body, weights=weight(np.arange(len(body), dtype=np.int32)), minlength=N)
                     for body in bodies], dtype=np.int32)


def doubled(digit, base):
    return (2 * digit) // base + (2 * digit) % base


def features(bodies):
    digits, ordered, packed, single = coordinates()
    weights = {
        'sum': lambda i: np.ones_like(i),
        'alternate': lambda i: 1 - 2 * (i % 2),
        'weighted0': lambda i: i,
        'weighted1': lambda i: i + 1,
        'difference': lambda i: (i == i[-1]).astype(np.int32) - (i == 0),
    }
    counts = {op: sums(bodies, weight) for op, weight in weights.items()}
    groups = {}
    for op, hist in counts.items():
        groups[op, 'packed'] = packed[:, :N] @ hist.T
        groups[op, 'digit'] = single[:, :N] @ hist.T
    # Flatten fixed-width base-5 trigrams, double every second digit
    # starting just left of the rightmost digit, and sum the base-5 digits of 2d.
    # Three digits per glyph alternate which digit positions are doubled.
    even_from_right = np.array([np.bincount(body[::-2], minlength=N) for body in bodies], dtype=np.int32)
    odd_from_right = counts['sum'] - even_from_right
    d = ordered[:, :N]
    left, middle, right = (d[:, :, axis] for axis in range(3))
    groups['luhn5', 'packed'] = ((left + doubled(middle, 5) + right) @ even_from_right.T
                                + (doubled(left, 5) + middle + doubled(right, 5)) @ odd_from_right.T)
    single_labels = single[:, :N]
    groups['luhn5', 'digit'] = single_labels @ even_from_right.T + doubled(single_labels, 5) @ odd_from_right.T
    # Two decimal digits per raw label. The tens digit is always doubled.
    raw = np.arange(N, dtype=np.int32)
    groups['luhn10', 'raw'] = (doubled(raw // 10, 10) + raw % 10) @ counts['sum'].T
    digit_totals = (np.moveaxis(d, 2, 1) @ counts['sum'].T) % 5
    groups['quinary_sum', 'packed'] = np.array(RADIX, dtype=np.int32) @ digit_totals
    groups['distinct', 'raw'] = np.count_nonzero(counts['sum'], axis=1)
    groups['count', 'raw'] = counts['sum'].T
    for op, pos in (('first', 0), ('second', 1), ('last', -1)):
        groups[op, 'raw'] = np.array([body[pos] for body in bodies], dtype=np.int32)
    return groups


@cache
def grouped_rows(target, trim):
    groups = {}
    for i, f in enumerate(menu()):
        if f.target == target and f.trim == trim:
            groups.setdefault((f.op, f.kind), []).append(i)
    return {key: np.array(indices, dtype=np.int32) for key, indices in groups.items()}


@cache
def arrays():
    rows = menu()
    return dict(mod=np.array([f.modulus for f in rows], dtype=np.int16),
                output=np.array([f.output for f in rows], dtype=np.int16),
                view=np.array([f.view for f in rows], dtype=np.int16),
                arg=np.array([f.arg for f in rows], dtype=np.int16),
                plain=np.array([f.plain for f in rows], dtype=bool))


def predict(bodies):
    """Return one row of nine fixed predictions per formula."""
    _, _, packed, _ = coordinates()
    arr = arrays()
    result = np.empty((len(menu()), len(NAMES)), dtype=np.int16)
    index_values = packed[:, np.array(INDEX_ORDERS)]
    for target, trim in product(TARGETS, (0, 1)):
        omit = (target == 'last') + trim
        lines = [body[:-omit] if omit else body for body in bodies]
        data = features(lines)
        for key, rows in grouped_rows(target, trim).items():
            op, kind = key
            modulus = arr['mod'][rows, None]
            if op == 'index':
                result[rows] = index_values[arr['view'][rows], arr['arg'][rows]]
            elif kind != 'raw':
                result[rows] = data[key][arr['view'][rows]] % modulus
            elif op == 'count':
                result[rows] = data[key][arr['arg'][rows]]
            else:
                result[rows] = data[key] % modulus if op == 'luhn10' else data[key]
    return result


@cache
def target_rows(target):
    indices = np.array([i for i, f in enumerate(menu()) if f.target == target], dtype=np.int32)
    assert len(indices) > 0
    return indices


def evaluate(predictions, first, last):
    arr = arrays()
    _, _, packed, _ = coordinates()
    residuals = np.empty_like(predictions)
    plain_scores = np.full(len(menu()), -1, dtype=np.int8)
    for target, values in zip(TARGETS, (first, last), strict=True):
        rows = target_rows(target)
        encoded = packed[arr['output'][rows, None], np.array(values)]
        eligible = arr['plain'][rows]
        plain_rows = rows[eligible]
        plain_ok = (encoded[eligible] == predictions[plain_rows]) & (encoded[eligible] < arr['mod'][plain_rows, None])
        plain_scores[plain_rows] = np.count_nonzero(plain_ok, axis=1)
        residuals[rows] = (encoded - predictions[rows]) % arr['mod'][rows, None]
        residuals[rows] = np.where(encoded < arr['mod'][rows, None], residuals[rows], -1)
    ordered = np.sort(residuals, axis=1)
    shared_scores = np.count_nonzero(ordered[:, -1:] >= 0, axis=1).astype(np.int8)
    for k in range(2, len(NAMES) + 1):
        reaches = np.any((ordered[:, :1-k] == ordered[:, k-1:]) & (ordered[:, :1-k] >= 0), axis=1)
        shared_scores[reaches] = k
    return {'plain': plain_scores, 'shared': shared_scores}, residuals
