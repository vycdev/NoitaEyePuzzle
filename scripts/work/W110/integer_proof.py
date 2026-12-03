"""Lift the W110 collision test to the exact integer row lattice."""

from itertools import combinations


def add_multiple(target, row, scale):
    for key, coefficient in row.items():
        value = target.get(key, 0) + scale * coefficient
        if value:
            target[key] = value
        else:
            target.pop(key, None)


def integer_rows(families, masks):
    for family, (windows, omitted) in enumerate(zip(families, masks)):
        reference, *alternatives = windows
        anchor, *retained = (clock for clock in range(len(reference)) if clock not in omitted)
        for occurrence, other in enumerate(alternatives, 1):
            for clock in retained:
                origin = (family, occurrence, anchor, clock)
                row = {}
                for label, sign in ((other[clock], 1), (reference[clock], -1),
                                    (other[anchor], -1), (reference[anchor], 1)):
                    add_multiple(row, {label: sign}, 1)
                if row:
                    yield origin, row


def integer_basis(rows):
    """Use unimodular Euclidean row operations, retaining original-row traces."""
    basis = {}
    for origin, coefficients in rows:
        row = dict(coefficients)
        trace = {origin: 1}
        while row:
            pivot = min(row)
            if row[pivot] < 0:
                row = {label: -value for label, value in row.items()}
                trace = {key: -value for key, value in trace.items()}
            if pivot not in basis:
                basis[pivot] = row, trace
                break
            prior, prior_trace = basis[pivot]
            quotient, remainder = divmod(row[pivot], prior[pivot])
            add_multiple(row, prior, -quotient)
            add_multiple(trace, prior_trace, -quotient)
            if remainder:
                basis[pivot] = row, trace
                row, trace = prior, prior_trace
    return basis


def integer_expression(basis, target):
    """Return the signed source-row combination, if the vector is in the lattice."""
    trace = {}
    row = dict(target)
    while row:
        pivot = min(row)
        if pivot not in basis:
            return None
        prior, prior_trace = basis[pivot]
        quotient, remainder = divmod(row[pivot], prior[pivot])
        if remainder:
            return None
        add_multiple(row, prior, -quotient)
        add_multiple(trace, prior_trace, quotient)
    return trace


def integer_certificate(families, masks, labels):
    basis = integer_basis(integer_rows(families, masks))
    for left, right in combinations(labels, 2):
        trace = integer_expression(basis, {left: 1, right: -1})
        if trace is not None:
            return {'labels': [left, right], 'terms': [[*origin, multiplier]
                                                       for origin, multiplier in sorted(trace.items())]}
    return None


def verify_integer_proof(families, masks, proof, labels):
    """Rebuild each signed equation from its four raw reads over Z."""
    total = [0] * labels
    origins = set()
    for family, occurrence, anchor, clock, coefficient in proof['terms']:
        assert 0 <= family < len(families)
        assert 0 < occurrence < len(families[family])
        assert (family, occurrence, anchor, clock) not in origins and coefficient != 0
        origins.add((family, occurrence, anchor, clock))
        reference = families[family][0]
        other = families[family][occurrence]
        assert 0 <= anchor < clock < len(reference)
        assert anchor not in masks[family] and clock not in masks[family]
        total[other[clock]] += coefficient
        total[reference[clock]] -= coefficient
        total[other[anchor]] -= coefficient
        total[reference[anchor]] += coefficient
    left, right = proof['labels']
    assert 0 <= left < right < labels
    expected = [0] * labels
    expected[left], expected[right] = 1, -1
    assert total == expected
    return len(origins)
