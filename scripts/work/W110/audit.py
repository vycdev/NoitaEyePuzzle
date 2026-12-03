"""Finite constant-offset masks and exact injectivity checks for W110."""

from itertools import combinations, product
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from wheel_piecewise_probe import collision_certificate  # noqa: E402


class LimitReached(Exception):
    """The declared deadline has been reached."""


def mask_menu(widths):
    for first, second in combinations(range(len(widths)), 2):
        for left, right in product(range(1, widths[first] - 1), range(1, widths[second] - 1)):
            yield tuple((left,) if family == first else (right,) if family == second else ()
                        for family in range(len(widths)))


def offset_rows(families, masks, modulus):
    """Use each first retained output as the unchanged offset anchor."""
    rows = []
    for family, (windows, omitted) in enumerate(zip(families, masks)):
        reference, *others = windows
        anchor, *retained = (clock for clock in range(len(reference)) if clock not in omitted)
        for other_index, other in enumerate(others, 1):
            for clock in retained:
                terms = ((other[clock], 1), (reference[clock], -1),
                         (other[anchor], -1), (reference[anchor], 1))
                row = {}
                for label, coefficient in terms:
                    row[label] = (row.get(label, 0) + coefficient) % modulus
                rows.append({'coefficients': {label: coefficient for label, coefficient in row.items()
                                              if coefficient},
                             'origin': (family, other_index, anchor, clock)})
    return rows


def audit_mask(families, masks, modulus):
    rows = offset_rows(families, masks, modulus)
    result = collision_certificate(rows, modulus, modulus)
    proof = result['certificate']
    certificate = None
    if proof is not None:
        terms = []
        for index, coefficient in proof['row_combination_mod83']:
            signed = coefficient if coefficient <= modulus // 2 else coefficient - modulus
            terms.append([*rows[index]['origin'], signed])
        certificate = {'labels': proof['forced_equal_labels'], 'terms': terms}
    return {'masks': masks, 'rows': len(rows), 'rank': result['rank'], 'proof': certificate}


def affine_expressions(rows, modulus):
    """Express every label in free field variables with x[0]=0 and x[1]=1."""
    basis = {0: {0: 1}, 1: {1: 1, modulus: 1}}
    for item in rows:
        row = dict(item['coefficients'])
        while row:
            pivot = min(row)
            if pivot == modulus:
                return None
            factor = row[pivot]
            if pivot not in basis:
                inverse = pow(factor, -1, modulus)
                basis[pivot] = {label: coefficient * inverse % modulus
                                for label, coefficient in row.items()}
                break
            for label, coefficient in basis[pivot].items():
                updated = (row.get(label, 0) - factor * coefficient) % modulus
                if updated:
                    row[label] = updated
                else:
                    row.pop(label, None)
    variables = [label for label in range(modulus) if label not in basis]
    expressions = {label: {label: 1} for label in variables}
    expressions[modulus] = {modulus: 1}
    for pivot in sorted(basis, reverse=True):
        expression = {}
        for label, coefficient in basis[pivot].items():
            if label == pivot:
                continue
            for variable, value in expressions[label].items():
                expression[variable] = (expression.get(variable, 0) - coefficient * value) % modulus
        expressions[pivot] = {variable: value for variable, value in expression.items() if value}
    return variables, [expressions[label] for label in range(modulus)]


def forbidden_hyperplanes(expressions, modulus):
    """Each coordinate collision forbids a single affine hyperplane."""
    forbidden = set()
    for left, right in combinations(expressions, 2):
        difference = {var: (left.get(var, 0) - right.get(var, 0)) % modulus
                      for var in left.keys() | right.keys()}
        constant = difference.pop(modulus, 0)
        terms = [(var, coefficient) for var, coefficient in sorted(difference.items()) if coefficient]
        if not terms:
            if not constant:
                return None
            continue
        inverse = pow(terms[0][1], -1, modulus)
        forbidden.add((tuple((var, coefficient * inverse % modulus) for var, coefficient in terms),
                       constant * inverse % modulus))
    return sorted(forbidden)


def variable_buckets(variables, hyperplanes, modulus):
    """Close many remaining disequalities early, then bucket by their last variable."""
    remaining = [set(var for var, _ in terms) for terms, _ in hyperplanes]
    order = []
    candidates = set(variables)
    while candidates:
        def priority(variable):
            relevant = [len(support) for support in remaining if variable in support]
            return relevant.count(1), relevant.count(2), len(relevant), -variable

        selected = max(candidates, key=priority)
        candidates.remove(selected)
        order.append(selected)
        for support in remaining:
            support.discard(selected)
    index = {variable: i for i, variable in enumerate(order)}
    buckets = [[] for _ in order]
    for terms, constant in hyperplanes:
        last, last_coefficient = max(terms, key=lambda term: index[term[0]])
        inverse = pow(-last_coefficient, -1, modulus)
        buckets[index[last]].append((tuple((index[var], coefficient * inverse % modulus)
                                           for var, coefficient in terms if var != last),
                                    constant * inverse % modulus))
    return order, buckets


def find_embedding(rows, modulus, wall_deadline, cpu_deadline):
    """Decide all-different feasibility unless a deadline interrupts the search."""
    def check_deadline():
        if time.monotonic() >= wall_deadline or time.process_time() >= cpu_deadline:
            raise LimitReached

    nodes = 0
    try:
        check_deadline()
        affine = affine_expressions(rows, modulus)
        if affine is None:
            return 'infeasible', None, nodes
        variables, expressions = affine
        forbidden = forbidden_hyperplanes(expressions, modulus)
        if forbidden is None:
            return 'infeasible', None, nodes
        order, buckets = variable_buckets(variables, forbidden, modulus)
        assigned = [0] * len(order)

        def visit(depth):
            nonlocal nodes
            nodes += 1
            check_deadline()
            if depth == len(order):
                return True
            banned = {(bias + sum(assigned[i] * c for i, c in terms)) % modulus
                      for terms, bias in buckets[depth]}
            for guess in range(modulus):
                if guess not in banned:
                    assigned[depth] = guess
                    if visit(depth + 1):
                        return True
            return False

        if not visit(0):
            return 'infeasible', None, nodes
        values = {**dict(zip(order, assigned)), modulus: 1}
        wheel = [sum(values[var] * coefficient for var, coefficient in expression.items()) % modulus
                 for expression in expressions]
        assert len(set(wheel)) == modulus
        assert all(sum(wheel[label] * coefficient for label, coefficient in row['coefficients'].items())
                   % modulus == 0 for row in rows)
        return 'injective', wheel, nodes
    except LimitReached:
        return 'cap', None, nodes
