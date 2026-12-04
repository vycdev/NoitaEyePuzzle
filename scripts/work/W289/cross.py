"""A 12-query adaptive certificate and fixed same-row cross extensions."""

from array import array
from itertools import combinations
from random import Random
import signal
from time import process_time

from protocol import BULK, P, RESULTS, charts, positions, read_json, relabel, write_json
from aliases import extend
from audit import first_repeat
from family import ridge_coefficients, separated_coefficients
from independent_replay import direct_table, slice_coefficients
from rows import pairings, row_recovery
from solver import CpuCap, hit_cap

SEED = 20261207289
CAP = 300


def axis_cells(columns):
    return tuple((x, 0) for x in columns) + tuple((0, y) for y in columns if y)


def derive_candidates(columns, physical):
    origin = physical[0]
    x_axis = row_recovery(columns, physical[:6])
    y_axis = row_recovery(columns, (origin, *physical[6:]))
    assert x_axis is not None and y_axis is not None
    x_word, x_charts = x_axis
    y_word, y_charts = y_axis
    compatible = x_charts & y_charts
    assert compatible
    assert x_word[0] == y_word[0]
    constant = x_word[0]
    x_coeff = slice_coefficients(columns[:4], x_word[:4], P)
    y_coeff = slice_coefficients(columns[:4], y_word[:4], P)
    separated = separated_coefficients(constant, x_coeff[1:], y_coeff[1:])
    gain = x_coeff[3]
    if not gain or not y_coeff[3]:
        return separated, None, None, compatible
    shift = x_coeff[2] * pow(3 * gain, -1, P) % P
    slope = next(b for b in range(1, P) if gain * b**3 % P == y_coeff[3])
    offset = (constant - gain * shift**3) % P
    y_expected = tuple((gain * (b * slope + shift)**3 + offset) % P for b in columns)
    if y_expected != y_word:
        return separated, None, None, compatible
    return separated, ridge_coefficients(gain, slope, shift, offset, P), (gain, slope, shift, offset), compatible


def at_y(data, y):
    b, c = data
    ridge = ((1 + b * y + c)**3 - c**3) % P
    separated = ((1 + c)**3 + (b * y + c)**3 - 2 * c**3) % P
    return ridge, separated


def axis_word(columns, b, c):
    return tuple(((x + c)**3 - c**3) % P for x in columns) + tuple(
        ((b * y + c)**3 - c**3) % P for y in columns if y)


def adaptive_cell(named, gain, slope, shift, offset):
    row_start = (gain * (1 + shift)**3 + offset) % P
    constant = (gain * (-shift)**3 + offset) % P
    z = min(set(named) - {row_start, constant})
    target = (z - offset) * pow(gain, -1, P) % P
    root = pow(target, 55, P)
    y = (root - 1 - shift) * pow(slope, -1, P) % P
    assert y != 0 and y != (-1 - 2 * shift) * pow(slope, -1, P) % P
    return 1, y


def fixed_quartet():
    for positions in combinations(range(1, P), 4):
        # If all four change, two complete pairs must have equal -B/A ratios.
        if any(((a*a + b*b) * (c+d) - (c*c + d*d) * (a+b)) % P == 0
               for (a, b), (c, d) in pairings(positions)):
            continue
        # A coincidence r leaves either a full cycle or an opposite pair.
        forbidden = False
        for r in positions:
            differences = [y * (y - r) % P for y in positions if y != r]
            if sum(differences) % P == 0 or any((a + b) % P == 0 for a, b in combinations(differences, 2)):
                forbidden = True
                break
        if not forbidden:
            return positions
    raise RuntimeError('No four-cell certificate')


def exact_extension(axes, values):
    left, right = zip(*values)
    return extend(tuple(axes) + left, tuple(axes) + right)


def finite_census(columns, fixed):
    shapes = [(b, c) for b in range(1, P) for c in range(P)]
    triples = tuple(combinations(range(1, P), 3))
    indices = {points: i for i, points in enumerate(triples)}
    matches = array('H', [0]) * len(triples)
    named_proofs = []
    weak = 0
    for shape_number, shape in enumerate(shapes, 1):
        b, c = shape
        word = axis_word(columns, b, c)
        named = set(word)
        _, y = adaptive_cell(named, 1, b, c, -c**3 % P)
        pair = at_y(shape, y)
        assert pair[0] in named and pair[0] != pair[1]
        exact = [(r, left) for r in range(1, P) if (left := at_y(shape, r)[0]) in named and left != at_y(shape, r)[1]]
        assert (y, pair[0]) in exact and pair[0] == min(output for _, output in exact)
        named_proofs.append(len(exact))
        assert exact_extension(word, [at_y(shape, col) for col in fixed]) is None

        coincidence = (-1 - 2 * c) * pow(b, -1, P) % P
        if not coincidence:
            continue
        unseen = []
        for col in range(1, P):
            first, second = at_y(shape, col)
            if col != coincidence and first not in named and second not in named:
                unseen.append(col)
        for left, right in combinations(unseen, 2):
            subset = tuple(sorted((coincidence, left, right)))
            index = indices[subset]
            if not matches[index]:
                matches[index] = shape_number
                weak += 1
    extra = 0
    for i, triple in enumerate(triples):
        if not matches[i]:
            for number, (b, c) in enumerate(shapes, 1):
                axes = axis_word(columns, b, c)
                if exact_extension(axes, [at_y((b, c), y) for y in triple]) is not None:
                    matches[i] = number
                    extra += 1
                    break

    for i, number in enumerate(matches):
        if not number:
            continue
        b, c = shapes[number - 1]
        # Independent literal monomial calculation of the adjacent full-table forms.
        axes = axis_word(columns, b, c)
        cols = triples[i]
        left = tuple((1 + b * y + c)**3 % P - c**3 % P for y in cols)
        right = tuple((1 + 3*c + 3*c*c + b**3*y**3 + 3*b*b*c*y*y + 3*b*c*c*y) % P for y in cols)
        left = tuple(z % P for z in left)
        difference = tuple((3*b*y*(1+b*y+2*c)) % P for y in cols)
        assert tuple((a - z) % P for a, z in zip(left, right)) == difference
        outcome = extend(axes + left, axes + right)
        assert outcome is not None
        _, swaps = outcome
        assert relabel(axes + left, swaps[0]) == relabel(axes + right, swaps[1])

    first_witness = next((triples[i], shapes[number - 1]) for i, number in enumerate(matches) if number)
    cells, shape = first_witness
    b, c = shape
    first = direct_table(ridge_coefficients(1, b, c, -c**3 % P, P), P)
    axes = axis_cells(columns)
    cross = positions(first, axes)
    second = [[(first[x][0] + first[0][y] - first[0][0]) % P for y in range(P)] for x in range(P)]
    assert first != second and first_repeat(first) is None and first_repeat(second) is None
    example_indices = axes + tuple((1, y) for y in cells)
    raw = [positions(table, example_indices) for table in (first, second)]
    full = extend(*raw)
    assert full is not None and positions(second, axes) == cross
    manifest = write_json(BULK / 'cross_triple_witnesses.json',
                          {'trials': len(triples), 'shape_order': 'slope 1..82, shift 0..82',
                           'triple_order': 'lexicographic', 'one_based_shape_indices': matches.tolist()})
    return {'shapes': len(shapes), 'adaptive_options_range': (min(named_proofs), max(named_proofs)),
            'fixed_triples': len(triples), 'via_coincidence': weak, 'via_other_pattern': extra,
            'ambiguous_triples': sum(bool(value) for value in matches),
            'first_witness': {'triple': cells, 'shape': shape, 'faults': full[1],
                              'raw_word': relabel(raw[0], full[1][0])},
            'fixed_four_columns': fixed, 'witnesses_sha256': manifest}


def full_replay(columns):
    rng = Random(SEED)
    fits = []
    cells = axis_cells(columns)
    menu = charts(P)
    for slope in (1, 2, 7, 13, 28, 40, 67, 82):
        for shift in (0, 1, 39):
            true = ridge_coefficients(1, slope, shift, -shift**3 % P, P)
            ridge = direct_table(true, P)
            separated = [[(ridge[x][0] + ridge[0][y] - ridge[0][0]) % P for y in range(P)] for x in range(P)]
            assert first_repeat(ridge) is None and first_repeat(separated) is None and ridge != separated
            fault = tuple(sorted(rng.sample(range(P), 2)))
            word = positions(ridge, cells)
            physical = relabel(word, fault)
            assert positions(separated, cells) == word
            s, r, params, feasible = derive_candidates(columns, physical)
            assert r == true and direct_table(s, P) == separated
            index = menu.index(fault)
            assert index in feasible
            assert feasible == {i for i, candidate in enumerate(menu) if relabel(physical, candidate) == word}
            cell = adaptive_cell(word, *params)
            diagrams = {group: {relabel(positions(table, (cell,)), menu[i])[0] for i in feasible}
                       for group, table in [('ridge', ridge), ('separated', separated)]}
            assert not diagrams['ridge'] & diagrams['separated']
            assert len(diagrams['ridge']) == 1
            cases = [relabel(positions(table, (cell,)), fault)[0] for table in (ridge, separated)]
            assert cases[0] in diagrams['ridge'] and cases[1] in diagrams['separated']
            fits.append({'slope': slope, 'shift': shift, 'fault': fault, 'chart_count': len(feasible),
                         'query': cell, 'reported_values_in_both_worlds': cases,
                         'ridge_forecast_count': len(diagrams['ridge']),
                         'separated_forecast_count': len(diagrams['separated'])})
    return fits


def main():
    start = process_time()
    columns = tuple(read_json(RESULTS / 'rows.json')['columns'])
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        trial = finite_census(columns, fixed_quartet())
        cases = full_replay(columns)
    except CpuCap:
        result = {'capped': True, 'status': 'UNKNOWN'}
    else:
        result = {'capped': False, 'cross': axis_cells(columns), 'finite': trial,
                  'complete_table_replay_pairs': cases}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    result['cpu_seconds'] = round(process_time() - start, 6)
    digest = write_json(RESULTS / 'cross.json', result)
    print(f'cross {digest}  {result.get("finite", result)}')


if __name__ == '__main__':
    main()
