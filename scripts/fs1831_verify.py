"""Scalar checksum replay and exact assignment ranks for Noita step 1831."""

from collections import defaultdict
from functools import cache, lru_cache
from itertools import chain, permutations
from math import factorial

import numpy as np

from fs1831_frame import NAMES


def digits(value):
    return value // 25, value // 5 % 5, value % 5


def pack(values):
    total = 0
    for value in values:
        total = 5 * total + value
    return total


def translate(value, mapping, order):
    eyes = digits(value)
    return tuple(mapping[eyes[axis]] for axis in order)


def luhn(values, base):
    return sum(value if not k % 2 else sum(divmod(2 * value, base))
               for k, value in enumerate(reversed(tuple(values))))


def scalar(formula, bodies):
    row = formula.metadata()
    mapping = tuple(map(int, row['map']))
    order = tuple(map(int, row['order']))
    op = row['op']
    omit = (row['target'] == 'last') + row['trim']
    result = []
    for name, body in zip(NAMES, bodies, strict=True):
        line = body[:-omit] if omit else body
        if op == 'index':
            position = (sorted(NAMES) if row['arg'] else NAMES).index(name)
            result.append(pack(translate(position, mapping, order)))
            continue
        if op == 'count':
            result.append(line.count(row['arg']))
            continue
        if op == 'distinct':
            result.append(len(set(line)))
            continue
        if op in ('first', 'second', 'last'):
            result.append(line[{'first': 0, 'second': 1, 'last': -1}[op]])
            continue
        if op == 'luhn10':
            values = chain.from_iterable(divmod(value, 10) for value in line)
            result.append(luhn(values, 10) % row['modulus'])
            continue
        eyes = [translate(value, mapping, order) for value in line]
        values = [part[0] if row['input'] == 'digit' else pack(part) for part in eyes]
        if op == 'quinary_sum':
            output = pack(sum(axis) % 5 for axis in zip(*eyes, strict=True))
        elif op == 'luhn5':
            output = luhn(chain.from_iterable(eyes), 5)
        elif op == 'sum':
            output = sum(values)
        elif op == 'alternate':
            output = sum(value * (-1)**i for i, value in enumerate(values))
        elif op == 'weighted0':
            output = sum(i * value for i, value in enumerate(values))
        elif op == 'weighted1':
            output = sum(i * value for i, value in enumerate(values, 1))
        elif op == 'difference':
            output = sum(right - left for left, right in zip(values, values[1:]))
        else:
            raise ValueError(op)
        result.append(output % row['modulus'])
    return result


def scalar_matches(formula, values, frames, offset):
    row = formula.metadata()
    mapping = tuple(map(int, row['map']))
    order = tuple(map(int, row['order']))
    if row['output'] == 'same':
        frames = [pack(translate(glyph, mapping, order)) for glyph in frames]
    expected = values if offset is None else [(v + offset) % row['modulus'] for v in values]
    return [name for name, glyph, prediction in zip(NAMES, frames, expected, strict=True)
            if glyph < row['modulus'] and glyph == prediction]


ASSIGNMENT_COUNT = factorial(len(NAMES))


@cache
def assignments():
    """Enumerate all distinct assignments of nine source positions to nine messages."""
    return np.fromiter(chain.from_iterable(permutations(range(len(NAMES)))), dtype=np.uint8,
                       count=ASSIGNMENT_COUNT * len(NAMES)).reshape(-1, len(NAMES))


@cache
def assignment_masks():
    order = assignments()
    return tuple(tuple(int.from_bytes(np.packbits(order[:, dst] == src, bitorder='little').tobytes(), 'little')
                       for src in range(len(NAMES))) for dst in range(len(NAMES)))


def thresholds(masks, k):
    """Return bitsets scoring at least k and at least k+1 under one offset."""
    if len(masks) < k:
        return 0, 0
    states = [0] * (k + 2)
    for used, mask in enumerate(masks, 1):
        for count in range(min(used, k + 1), 1, -1):
            states[count] |= states[count - 1] & mask
        states[1] |= mask
    return states[k], states[k + 1]


@lru_cache(maxsize=200_000)
def ranks(prediction, frames, modulus, k, tier):
    """Mask each assignment exactly once, even when two shifts tie."""
    possible = defaultdict(list)
    for value, slot_masks in zip(prediction, assignment_masks(), strict=True):
        by_offset = defaultdict(int)
        for glyph, mask in zip(frames, slot_masks, strict=True):
            if glyph >= modulus:
                continue
            if tier == 'shared':
                by_offset[(glyph - value) % modulus] |= mask
            elif glyph == value:
                by_offset[0] |= mask
        for offset, mask in by_offset.items():
            possible[offset].append(mask)
    at_least = greater = 0
    if k == 0:
        at_least = (1 << ASSIGNMENT_COUNT) - 1
        k = 1
        for masks in possible.values():
            greater |= thresholds(masks, k)[0]
    else:
        for masks in possible.values():
            enough, more = thresholds(masks, k)
            at_least |= enough
            greater |= more
    return greater.bit_count(), at_least.bit_count()


def brute_ranks(prediction, frames, modulus, k, tier):
    """Direct independent grade of all 9! assignments for synthetic checks."""
    arranged = np.array(frames)[assignments()]
    if tier == 'plain':
        scores = np.count_nonzero((arranged == prediction) & (arranged < modulus), axis=1)
    else:
        residues = np.where(arranged < modulus, (arranged - prediction) % modulus, -1)
        scores = np.zeros(len(residues), dtype=np.uint8)
        for offset in np.unique(residues[residues >= 0]):
            scores = np.maximum(scores, np.count_nonzero(residues == offset, axis=1))
    return int(np.count_nonzero(scores > k)), int(np.count_nonzero(scores >= k))
