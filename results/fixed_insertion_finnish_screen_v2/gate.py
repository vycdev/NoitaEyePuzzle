"""Necessary integer-sign kernel test using packed arithmetic over F3.

An integer sign vector is nonzero in every coordinate mod3. Exhausting the
modular nonzero kernel can reject it; finding one cannot establish an integer
solution. The only cap is free-coordinate dimension, not a hidden timeout.
"""
import itertools


def pack(values):
    plus = minus = 0
    for j, value in enumerate(values):
        if value % 3 == 1:
            plus |= 1 << j
        elif value % 3 == 2:
            minus |= 1 << j
    return plus, minus


def add(a, b, mask):
    ap, am = a
    bp, bm = b
    az, bz = mask ^ (ap | am), mask ^ (bp | bm)
    return (az & bp) | (ap & bz) | (am & bm), (az & bm) | (am & bz) | (ap & bp)


def neg(a):
    return a[1], a[0]


def inspect(rows, n, max_nullity=17):
    mask = (1 << n) - 1
    basis = {}
    for original in rows:
        row = original
        while row[0] | row[1]:
            low = (row[0] | row[1]) & -(row[0] | row[1])
            pivot = low.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = row if row[0] & low else neg(row)
                break
            subtract = neg(basis[pivot]) if row[0] & low else basis[pivot]
            row = add(row, subtract, mask)
    rank = len(basis)
    nullity = n - rank
    common = {'modulus': 3, 'rank': rank, 'nullity': nullity}
    if nullity == 0:
        return {**common, 'status': 'EXCLUDED', 'reason': 'full modular rank', 'vectors_checked': 0}
    if nullity > max_nullity:
        return {**common, 'status': 'UNKNOWN', 'reason': 'nullity cap', 'vectors_checked': 0}
    free = [j for j in range(n) if j not in basis]
    checked = 0
    for tail in itertools.product((1, 2), repeat=nullity - 1):
        values = dict(zip(free, (1,) + tail))
        xp, xm = pack(values.get(j, 0) for j in range(n))
        valid = True
        for pivot in sorted(basis, reverse=True):
            bp, bm = basis[pivot]
            dot = ((bp & xp).bit_count() + (bm & xm).bit_count()
                   - (bp & xm).bit_count() - (bm & xp).bit_count()) % 3
            value = -dot % 3
            if value == 0:
                valid = False
                break
            if value == 1:
                xp |= 1 << pivot
            else:
                xm |= 1 << pivot
        checked += 1
        if valid:
            assert xp | xm == mask and xp & xm == 0
            return {**common, 'status': 'UNKNOWN', 'reason': 'modular sign vector survives',
                    'vectors_checked': checked, 'witness_plus_bits': xp, 'witness_minus_bits': xm}
    return {**common, 'status': 'EXCLUDED', 'reason': 'complete modular nonzero-kernel search is empty',
            'vectors_checked': checked}
