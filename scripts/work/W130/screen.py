"""Qualify cubic Latin tests on synthetic, supplied F83 transition cells."""

from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter

from algebra import (coefficient_table, evaluate, evaluate_table, interpolate, is_perm_poly,
                     latin_collisions)
import independent_replay as replay


P = 83
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W130'
SEED = 20261203130
LEGAL = ('sum_cube', 'cube_sum', 'cube_linear')
ALTERNATIVES = ('cyclic', 'higher')


def normalized_slice_census(p):
    families = {
        'linear': [(0, 1, 0, 0)],
        'quadratic': [(0, b, 1, 0) for b in range(p)],
        'cubic': [(0, c, b, 1) for b in range(p) for c in range(p)],
    }
    counts = {}
    pairs = tuple(combinations(range(p), 2))
    for family, tuples in families.items():
        legal = 0
        for coefficients in tuples:
            _, linear, quadratic, cubic = coefficients
            # Cancel the nonzero input difference from the collision equation.
            collision = any((linear + quadratic * (u + v) +
                             cubic * (u * u + u * v + v * v)) % p == 0 for u, v in pairs)
            permutation = len({evaluate(coefficients, x, p) for x in range(p)}) == p
            assert permutation == (not collision) == is_perm_poly(coefficients, p)
            legal += permutation
        counts[family] = {'normalized_tested': len(tuples), 'normalized_legal': legal,
                          'expanded_tested': len(tuples) * p * (p - 1),
                          'expanded_legal': legal * p * (p - 1)}
    counts['constant'] = {'expanded_tested': p, 'expanded_legal': 0}
    return counts


def draw_group(rng):
    labels = range(P)
    axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
    permutations = tuple(rng.sample(labels, P) for _ in range(3))
    rows = rng.sample(labels, 8)
    columns = rng.sample(labels, 8)
    fifth_columns = rng.sample([y for y in labels if y not in columns], 8)
    fifth_rows = rng.sample([x for x in labels if x not in rows], 8)
    return axes, permutations, rows, columns, fifth_columns, fifth_rows


def make_table(law, axes, permutations, p):
    formulas = {
        'sum_cube': lambda x, y: pow(x + y, 3, p),
        'cube_sum': lambda x, y: pow(x, 3, p) + pow(y, 3, p),
        'cube_linear': lambda x, y: pow(x, 3, p) + y,
        'linear_sum': lambda x, y: x + y,
        'higher': lambda x, y: pow(x, 5, p) + pow(y, 7, p),
        'cyclic': lambda x, y: permutations[2][(permutations[0][x] + permutations[1][y]) % p],
    }
    (a, b), (c, d), (e, f) = axes
    formula = formulas[law]
    return [[(e * formula((a * x + b) % p, (c * y + d) % p) + f) % p
             for y in range(p)] for x in range(p)]


def disclose(table, rows, columns, fifth_columns, fifth_rows):
    fitted_positions = [(x, y) for x in rows[:4] for y in columns[:4]]
    fitted_positions += [(x, y) for x in rows[4:] for y in columns[:4]]
    fitted_positions += [(x, y) for x in rows[:4] for y in columns[4:]]
    visit = {cell: table[cell[0]][cell[1]] for cell in fitted_positions}
    held_positions = list(zip(rows, fifth_columns)) + list(zip(fifth_rows, columns))
    withheld = {cell: table[cell[0]][cell[1]] for cell in held_positions}
    assert len(visit) == 48 and len(withheld) == 16 and not visit.keys() & withheld.keys()
    return visit, withheld


def fit_slices(rows, columns, observed, p):
    row_fits = {x: interpolate(((y, observed[x, y]) for y in columns[:4]), p) for x in rows}
    column_fits = {y: interpolate(((x, observed[x, y]) for x in rows[:4]), p) for y in columns}
    for fits, fixed, varying in ((row_fits, rows, columns[:4]), (column_fits, columns, rows[:4])):
        for label in fixed:
            values = tuple(observed[label, v] if fits is row_fits else observed[v, label]
                           for v in varying)
            expected = replay.slice_coefficients(tuple(varying), values, p)
            assert expected == fits[label]
            assert (len(set(replay.direct_slice(expected, p))) == p) == is_perm_poly(expected, p)
    return row_fits, column_fits


def check_partial_latin(observed, withheld):
    cells = {**observed, **withheld}
    return len(cells) == len({(x, z) for (x, y), z in cells.items()}) == len({
        (y, z) for (x, y), z in cells.items()
    })


def assess(rows, columns, observed, withheld, plant, p):
    assert check_partial_latin(observed, withheld)
    row_fits, column_fits = fit_slices(rows, columns, observed, p)
    slices = []
    for i, ((x, y), z) in enumerate(withheld.items()):
        axis, fixed, varying, coefficients = (('row', x, y, row_fits[x]) if i < len(rows)
                                               else ('column', y, x, column_fits[y]))
        predicted = evaluate(coefficients, varying, p)
        assert predicted == replay.direct_slice(coefficients, p)[varying]
        slices.append((axis, fixed, varying, z, predicted, is_perm_poly(coefficients, p)))

    disagreements = []
    for i, x in enumerate(rows):
        for j, y in enumerate(columns):
            first = evaluate(row_fits[x], y, p)
            second = evaluate(column_fits[y], x, p)
            if first != second:
                agreements = int(i < 4) + int(j < 4)
                disagreements.append((x, y, first, second, agreements))
    assert all(item[-1] < 2 for item in disagreements)

    rank, fit, inconsistent = coefficient_table(observed, p)
    assert rank == 16
    grid_fit = replay.table_coefficients(tuple(rows[:4]), tuple(columns[:4]), observed, p)
    full_candidate = replay.direct_table(grid_fit, p)
    for x in range(p):
        for y in range(p):
            assert full_candidate[x][y] == evaluate_table(grid_fit, x, y, p)
    fit_misses = [(x, y, z, full_candidate[x][y]) for (x, y), z in observed.items()
                  if full_candidate[x][y] != z]
    holdout_misses = [(x, y, z, full_candidate[x][y]) for (x, y), z in withheld.items()
                     if full_candidate[x][y] != z]
    assert bool(fit_misses) == inconsistent
    if not inconsistent:
        assert tuple(fit) == grid_fit
    collisions = list(latin_collisions(full_candidate))
    latin = not collisions
    assert latin == all(sorted(values) == list(range(p)) for values in [*full_candidate, *zip(*full_candidate)])
    return {
        'slices': slices, 'intersection_failures': dict(Counter(d[-1] for d in disagreements)),
        'first_intersection_failure': next(iter(disagreements), None),
        'coefficients_x_major': grid_fit, 'fit_rank': rank, 'fit_misses': len(fit_misses),
        'holdout_misses': len(holdout_misses), 'first_fit_miss': next(iter(fit_misses), None),
        'first_holdout_miss': next(iter(holdout_misses), None),
        'non_latin_slices_in_candidate': len(collisions),
        'first_candidate_collision': next(iter(collisions), None),
        'global_fit': latin and not inconsistent,
        'global_holdouts': latin and not inconsistent and not holdout_misses,
        'exact_full_table': full_candidate == plant,
        'contradiction': bool(disagreements or collisions or fit_misses or holdout_misses or
                              any(not item[-1] or item[-2] != item[-3] for item in slices)),
    }


def summarize(results):
    grouped = {}
    for law, reports in results.items():
        totals = Counter()
        for report in reports:
            for axis, _, _, actual, predicted, legal in report['slices']:
                totals[f'{axis}_legal'] += legal
                totals[f'{axis}_fifth'] += actual == predicted
                totals[f'{axis}_both'] += legal and actual == predicted
            totals['sheets'] += 1
            for key in ('global_fit', 'global_holdouts', 'exact_full_table', 'contradiction'):
                totals[key] += report[key]
            totals['pair_consistent'] += not report['intersection_failures']
            totals['all_local_legal'] += all(item[-1] for item in report['slices'])
            totals['all_local_fifths'] += all(item[-2] == item[-3] for item in report['slices'])
        grouped[law] = dict(totals)
    return grouped


def main():
    start = perf_counter()
    census = normalized_slice_census(P)
    tiny = [replay.exhaustive_tiny(p) for p in (5, 7)]
    records = {law: [] for law in (*LEGAL, *ALTERNATIVES, 'corrupted')}
    group_settings = []
    rng = Random(SEED)
    for i in range(24):
        axes, permutations, rows, columns, fifth_columns, fifth_rows = draw_group(rng)
        group_settings.append((axes, rows, columns, fifth_columns, fifth_rows))
        legal = LEGAL[i // 8]
        for law in (legal, *ALTERNATIVES):
            table = make_table(law, axes, permutations, P)
            assert not list(latin_collisions(table))
            assert table == replay.symbolic_plant(law, axes, permutations, P)
            observed, withheld = disclose(table, rows, columns, fifth_columns, fifth_rows)
            record = assess(rows, columns, observed, withheld, table, P)
            records[law].append({'group': i + 1, **record})
            if i == 0 and law == legal:
                cell = rows[0], columns[0]
                original = observed[cell]
                corruption = next((original + offset) % P for offset in range(1, P)
                                  if check_partial_latin({**observed, cell: (original + offset) % P}, withheld))
                corrupted = assess(rows, columns, {**observed, cell: corruption}, withheld, table, P)
                records['corrupted'].append({'group': 1, 'changed': (*cell, original, corruption), **corrupted})
    summary = summarize(records)
    qualifies = (all(summary[law]['exact_full_table'] == summary[law]['global_holdouts'] == 8 for law in LEGAL)
                 and all(summary[law]['contradiction'] >= 18 for law in ALTERNATIVES)
                 and summary['corrupted']['contradiction'] == 1)
    receipt = {'seconds': perf_counter() - start, 'seed': SEED, 'qualified': qualifies,
               'normalized_census': census, 'tiny': tiny, 'summary': summary,
               'groups': group_settings, 'records': records}
    (OUT / 'qualification.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('groups', 'records')}, indent=2))


if __name__ == '__main__':
    main()
