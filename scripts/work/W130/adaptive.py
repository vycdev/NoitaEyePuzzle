"""Certify six adaptive exact queries for a supplied-chart cubic Latin table."""

from collections import Counter, defaultdict
from itertools import product
import json
from time import perf_counter
from typing import NamedTuple, Optional

from family import family_of, formula_counts, ridge_coefficients, separated_coefficients
from independent_replay import direct_table
from partial import cube_values
from screen import OUT, P


CROSS = ((0, 0), (1, 0), (2, 0), (0, 1), (0, 2))


class Axis(NamedTuple):
    shift: Optional[int]
    gain: int
    constant: int
    coefficients: tuple
    values: tuple


def axis_atlas():
    cubes = cube_values(P)
    functions = [Axis(None, 1, 0, (1, 0, 0), tuple(range(P)))]
    for c in range(P):
        a = pow((cubes[(c + 1) % P] - cubes[c]) % P, -1, P)
        d = -a * cubes[c] % P
        coefficients = (3 * a * c * c % P, 3 * a * c % P, a)
        values = tuple((a * cubes[(x + c) % P] + d) % P for x in range(P))
        assert values == tuple(sum(value * x**i for i, value in enumerate(coefficients, 1)) % P for x in range(P))
        functions.append(Axis(c, a, d, coefficients, values))
    atlas = defaultdict(list)
    assert len({axis.coefficients for axis in functions}) == P + 1
    for axis in functions:
        assert axis.values[:2] == (0, 1) and len(set(axis.values)) == P
        atlas[axis.values[2]].append(axis)
    assert all(len(options) <= 2 for options in atlas.values())
    return atlas


def ridge_candidates(horizontal, vertical_one, cubes, cube_roots):
    for axis in horizontal:
        if axis.shift is not None:
            a, c, d = axis.gain, axis.shift, axis.constant
            root = cube_roots[(vertical_one - d) * pow(a, -1, P) % P]
            b = (root - c) % P
            assert b != 0
            yield (a * cubes[(2 * b + c) % P] + d) % P, (a, b, c, d)


def make_branches(atlas):
    cubes = cube_values(P)
    cube_roots = [0] * P
    for x, cube in enumerate(cubes):
        cube_roots[cube] = x
    for x_two, horizontal in sorted(atlas.items()):
        for y_one in range(1, P):
            options = defaultdict(list)
            for y_two_ratio, choices in atlas.items():
                for x_axis, y_axis in product(horizontal, choices):
                    options[y_two_ratio * y_one % P].append((x_axis, y_axis, y_one))
            for y_two, ridge in ridge_candidates(horizontal, y_one, cubes, cube_roots):
                assert y_two in options
                options[y_two].append(ridge)
            for y_two, candidates in options.items():
                yield (0, 1, x_two, y_one, y_two), candidates


def shape_tuple(candidate):
    if len(candidate) == 4:
        return ridge_coefficients(*candidate, P)
    x_axis, y_axis, scale = candidate
    return separated_coefficients(0, x_axis.coefficients, tuple(scale * c % P for c in y_axis.coefficients))


def simple_value(candidate, x, y, cubes):
    if len(candidate) == 4:
        a, b, c, d = candidate
        return (a * cubes[(x + b * y + c) % P] + d) % P
    x_axis, y_axis, scale = candidate
    return (x_axis.values[x] + scale * y_axis.values[y]) % P


def expanded_value(candidate, x, y):
    return sum(candidate[4 * i + j] * x**i * y**j for i in range(4) for j in range(4)) % P


def separator(candidates, cubes):
    for x in range(P):
        for y in range(P):
            outputs = tuple(simple_value(candidate, x, y, cubes) for candidate in candidates)
            if len(set(outputs)) == len(candidates):
                return (x, y), outputs
    raise AssertionError('no separating cell for a viable branch')


def fixed_query_counterexamples(atlas):
    triple = next(value for value, options in sorted(atlas.items()) if len(options) == 2)
    a, b = atlas[triple]
    delta = [(u - v) % P for u, v in zip(a.values, b.values)]
    assert [x for x in range(P) if not delta[x]] == [0, 1, 2]
    inverses = {x: pow(value, -1, P) for x, value in enumerate(delta) if value}
    first = separated_coefficients(0, a.coefficients, a.coefficients)
    representatives = {}
    for x in range(P):
        for y in range(P):
            if x < 3:
                left, right = first, separated_coefficients(0, b.coefficients, a.coefficients)
                mode = 'x_anchored'
            elif y < 3:
                left, right = first, separated_coefficients(0, a.coefficients, b.coefficients)
                mode = 'y_anchored'
            else:
                scale = -delta[x] * inverses[y] % P
                left = separated_coefficients(0, a.coefficients, tuple(c * scale % P for c in a.coefficients))
                right = separated_coefficients(0, b.coefficients, tuple(c * scale % P for c in b.coefficients))
                mode = 'both_outside'
            assert left != right and family_of(left, P) == family_of(right, P) == 'separated'
            assert all(expanded_value(left, u, v) == expanded_value(right, u, v) for u, v in (*CROSS, (x, y)))
            representatives.setdefault(mode, {'cell': (x, y), 'left': left, 'right': right})
    return {'normalized_triple': (0, 1, triple), 'witness_count': P * P, 'examples': representatives}


def main():
    start = perf_counter()
    atlas = axis_atlas()
    cubes = cube_values(P)
    multiplicities, separating_cells = Counter(), Counter()
    normalized_menu = (P - 2)**2 * (P - 1)
    example_keys = set()
    examples = []
    totals = Counter()
    for prefix, candidates in make_branches(atlas):
        forms = tuple(shape_tuple(candidate) for candidate in candidates)
        assert len(forms) == len(set(forms)) <= 6
        multiplicities[len(forms)] += 1
        has_ridge = False
        for candidate, form in zip(candidates, forms):
            has_ridge |= len(candidate) == 4
            totals['ridge' if len(candidate) == 4 else 'separated'] += 1
            assert tuple(expanded_value(form, x, y) for x, y in CROSS) == prefix
        if len(forms) > 1:
            cell, output = separator(candidates, cubes)
            separating_cells[cell] += 1
            assert all(expanded_value(form, *cell) == value for form, value in zip(forms, output))
        else:
            cell, output = None, None
        if len(candidates) not in example_keys or (has_ridge and 'ridge' not in example_keys):
            for form in forms:
                full_table = direct_table(form, P)
                assert all(len(set(line)) == P for axis in (full_table, zip(*full_table)) for line in axis)
            example_keys.add(len(candidates))
            if has_ridge:
                example_keys.add('ridge')
            examples.append({'prefix': prefix, 'cell': cell, 'predictions': output, 'forms': forms})
    expected = formula_counts(P)
    normalization = P * (P - 1)
    assert totals['separated'] * normalization == expected['expanded_separated']
    assert totals['ridge'] * normalization == expected['expanded_ridge']
    assert expected['expanded_total'] > P**5
    result = {'seconds': perf_counter() - start, 'normalized_menu': normalized_menu,
              'viable_prefixes': sum(multiplicities.values()), 'axis_triples': len(atlas),
              'candidate_multiplicities': dict(multiplicities), 'totals': dict(totals),
              'separating_cells': sorted(separating_cells.items()), 'examples': examples,
              'fixed_query_counterexamples': fixed_query_counterexamples(atlas),
              'field_to_fifth': P**5, 'full_tables': expected['expanded_total'], 'worst_case_adaptive_queries': 6}
    (OUT / 'adaptive.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ('examples', 'separating_cells', 'fixed_query_counterexamples')}, indent=2))


if __name__ == '__main__':
    main()
