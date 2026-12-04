"""Search exact separated-family ambiguities with coordinate and chart faults."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb
from random import Random
from time import process_time

from common import DIRECTIONS, FIT, HELD, P, RESULTS, CpuCap, charts, cpu_cap, label_domains, repair_cells, shifted, write_json
from aliases import axis_polynomials, causes, extend, product_at
from family import separated_coefficients
from fit import solve_packet
from w317_replay import independent_census, literal, rename
from w317_reveal import separating_query, table_grid

CAP = 900
POINTS = tuple(x for x, _ in FIT)
INVERSES = (0, *(pow(i, -1, P) for i in range(1, P)))
ROOTS = defaultdict(list)
for z in range(P):
    ROOTS[z*z % P].append(z)
ERASURES = [(pair, tuple(i for i in range(len(FIT)) if i not in pair))
            for pair in combinations(range(len(FIT)), 2)]


def quadratic_roots(a, b, c):
    a, b, c = a % P, b % P, c % P
    if a:
        return tuple((d - b) * INVERSES[2*a % P] % P for d in ROOTS[(b*b - 4*a*c) % P])
    if b:
        return (-c*INVERSES[b] % P,)
    return tuple(range(P)) if c == 0 else ()


@lru_cache(maxsize=16384)
def axis_completions(difference):
    dl, dq, dg = difference
    forms = []
    if not dq and not dg:
        forms.extend(((a, 0, 0), ((a+dl) % P, 0, 0))
                     for a in range(1, P) if (a+dl) % P)
    if dg:
        forward = (dq*dq*INVERSES[3*dg % P] % P, dq, dg)
        old = (forward[0]-dl) % P
        if old:
            forms.append(((old, 0, 0), forward))
        reverse = (-forward[0] % P, -dq % P, -dg % P)
        new = (reverse[0]+dl) % P
        if new:
            forms.append((reverse, (new, 0, 0)))
    for a in range(1, P):
        b = (a + dg) % P
        if not b:
            continue
        for q in quadratic_roots(-dg, 2*a*dq, a*dq*dq - 3*a*b*dl):
            first = (q*q*INVERSES[3*a % P] % P, q, a)
            second = ((q+dq)**2*INVERSES[3*b % P] % P, (q+dq) % P, b)
            forms.append((first, second))
    return forms


def difference_polynomials():
    for roots_count in (6, 5):
        for roots in combinations(POINTS, roots_count):
            base = product_at(roots)
            options = (None,) if roots_count == 6 else (None, *(t for t in range(P) if t in roots or t not in POINTS))
            for root in options:
                polynomial = base if root is None else product_at((*roots, root))
                yield roots_count, tuple(polynomial + [0]*(7-len(polynomial)))


def curve_delta(polynomial):
    return tuple(sum(z*t**j for j, z in enumerate(polynomial))*INVERSES[t**3 % P] % P for t in POINTS)


def possible_masks(delta):
    options = []
    for pair, kept in ERASURES:
        steps = {delta[i] for i in kept if delta[i]}
        if len(steps) <= 4 and causes(steps):
            options.append((pair, kept))
    return options


def literal_cause(differences):
    steps = set(differences) - {0}
    if not steps:
        return True
    pairs = [{a, -a % P} for a in steps]
    if any(steps <= x | y for x in pairs for y in pairs):
        return True
    return len(steps) <= 2 or (len(steps) == 3 and sum(steps) % P == 0)


def independent_checks():
    axis = axis_polynomials()
    rng = Random(20261205317)
    cases = {(0, 0, 0)}
    while len(cases) < 256:
        cases.add(tuple(rng.randrange(P) for _ in range(3)))
    for difference in cases:
        brute = {(before, after) for before in axis
                 if (after := tuple((a+b) % P for a, b in zip(before, difference))) in axis}
        solved = axis_completions(difference)
        assert sorted(solved) == sorted(brute)
    samples = set(rng.sample(range(924 + 792*77), 128))
    checked = 0
    for i, (_, polynomial) in enumerate(difference_polynomials()):
        if i not in samples:
            continue
        steps = curve_delta(polynomial)
        fast = possible_masks(steps)
        pure = [(pair, kept) for pair, kept in ERASURES
                if literal_cause(steps[j] for j in kept)]
        assert fast == pure
        checked += 1
    assert checked == 128
    return {'axis_comparisons': len(cases), 'difference_filter_comparisons': checked}


def check_pair(left, right, masks, right_form, tally):
    for (i, j), kept in masks:
        if extend(tuple(left[k] for k in kept), tuple(right[k] for k in kept)) is None:
            continue
        tally['punctured_chart_matches'] += 1
        for site in (i, j):
            for shift in DIRECTIONS:
                cell = shifted(FIT[site], shift, P)
                reported = FIT[:site] + (cell,) + FIT[site+1:]
                for repair in (0, *(1 + 4*k + a for k in (i, j) for a in range(4))):
                    points = repair_cells(reported, repair, P)
                    revised = list(right)
                    if repair and points[(repair-1)//4] != FIT[(repair-1)//4]:
                        k = (repair-1)//4
                        revised[k] = literal(right_form, *points[k])
                    if not repair or (repair-1)//4 != site:
                        revised[site] = literal(right_form, *cell)
                    else:
                        revised[site] = literal(right_form, *points[site])
                    extension = extend(left, tuple(revised))
                    tally['literal_relative_extensions'] += 1
                    if extension:
                        _, swaps = extension
                        return reported, repair, site, swaps
    return None


def search(tallies):
    axes = axis_polynomials()
    x_words = {axis: tuple(word[x] for x, _ in FIT) for axis, word in axes.items()}
    y_words = {axis: tuple(word[y] for _, y in FIT) for axis, word in axes.items()}
    for n_roots, polynomial in difference_polynomials():
        tally = tallies[n_roots]
        tally['started'] += 1
        delta = curve_delta(polynomial)
        assert sum(step == 0 for step in delta) == n_roots
        masks = possible_masks(delta)
        if not masks:
            tally['difference_filtered'] += 1
        else:
            tally['compatible_masks'] += len(masks)
            for x1, x2 in axis_completions(tuple(polynomial[4:])):
                for y1, y2 in axis_completions(tuple(polynomial[2::-1])):
                    tally['axis_pair_combinations'] += 1
                    left = tuple((a+b) % P for a, b in zip(x_words[x1], y_words[y1]))
                    right = tuple((a+d) % P for a, d in zip(left, delta))
                    right_form = separated_coefficients(polynomial[3], x2, y2)
                    match = check_pair(left, right, masks, right_form, tally)
                    if match:
                        return n_roots, polynomial, separated_coefficients(0, x1, y1), right_form, match
        tally['closed'] += 1
        if tally['closed'] % 10_000 == 0:
            print(f'agreement={n_roots}: {tally["closed"]} differences closed', flush=True)
    return None


def verify(witness):
    n_roots, polynomial, left, right, (reported, repair, site, swaps) = witness
    grids = [table_grid(form) for form in (left, right)]
    assert grids[0] != grids[1]
    assert all(len(set(line)) == P for table in grids for axis in (table, zip(*table)) for line in axis)
    assert sum(grids[0][x][y] == grids[1][x][y] for x, y in FIT) == n_roots
    left_repair = next(i for i in range(1, 49) if repair_cells(reported, i, P) == FIT)
    expected = [tuple(rename(swap, grid[x][y]) for x, y in coordinates)
                for swap, grid, coordinates in zip(swaps, grids, (FIT, repair_cells(reported, repair, P)))]
    assert expected[0] == expected[1]
    physical = expected[0]
    primary = solve_packet(reported, physical, HELD)
    replay = independent_census(reported, physical, HELD)
    assert primary['tables'] == replay['tables'] and primary['forecasts'] == replay['forecasts']
    candidates = primary['tables']
    mapping = {form: dict(repairs) for form, repairs in candidates}
    for form, correction, swap in zip((left, right), (left_repair, repair), swaps):
        assert charts(P).index(swap) in mapping[form][correction]
    query = separating_query(candidates, reported)
    return {'nominal_agreements': n_roots, 'difference': polynomial, 'forms': (left, right),
            'charts': swaps, 'repairs': (left_repair, repair), 'plant_fault_site': site,
            'reported': reported, 'word': physical, 'query': query,
            'normalized_tables': len(candidates), 'forecast_domains': primary['forecasts'],
            'world_count': replay['replayed_worlds']}


def main():
    start = process_time()
    checks = independent_checks()
    tallies = {k: Counter() for k in (6, 5)}
    timed_out = False
    witness = None
    try:
        with cpu_cap(CAP):
            witness = search(tallies)
    except CpuCap:
        timed_out = True
    if witness is not None:
        witness = verify(witness)
    elif not timed_out:
        assert tallies[6]['closed'] == comb(12, 6)
        assert tallies[5]['closed'] == comb(12, 5) * 77
    result = {'status': 'witness' if witness else 'capped' if timed_out else 'closed',
              'counts': tallies, 'checks': checks, 'example': witness, 'cpu_cap': CAP,
              'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'ambiguity.json', result)
    print(f'{digest} {result}')


if __name__ == '__main__':
    main()
