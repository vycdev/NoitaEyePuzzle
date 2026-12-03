"""Dose study for exact partial completion against nearby Latin tables."""

from collections import Counter
import json
from random import Random
from time import perf_counter

from algebra import latin_collisions
from family import family_of
from independent_replay import direct_table, symbolic_plant, table_coefficients
from partial import two_completions
from partial_replay import bidegree_space, replay_packet
from screen import LEGAL, OUT, P, make_table


SEED = 20261213130
DOSES = (7, 8, 10, 16, 24, 48, 64)
ARMS = ('clean', 'row_swap', 'output_swap')
DESIGNS = ('uniform', 'dispersed')


def planted_coefficients(plant):
    nodes = tuple(range(4))
    grid = {(x, y): plant[x][y] for x in nodes for y in nodes}
    result = table_coefficients(nodes, nodes, grid, P)
    assert family_of(result, P) is not None
    assert direct_table(result, P) == plant
    return result


def independent_values(candidate, cells):
    return all(sum(candidate[4 * i + j] * x**i * y**j for i in range(4) for j in range(4)) % P == z
               for x, y, z in cells)


def compare(cells, full_replay):
    seen = two_completions(cells, P)
    expected, rank, baseline = replay_packet(cells, P)
    assert len(seen) == len(expected)
    if len(seen) == 1:
        assert seen == expected
    for candidate in set(seen + expected):
        assert independent_values(candidate, cells)
        if full_replay:
            assert not list(latin_collisions(direct_table(candidate, P)))
    return seen, rank, baseline


def exact_fixtures():
    fixtures = {
        'single_column': (tuple((x, 0, x**3 % P) for x in range(8)), 2),
        'constant_diagonal': (tuple((x, 6 - x, 6**3 % P) for x in range(4)), 2),
        'fifth_disagrees': (tuple((x, 0, x**5 % P) for x in range(5)), 0),
        'latin_collision': (((0, 0, 1), (1, 0, 1)), 0),
    }
    results = {}
    for name, (cells, wanted) in fixtures.items():
        seen, rank, baseline = compare(cells, True)
        assert len(seen) == wanted
        results[name] = {'cells': cells, 'completions': seen, 'bidegree_rank': rank, 'baseline': baseline}
    return results


def main():
    start = perf_counter()
    fixtures = exact_fixtures()
    rng = Random(SEED)
    counts = {(design, dose, arm): Counter() for design in DESIGNS for dose in DOSES for arm in ARMS}
    rows = []
    for group in range(64):
        law = (*LEGAL, 'linear_sum')[group // 16]
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        row_a, row_b = rng.sample(range(P), 2)
        out_a, out_b = rng.sample(range(P), 2)
        uniform = [divmod(cell, P) for cell in rng.sample(range(P * P), 64)]
        dispersed = list(zip(rng.sample(range(P), 64), rng.sample(range(P), 64)))
        plant = make_table(law, axes, None, P)
        assert plant == symbolic_plant(law, axes, None, P)
        truth = planted_coefficients(plant)
        swapped_rows = plant.copy()
        swapped_rows[row_a], swapped_rows[row_b] = plant[row_b], plant[row_a]
        swapped_outputs = [[out_b if z == out_a else out_a if z == out_b else z for z in row] for row in plant]
        for altered in (swapped_rows, swapped_outputs):
            assert sum(a != b for left, right in zip(plant, altered) for a, b in zip(left, right)) == 2 * P
        for table in (plant, swapped_rows, swapped_outputs):
            assert not list(latin_collisions(table))
        group_log = {'case': group + 1, 'law': law, 'axes': axes, 'row_swap': (row_a, row_b),
                     'output_swap': (out_a, out_b), 'uniform': uniform, 'dispersed': dispersed, 'trials': []}
        for design, locations in zip(DESIGNS, (uniform, dispersed)):
            for dose in DOSES:
                for arm, table in zip(ARMS, (plant, swapped_rows, swapped_outputs)):
                    cells = [(x, y, table[x][y]) for x, y in locations[:dose]]
                    unchanged = [(x, y, z) for x, y, z in cells if z == plant[x][y]]
                    changed = len(cells) - len(unchanged)
                    candidates, rank, baseline = compare(cells, group == 0)
                    uniquely_parent = len(candidates) == 1 and candidates[0] == truth
                    assert not (not changed and len(candidates) == 1 and not uniquely_parent)
                    parent_anchor_rank = bidegree_space(unchanged, P)[0] if changed and len(unchanged) >= 16 else 0
                    tally = counts[design, dose, arm]
                    tally['packets'] += 1
                    tally['unique'] += len(candidates) == 1
                    tally['parent_unique'] += uniquely_parent
                    tally['multiple'] += len(candidates) == 2
                    tally['incompatible'] += not candidates
                    tally['baseline_incompatible'] += baseline == 'incompatible'
                    tally['baseline_unique'] += baseline == 'unique'
                    tally['visible'] += changed > 0
                    tally['visible_rejected'] += changed > 0 and not candidates
                    tally['invisible_rejected'] += not changed and not candidates
                    tally['rank16_unchanged_visible'] += parent_anchor_rank == 16
                    tally['rank16_unchanged_visible_rejected'] += parent_anchor_rank == 16 and not candidates
                    group_log['trials'].append((design, dose, arm, len(candidates), rank, baseline, changed, parent_anchor_rank))
        rows.append(group_log)
    clean_at_ten = sum(counts[design, 10, 'clean']['parent_unique'] for design in DESIGNS)
    visible_at_ten = {arm: {key: sum(counts[design, 10, arm][key] for design in DESIGNS)
                            for key in ('visible', 'visible_rejected')} for arm in ARMS[1:]}
    qualified = (clean_at_ten >= 124 and
                 all(row['visible'] >= 20 and row['visible_rejected'] * 10 >= row['visible'] * 9
                     for row in visible_at_ten.values()) and
                 all(not row['invisible_rejected'] and
                     row['rank16_unchanged_visible'] == row['rank16_unchanged_visible_rejected']
                     for row in counts.values()))
    summary = {design: {dose: {arm: dict(counts[design, dose, arm]) for arm in ARMS}
                        for dose in DOSES} for design in DESIGNS}
    receipt = {'seconds': perf_counter() - start, 'seed': SEED, 'qualified': qualified,
               'exact_fixtures': fixtures, 'clean_at_ten': clean_at_ten, 'visible_at_ten': visible_at_ten,
               'summary': summary, 'cases': rows}
    (OUT / 'near_alternatives.json').write_text(json.dumps(receipt, separators=(',', ':')) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('cases', 'summary')}, indent=2))


if __name__ == '__main__':
    main()
