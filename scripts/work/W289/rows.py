"""Prove a six-column row stencil and exercise the full Latin verifier."""

from collections import Counter
from itertools import combinations
from random import Random
from time import process_time

from protocol import HELD, P, RESULTS, charts, positions, projections, relabel, write_json
from aliases import axis_polynomials, extend, product_at
from audit import exact_prefix_dependencies, first_repeat
from independent_replay import direct_slice, direct_table, slice_coefficients, symbolic_plant, table_coefficients
from screen import LEGAL, make_table
from solver import Stencil, solve_dose

SEARCH_SEED = 20261205289
PLANT_SEED = 20261206289


def pairings(quartet):
    a, *other = quartet
    for b in other:
        c, d = (item for item in other if item != b)
        yield ((a, b), (c, d))


def root_value(roots, point):
    value = 1
    for root in roots:
        value = value * (point - root) % P
    return value


def obstructions(columns):
    counts = Counter()
    zeroes = Counter()
    for changed in combinations(columns, 3):
        roots = [t for t in columns if t not in changed]
        evaluations = [root_value(roots, t) for t in changed]
        counts['cycle'] += 1
        zeroes['cycle'] += sum(evaluations) % P == 0
        for a, b in combinations(evaluations, 2):
            counts['pair_with_unseen'] += 1
            zeroes['pair_with_unseen'] += (a + b) % P == 0
    for changed in combinations(columns, 4):
        roots = [t for t in columns if t not in changed]

        def equation(paired):
            a, b = paired
            qa, qb = root_value(roots, a), root_value(roots, b)
            return a * qa + b * qb, qa + qb

        for first, second in pairings(changed):
            a, b = equation(first)
            c, d = equation(second)
            counts['two_pairs'] += 1
            zeroes['two_pairs'] += (a * d - b * c) % P == 0
    assert counts == {'cycle': 20, 'pair_with_unseen': 60, 'two_pairs': 45}
    return zeroes


def choose_columns():
    rng = Random(SEARCH_SEED)
    for trial in range(1, 257):
        columns = (0, *sorted(rng.sample(range(1, P), 5)))
        if not any(obstructions(columns).values()):
            return columns, trial
    raise RuntimeError('No qualifying six-column stencil in 256 proposed sets')


def check_word(columns, fixed):
    items = sorted(fixed.items())
    points = tuple(t for t, _ in items[:4])
    values = tuple(z for _, z in items[:4])
    coefficients = slice_coefficients(points, values, P)
    table = direct_slice(coefficients, P)
    if not all(table[t] == z for t, z in items) or len(set(table)) != P:
        return None
    return tuple(table[t] for t in columns)


def independent_patterns(columns):
    counts = Counter()
    for t in range(-1, P):
        outputs = tuple(x if t == -1 else ((x + t)**3 - t**3) % P for x in columns)
        base = dict(zip(columns, outputs))
        for changed in combinations(columns, 3):
            for cycle in (changed, tuple(reversed(changed))):
                candidate = base.copy()
                for a, b in zip(cycle, cycle[1:] + cycle[:1]):
                    candidate[a] = base[b]
                assert check_word(columns, candidate) is None
                counts['cycle'] += 1
            for missing in changed:
                a, b = (x for x in changed if x != missing)
                candidate = {x: z for x, z in base.items() if x != missing}
                candidate[a], candidate[b] = base[b], base[a]
                result = check_word(columns, candidate)
                assert result is None or result[columns.index(missing)] in outputs
                counts['pair_with_unseen'] += 1
        for changed in combinations(columns, 4):
            for pairing in pairings(changed):
                candidate = base.copy()
                for a, b in pairing:
                    candidate[a], candidate[b] = base[b], base[a]
                assert check_word(columns, candidate) is None
                counts['two_pairs'] += 1
    assert sum(counts.values()) == 84 * 145
    return counts


def five_point_limit(columns):
    results = []
    for subset in combinations(columns, 5):
        for roots in combinations(subset, 3):
            constant, linear, quadratic, leading = product_at(roots)
            assert leading == 1
            shift = quadratic * pow(3, -1, P) % P
            amplitude = (3 * shift**2 - linear) % P
            assert amplitude
            f = direct_slice((0, amplitude, 0, 0), P)
            g = direct_slice((constant, linear + amplitude, quadratic, 1), P)
            assert len(set(f)) == len(set(g)) == P
            words = [tuple(row[t] for t in subset) for row in (f, g)]
            assert tuple(t for t in subset if f[t] == g[t]) == roots
            mapped = extend(*words)
            assert mapped is not None
            _, faults = mapped
            assert relabel(words[0], faults[0]) == relabel(words[1], faults[1])
            results.append({'points': subset, 'roots': roots, 'linear': amplitude,
                            'polynomial_difference': (constant, linear, quadratic, 1), 'faults': faults})
    return results


def row_recovery(columns, values):
    choices = {}
    for word, indices in projections(values, P).items():
        result = check_word(columns, dict(zip(columns, word)))
        if result is not None:
            assert word == result
            choices[word] = set(indices)
    assert len(choices) <= 1
    return next(iter(choices.items()), None)


def independent_grid_recovery(rows, columns, word):
    matched = [row_recovery(columns, word[i * 6:i * 6 + 6]) for i in range(len(rows))]
    if not all(result is not None for result in matched):
        return {}, None
    chart_set = set.intersection(*(result[1] for result in matched))
    if not chart_set:
        return {}, None
    grid = {(x, y): value for x, result in zip(rows, matched) for y, value in zip(columns, result[0])}
    coefficients = table_coefficients(rows, columns[:4], grid, P)
    table = direct_table(coefficients, P)
    assert all(table[x][y] == z for (x, y), z in grid.items())
    collision = first_repeat(table)
    return ({} if collision else {tuple(tuple(row) for row in table): chart_set}), collision


def check_grid(columns):
    rows = (0, 1, 2, 3)
    cells = tuple((x, y) for x in rows for y in columns)
    held = tuple(cell for cell in HELD if cell not in cells)
    assert exact_prefix_dependencies(cells, P)[0] == 16
    stencil = Stencil(cells, P)
    rng = Random(PLANT_SEED)
    tallies = Counter()
    cases = []

    def solve(law, table, swap):
        word = relabel(positions(table, cells), swap)
        found = solve_dose(stencil, word, held)
        expected, collision = independent_grid_recovery(rows, columns, word)
        fitted = {entry['table']: {i for i, _ in entry['chart_forecasts']} for entry in found['survivors']}
        assert fitted == expected
        true_table = tuple(tuple(row) for row in table)
        ix = charts(P).index(tuple(swap))
        goal = 'legal' if law in LEGAL else law
        report = {'law': law, 'fault': swap, 'normalized_tables': len(fitted),
                  'compatible_charts': sum(map(len, fitted.values())), 'outcomes': found['outcomes']}
        if goal == 'legal':
            assert list(fitted) == [true_table] and ix in fitted[true_table]
            forecasts = dict(found['survivors'][0]['chart_forecasts'])
            assert forecasts[ix] == relabel(positions(table, held), swap)
        if goal in ('higher', 'cyclic'):
            assert not fitted
        if goal.startswith('illegal_'):
            repeat = first_repeat(table)
            assert repeat is not None and repeat[0] == goal.split('_')[1]
            if goal.endswith('column'):
                assert collision == repeat
            true_labels = relabel(word, swap)
            representative = projections(word, P)[true_labels][0]
            status, details = {i: (kind, data) for i, kind, data in found['certificates']}[representative]
            assert status == 'illegal_table' and list(details[1]) == repeat
            assert direct_table(details[0], P) == table
            report['generating_chart_first_collision'] = repeat
        tallies[goal] += 1
        cases.append(report)

    for i in range(12):
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        permutations = tuple(rng.sample(range(P), P) for _ in range(3))
        fault = tuple(sorted(rng.sample(range(P), 2)))
        for law in (LEGAL[i // 4], 'higher', 'cyclic'):
            table = make_table(law, axes, permutations, P)
            assert table == symbolic_plant(law, axes, permutations, P)
            solve(law, table, fault)
    column_illegal = [[(x + y + x * x * y) % P for y in range(P)] for x in range(P)]
    solve('illegal_column', column_illegal, (0, 82))
    solve('illegal_row', [list(row) for row in zip(*column_illegal)], (0, 82))
    return {'rank': stencil.rank, 'fit': cells, 'holdout': held, 'cases': cases, 'tallies': tallies}


def main():
    start = process_time()
    columns, trial = choose_columns()
    first = process_time()
    pattern_counts = independent_patterns(columns)
    lower = five_point_limit(columns)
    grid = check_grid(columns)
    receipt = {'columns': columns, 'trial': trial, 'algebra_failures': obstructions(columns),
               'independent_patterns': pattern_counts, 'five_point_examples': lower, 'grid': grid,
               'search_cpu_seconds': round(first - start, 6), 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'rows.json', receipt)
    print(f'rows {digest}  chosen {columns} on draw {trial}  {sum(pattern_counts.values())} patterns')


if __name__ == '__main__':
    main()
