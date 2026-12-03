"""Check where the coefficient identity ceases to follow from field evaluations."""

from collections import Counter
from itertools import permutations, product
import json
from time import perf_counter

from family import family_of, multiply
from independent_replay import direct_slice, slice_coefficients
from screen import OUT


def reduced_squares(p):
    row_options = {i: [row for row in permutations(range(p)) if row[0] == i] for i in range(1, p)}

    def extend(rows, used):
        if len(rows) == p:
            yield rows
            return
        for row in row_options[len(rows)]:
            if all(value not in values for value, values in zip(row, used)):
                yield from extend((*rows, row), tuple(values | {value} for values, value in zip(used, row)))

    yield from extend((tuple(range(p)),), tuple({i} for i in range(p)))


def coefficient_identity(coefficients, p):
    bx = coefficients[8:12]
    a, c = coefficients[12:], coefficients[4:8]
    return tuple((left - 3 * right) % p for left, right in zip(multiply(bx, bx, p), multiply(a, c, p)))


def vanishes(polynomial, p):
    return all(sum(value * t**i for i, value in enumerate(polynomial)) % p == 0 for t in range(p))


def exhaustive_five():
    p = 5
    labels = range(p)
    nodes = tuple(range(4))
    shapes = list(product(labels, repeat=4))
    interpolation = {values: slice_coefficients(nodes, values, p) for values in shapes}
    expanded_values = {shape: tuple(direct_slice(shape, p)) for shape in shapes}
    reorderings = [(0, *tail) for tail in permutations(range(1, p))]
    symbols = tuple(permutations(labels))
    reduced = list(reduced_squares(p))
    seen = set()
    histogram = Counter()
    examples = {}
    for reduced_square in reduced:
        for ordering in reorderings:
            reordered = tuple(reduced_square[i] for i in ordering)
            for output in symbols:
                square = tuple(tuple(output[value] for value in row) for row in reordered)
                key = bytes(v for row in square for v in row)
                assert key not in seen
                seen.add(key)
                in_y = [interpolation[row[:4]] for row in square[:4]]
                y_major = tuple(interpolation[values] for values in zip(*in_y))
                coefficients = tuple(v for row in zip(*y_major) for v in row)
                assert tuple(expanded_values[axis] for axis in zip(*(expanded_values[y] for y in y_major))) == square
                transpose = tuple(v for axis in y_major for v in axis)
                identity_x = coefficient_identity(coefficients, p)
                identity_y = coefficient_identity(transpose, p)
                assert vanishes(identity_x, p) and vanishes(identity_y, p)
                tag = family_of(coefficients, p) or 'outside_both'
                defects = int(any(identity_x)) + int(any(identity_y))
                assert (defects > 0) == (tag == 'outside_both')
                histogram[tag, defects] += 1
                if defects and defects not in examples:
                    examples[defects] = {'square': square, 'coefficients': coefficients,
                                         'x_identity': identity_x, 'y_identity': identity_y}
    expect = {'separated': 2880, 'ridge': 400, 'outside_both': 158000}
    assert len(reduced) == 56 and len(seen) == 161280
    assert {family: sum(n for (category, _), n in histogram.items() if category == family)
            for family in expect} == expect
    return {'reduced': len(reduced), 'labeled': len(seen), 'expanded_cells': len(seen) * p * p,
            'classification': {f'{tag}:{defects}': n for (tag, defects), n in histogram.items()},
            'examples': examples}


def check_seven():
    p = 7
    unique = set()
    for a, b, d in product(range(1, p), range(1, p), range(p)):
        grid = tuple(tuple((a * x + b * y + d) % p for y in range(p)) for x in range(p))
        assert all(len(set(line)) == p for axis in (grid, zip(*grid)) for line in axis)
        unique.add(grid)
    assert len(unique) == p * (p - 1)**2
    return len(unique)


def main():
    start = perf_counter()
    report = {'field5': exhaustive_five(), 'field7': check_seven(), 'seconds': perf_counter() - start}
    (OUT / 'small_fields.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({**report, 'field5': {key: value for key, value in report['field5'].items() if key != 'examples'}}, indent=2))


if __name__ == '__main__':
    main()
