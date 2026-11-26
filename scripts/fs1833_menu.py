"""Step 1831's Noita checksum formulas with one packing and frozen alias groups."""

from collections import Counter
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import product
from math import comb, perm
from random import Random

import numpy as np

from fs1833_frame import LENGTHS, N, NAMES, digest, read

RADIX = (25, 5, 1)
TARGETS = ('first', 'last')
BARS = {'plain': 5, 'shared': 6}
MODULI = (83, 125)
PACKED_OPS = ('sum', 'alternate', 'weighted0', 'weighted1', 'difference', 'luhn5')
INDEX_ORDERS = (np.arange(len(NAMES)), np.array([sorted(NAMES).index(name) for name in NAMES]))
ALIAS_PACKETS = 2048


@dataclass(frozen=True)
class Formula:
    target: str
    trim: int
    op: str
    kind: str = 'packed'
    axis: int = 0
    modulus: int = N
    arg: int = 0
    plain: bool = True

    def metadata(self):
        return dict(target=self.target, trim=self.trim, op=self.op, input=self.kind,
                    map='01234', order=str(self.axis) if self.kind == 'digit' else '012',
                    modulus=self.modulus, output='raw', arg=self.arg)


def formulas():
    for target in TARGETS:
        for trim in (0, 1):
            for op in PACKED_OPS:
                for modulus in MODULI:
                    old = target == 'last' and trim == 1 and op == 'sum' and modulus == N
                    yield Formula(target, trim, op, modulus=modulus, plain=not old)
                for axis, modulus in product(range(3), MODULI):
                    yield Formula(target, trim, op, 'digit', axis, modulus)
            for modulus in MODULI:
                yield Formula(target, trim, 'luhn10', 'raw', modulus=modulus)
            yield Formula(target, trim, 'quinary_sum', modulus=125)
            lookups = () if trim else ('first', 'second')
            for op in ('distinct', 'last', *lookups):
                yield Formula(target, trim, op, 'raw')
            for label in range(N):
                yield Formula(target, trim, 'count', 'raw', arg=label)
        for order in range(len(INDEX_ORDERS)):
            yield Formula(target, 0, 'index', arg=order)


CANDIDATES = tuple(formulas())


@cache
def coordinates():
    raw = np.arange(N, dtype=np.int32)
    digits = np.vstack((raw // 25, raw // 5 % 5, raw % 5))
    assert np.array_equal(np.array(RADIX) @ digits, raw)
    return raw, digits


def bound(k, tier, modulus=N):
    """Union bound under an independent uniform distinct 83-glyph target vector."""
    factor = modulus if tier == 'shared' else 1
    return factor * comb(len(NAMES), k) / perm(N, k)


def sums(bodies, weight):
    return np.array([np.bincount(body, weights=weight(np.arange(len(body), dtype=np.int32)), minlength=N)
                     for body in bodies], dtype=np.int32).T


def doubled(digit, base):
    return (2 * digit) // base + (2 * digit) % base


def features(bodies):
    raw, digits = coordinates()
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
        groups[op, 'packed'] = raw @ hist
        groups[op, 'digit'] = digits @ hist
    # Fixed-width trigrams alternately double the middle or the two outer digits.
    even = np.array([np.bincount(body[::-2], minlength=N) for body in bodies], dtype=np.int32).T
    odd = counts['sum'] - even
    left, middle, right = digits
    groups['luhn5', 'packed'] = ((left + doubled(middle, 5) + right) @ even
                                + (doubled(left, 5) + middle + doubled(right, 5)) @ odd)
    groups['luhn5', 'digit'] = digits @ even + doubled(digits, 5) @ odd
    groups['luhn10', 'raw'] = (doubled(raw // 10, 10) + raw % 10) @ counts['sum']
    groups['quinary_sum', 'packed'] = np.array(RADIX) @ (digits @ counts['sum'] % 5)
    groups['distinct', 'raw'] = np.count_nonzero(counts['sum'], axis=0)
    groups['count', 'raw'] = counts['sum']
    for op, pos in (('first', 0), ('second', 1), ('last', -1)):
        groups[op, 'raw'] = np.array([body[pos] for body in bodies], dtype=np.int32)
    return groups


def predict_candidates(bodies, candidates):
    """Compute fixed output vectors on a nine-body packet."""
    # First/trimmed and last/full use the same predictor stream.
    streams = [features([body[:-omit] if omit else body for body in bodies]) for omit in range(3)]
    result = np.empty((len(candidates), len(NAMES)), dtype=np.int16)
    for i, f in enumerate(candidates):
        if f.op == 'index':
            result[i] = INDEX_ORDERS[f.arg]
            continue
        values = streams[(f.target == 'last') + f.trim][f.op, f.kind]
        if f.op == 'count':
            result[i] = values[f.arg]
        elif f.kind == 'digit':
            result[i] = values[f.axis] % f.modulus
        else:
            result[i] = values % f.modulus if f.kind == 'packed' or f.op == 'luhn10' else values
    return result


def alias_bank(seed):
    rng = Random(seed)
    values = np.empty((len(CANDIDATES), ALIAS_PACKETS, len(NAMES)), dtype='<i2')
    body_digest = sha256()
    for i in range(ALIAS_PACKETS):
        bodies = [rng.choices(range(N), k=length) for length in LENGTHS]
        body_digest.update(b''.join(map(bytes, bodies)))
        values[:, i] = predict_candidates(bodies, CANDIDATES)
    groups = {}
    for i, row in enumerate(values):
        groups.setdefault(row.tobytes(), []).append(i)
    return list(groups.values()), body_digest.hexdigest(), digest(values.tobytes())


def alias_signature(f):
    """Explain exact aliases that the randomized bank finds."""
    omit = 0 if f.op in ('first', 'second', 'index') else (f.target == 'last') + f.trim
    return omit, f.op, f.kind, f.axis, f.modulus, f.arg


@dataclass(frozen=True)
class Binding:
    predictor: int
    candidate: int

    @property
    def name(self):
        return f'P{self.predictor + 1:03d}/{self.formula.target}'

    @property
    def formula(self):
        return CANDIDATES[self.candidate]


def menu_record(bank_seed):
    groups, body_hash, vector_hash = alias_bank(bank_seed)
    # All observed vector collisions arise from common body slices, indices or
    # fixed-position lookups, so sharing a representative is safe off-bank too.
    assert all(len({alias_signature(CANDIDATES[i]) for i in group}) == 1 for group in groups)
    for group in groups:
        assert len({CANDIDATES[i].target for i in group}) == len(group), group
    return dict(raw_definitions=[dict(**f.metadata(), plain=f.plain) for f in CANDIDATES],
                groups=groups, representative='First candidate in each identical output-vector group',
                alias_seed=bank_seed, alias_packets=ALIAS_PACKETS, alias_bodies=ALIAS_PACKETS * len(NAMES),
                alias_body_sha256=body_hash, alias_output_i16_le_sha256=vector_hash)


@cache
def groups():
    return tuple(tuple(row) for row in read('MENU')['groups'])


@cache
def bindings():
    # One output vector can test both of the independently designated endpoints.
    return tuple(Binding(p, i) for p, aliases in enumerate(groups()) for i in aliases)


def inventory():
    rows = bindings()
    result = dict(M=len(groups()), raw_formulas=len(CANDIDATES),
                  aliases_merged=len(CANDIDATES) - len(groups()))
    for tier, bar in BARS.items():
        result[tier] = {}
        for target in (*TARGETS, 'both'):
            eligible = [b.formula for b in rows if (tier == 'shared' or b.formula.plain)
                        and (target == 'both' or b.formula.target == target)]
            by_mod = Counter(f.modulus for f in eligible)
            expected = sum(n * bound(bar, tier, m) for m, n in by_mod.items())
            result[tier][target] = dict(endpoint_comparisons=len(eligible), by_modulus=dict(sorted(by_mod.items())),
                                        expected_false_bound=expected)
        assert result[tier]['both']['expected_false_bound'] < .01
    return result


@cache
def target_rows(target):
    return np.array([i for i, b in enumerate(bindings()) if b.formula.target == target], dtype=np.int32)


@cache
def score_arrays():
    rows = bindings()
    return (np.array([b.predictor for b in rows]),
            np.array([b.formula.modulus for b in rows]),
            np.array([b.formula.plain for b in rows]))


def predict(bodies):
    """Evaluate one representative of each frozen predictor."""
    return predict_candidates(bodies, [CANDIDATES[aliases[0]] for aliases in groups()])


def evaluate(predictions, first, last):
    predictors, moduli, plain = score_arrays()
    predictions = predictions[predictors]
    residuals = np.empty_like(predictions)
    plain_scores = np.full(len(predictors), -1, dtype=np.int8)
    for target, values in zip(TARGETS, (first, last), strict=True):
        rows = target_rows(target)
        actual = np.array(values)
        valid = actual < moduli[rows, None]
        eligible = plain[rows]
        matched = (actual == predictions[rows]) & valid
        plain_scores[rows[eligible]] = np.count_nonzero(matched[eligible], axis=1)
        residuals[rows] = np.where(valid, (actual - predictions[rows]) % moduli[rows, None], -1)
    ordered = np.sort(residuals, axis=1)
    shared_scores = (ordered[:, -1] >= 0).astype(np.int8)
    for k in range(2, len(NAMES) + 1):
        low = ordered[:, :1-k]
        reaches = np.any((low == ordered[:, k-1:]) & (low >= 0), axis=1)
        shared_scores[reaches] = k
    return {'plain': plain_scores, 'shared': shared_scores}, residuals
