"""Full, grouped twelve-point robust-coordinate identifiability census."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import prod
from time import process_time

from common import FIT, P, RESULTS, CpuCap, charts, cpu_cap, read_json, stencil, write_json
from exhaustive import LAYOUTS, PERM_COUNT, normalized_shapes, plant_coefficients
from aliases import extend
from audit import apply, interpolation_basis
from hyperbola import read_restriction
from partial_replay import candidate_from_basis, reduce_rows
from prefix_bound import INVERSES, null_basis, parity_columns, physical_alias, root_values, set_indices, support_menu, verify_witness
from prefix_replay import words
from w317_replay import independent_extension, literal, newton_points, power_form, rename
from w317_reveal import table_grid

CAP = 1000
N = len(FIT)
ALL = (1 << N) - 1
ERASURES = tuple(combinations(range(N), 2))


def partitions(word, kept):
    groups = {}
    for i in kept:
        groups[word[i]] = groups.get(word[i], 0) | (1 << i)
    return tuple(groups.values())


def catalogue(route, eligible):
    source = normalized_shapes(FIT) if route == 'primary' else words(FIT)
    initial = defaultdict(list)
    for law, values in source:
        if eligible < PERM_COUNT and sum(sorted(Counter(values).values())[-4:]) < N-8:
            continue
        word = bytes(values)
        initial[partitions(word, range(N))].append((law, word))
    assert sum(map(len, initial.values())) == eligible
    if N == 12:
        assert len(initial) == 14176
    return initial


def contracted_patterns(catalogue_here, keep_mask):
    for whole, entries in catalogue_here.items():
        key = tuple(sorted((group & keep_mask for group in whole if group & keep_mask),
                           key=lambda mask: mask & -mask))
        yield key, entries


def cycle_constraints(layout):
    width = len(layout)
    cycles = set()
    for start in range(width):
        seen = set()
        j = start
        while j < width and j not in seen:
            seen.add(j)
            j = layout[j]
        if j == start:
            cycles.add(tuple(sorted(seen)))
    return tuple(sorted(cycles))


CYCLES = {layout: cycle_constraints(layout) for group in LAYOUTS.values() for layout in group}


def independent_chart_menu():
    def apply(swap, z):
        return swap[1-swap.index(z)] if z in swap else z

    for n in range(1, 5):
        allowed = set()
        for first in charts(8):
            for second in charts(8):
                visible = tuple(apply(second, apply(first, z)) for z in range(n))
                if any(i == z for i, z in enumerate(visible)):
                    continue
                new = {}
                allowed.add(tuple(z if z < n else new.setdefault(z, n+len(new)) for z in visible))
        assert allowed == set(LAYOUTS[n])


def root_span(unchanged, positions):
    root_mask = sum(1 << i for i in unchanged)
    masked = root_values(N, root_mask)
    width = 7-len(unchanged)
    assert width >= 1
    if width == 1:
        if any(masked[sites[0]] != masked[j] for sites in positions for j in sites[1:]):
            return ()
        return (tuple(masked[sites[0]] for sites in positions),)
    rows = (tuple(masked[sites[0]]*(sites[0]+1)**k - masked[j]*(j+1)**k for k in range(width))
            for sites in positions for j in sites[1:])
    basis = null_basis(rows, width)
    return tuple(tuple(masked[i] * sum(a*(i+1)**k for k, a in enumerate(vector)) % P
                       for i in (sites[0] for sites in positions)) for vector in basis)


def parity_span(erased, positions):
    columns = parity_columns(N, erased)
    sums = [tuple(sum(col) % P for col in zip(*(columns[j] for j in sites))) for sites in positions]
    return null_basis(zip(*sums), len(positions))


def restrict_cycles(basis, layout):
    cycles = CYCLES[layout]
    if not cycles:
        return basis
    if len(basis) == 1:
        return () if any(sum(basis[0][i] for i in circle) % P for circle in cycles) else basis
    rows = [tuple(sum(generator[i] for i in circle) for generator in basis) for circle in cycles]
    return tuple(tuple(sum(a*b for a, b in zip(s, vector)) % P for s in zip(*basis))
                 for vector in null_basis(rows, len(basis)))


def fit_shifts(basis, names, layout, all_visible):
    width = len(names)
    known = [(i, (names[j]-names[i]) % P) for i, j in enumerate(layout) if j < width]
    if len(basis) == 1:
        if known:
            i, delta = known[0]
            assert basis[0][i]
            amps = (delta*INVERSES[basis[0][i]] % P,)
        else:
            amps = range(1, P)
        shifts = (tuple(amp*x % P for x in basis[0]) for amp in amps)
    else:
        n = len(basis)
        matrix = [tuple(vec[i] for vec in basis) + (delta,) for i, delta in known]
        equations, pivots, inconsistent = reduce_rows(matrix, n, P)
        if inconsistent:
            return
        free = [j for j in range(n) if j not in pivots]
        parameters = (candidate_from_basis(equations, pivots, dict(zip(free, values)), n, P)
                      for values in product(range(P), repeat=len(free)))
        shifts = (tuple(sum(a*b for a, b in zip(row, params)) % P for row in zip(*basis))
                  for params in parameters)
    for shift in shifts:
        if any(x == 0 for x in shift) or any(shift[i] != value for i, value in known):
            continue
        corrected = tuple((z+d) % P for z, d in zip(names, shift))
        unseen = [value for group, value in zip(layout, corrected) if group >= width]
        if len(set(unseen)) == len(unseen) and not any(z in all_visible for z in unseen):
            yield corrected


def verify_punctured(kept, erased, forms, before, after):
    grids = tuple(table_grid(form) for form in forms)
    assert grids[0] != grids[1]
    assert all(len(set(line)) == P for table in grids for axis in (table, zip(*table)) for line in axis)
    _, swaps = extend(before, after)
    normalized = [tuple(grid[x][y] for x, y in (FIT[i] for i in kept)) for grid in grids]
    assert normalized == [before, after]
    raw = [tuple(rename(swap, z) for z in samples) for swap, samples in zip(swaps, normalized)]
    assert raw[0] == raw[1]
    nodes = tuple(FIT[i][0] for i in kept[:7])
    for form, samples in zip(forms, normalized):
        coefficients, terms = newton_points(nodes, tuple(z*t**3 % P for t, z in zip(nodes, samples)))
        assert independent_extension(power_form(coefficients, terms)) == form
    return {'erased_positions': erased, 'kept_cells': [FIT[i] for i in kept], 'forms': forms,
            'charts': swaps, 'shared_projected_word': raw[0]}


def simple_support_rejections(kept, keep_mask, route):
    rejected = set()
    if route == 'independent':
        # The moment parity weights are 1/(t^3 times the Lagrange denominator)
        # after factoring out the t^3 restriction multiplier from the null vector.
        denominators = {i: prod(i-j for j in kept if j != i)*INVERSES[(i+1)**3 % P] % P
                        for i in kept}
    for changed in combinations(kept, N-8):
        moved = sum(1 << i for i in changed)
        if route == 'primary':
            weights = root_values(N, keep_mask ^ moved)
            shifts = {weights[i] for i in changed}
        else:
            shifts = {denominators[i]*INVERSES[prod(i-j for j in changed if j != i) % P] % P
                      for i in changed}
        # Only a common scale remains in this one-dimensional space.
        if len(shifts) > 4:
            rejected.add(moved)
    return rejected


def search_mask(route, index, erased_pair, all_groups, eligible, punctured_only):
    drops = sum(1 << i for i in erased_pair)
    kept = tuple(i for i in range(N) if i not in erased_pair)
    compact = defaultdict(list)
    for pat, entries in contracted_patterns(all_groups, ALL ^ drops):
        compact[pat].append(entries)
    counts = Counter(partitions=len(compact), plants=sum(len(seq) for chunks in compact.values() for seq in chunks))
    assert counts['plants'] == eligible
    punctured = set()
    legal = set()
    geometry = {}
    keep_mask = ALL ^ drops
    impossible = simple_support_rejections(kept, keep_mask, route) if N >= 14 else set()
    basis_weights = interpolation_basis(tuple(i+1 for i in kept[:7]), P)
    sample_weights = tuple((i+1)**3 % P for i in kept[:7])
    for pat in sorted(compact):
        positions = [tuple(set_indices(mask)) for mask in pat]
        frequencies = {i: len(sites) for i, sites in enumerate(positions)}
        for support in support_menu(frequencies, N-8):
            support = tuple(sorted(support))
            masks = tuple(pat[i] for i in support)
            counts['supports'] += 1
            moved_mask = sum(masks)
            if moved_mask in impossible:
                continue
            if masks not in geometry:
                changed = tuple(positions[i] for i in support)
                unchanged = tuple(i for i in kept if not (moved_mask >> i) & 1)
                assert len(unchanged) <= 6
                base = root_span(unchanged, changed) if route == 'primary' else parity_span(drops, changed)
                layouts = []
                if base:
                    for layout in LAYOUTS[len(support)]:
                        basis = restrict_cycles(base, layout)
                        if basis and all(any(column) for column in zip(*basis)):
                            layouts.append((layout, basis))
                geometry[masks] = bool(base), layouts
            singular, layouts = geometry[masks]
            if not singular:
                continue
            counts['singular_supports'] += 1
            counts['layout_supports'] += len(layouts)
            for layout, basis in layouts:
                for entries in compact[pat]:
                    for law, word in entries:
                        counts['plant_layout_trials'] += 1
                        names = tuple(word[positions[i][0]] for i in support)
                        visible = {word[sites[0]] for sites in positions}
                        for replacement in fit_shifts(basis, names, layout, visible):
                            change = dict(zip(names, replacement))
                            before = tuple(word[i] for i in kept)
                            after = tuple(change.get(z, z) for z in before)
                            assert extend(before, after) is not None
                            key = (law, after)
                            punctured.add(key)
                            series = apply(basis_weights, tuple(z*w % P for z, w in zip(after, sample_weights)), P)
                            form = read_restriction(series)
                            if form is None:
                                continue
                            assert all(literal(form, *FIT[i]) == z for i, z in zip(kept, after))
                            legal.add((law, form))
                            first = plant_coefficients(law)
                            if punctured_only:
                                return None, verify_punctured(kept, erased_pair, (first, form), before, after)
                            possible = physical_alias(tuple(word), first, form, FIT, erased_pair)
                            if possible is not None:
                                return None, verify_witness(possible, FIT)
    counts['punctured_charts'] = len(punctured)
    counts['punctured_legal'] = len(legal)
    digest = sha256(repr((sorted(punctured), sorted(legal))).encode()).hexdigest()
    return {'ordinal': index, 'erased_positions': erased_pair, 'counts': counts,
            'candidates_sha256': digest, 'normalized_legal_pairs': sorted(legal)}, None


def main():
    global FIT, N, ALL, ERASURES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', choices=('primary', 'independent'))
    parser.add_argument('--prefix', type=int, choices=(11, 12, 14, 15), default=12)
    parser.add_argument('--punctured-only', action='store_true')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--prior-charge', type=float, default=0.0)
    args = parser.parse_args()
    route = args.route
    assert args.punctured_only == (args.prefix in (14, 15))
    FIT = stencil(P, (1,), range(1, args.prefix+1))
    N = len(FIT)
    ALL = (1 << N) - 1
    ERASURES = tuple(combinations(range(N), 2))
    capacity = CAP if N == 12 else 420 if N == 11 else 600
    destination = RESULTS / (f'grouped_{route}.json' if N == 12 else f'grouped_{N}_{route}.json')
    start = process_time()
    eligible = PERM_COUNT
    if args.punctured_only:
        frequency = read_json(RESULTS / 'frequency_primary.json')
        assert frequency['count'] == PERM_COUNT
        eligible = next(row['eligible'] for row in frequency['prefixes'] if row['length'] == N)
    independent_chart_menu()
    previous_cpu = 0.0
    output = []
    if args.resume:
        previous = read_json(destination)
        assert previous['status'] in ('in_progress', 'capped')
        output = previous['masks']
        previous_cpu = max(previous['cpu_seconds'], args.prior_charge)
        assert 0 < previous_cpu < capacity
    witness = None
    status = 'closed'
    try:
        with cpu_cap(capacity - previous_cpu):
            groups = catalogue(route, eligible)
            for i, pair in enumerate(ERASURES[len(output):], len(output)+1):
                receipt, witness = search_mask(route, i, pair, groups, eligible, args.punctured_only)
                if witness is not None:
                    status = 'punctured_witness' if args.punctured_only else 'witness'
                    break
                output.append(receipt)
                print(f'{route}: {i} erasure masks in {process_time()-start:.1f} CPU s '
                      f'{receipt["counts"]["punctured_legal"]} legal at {pair}', flush=True)
                write_json(destination,
                           {'status': 'in_progress', 'masks': output, 'witness': None, 'cpu_cap': capacity,
                            'cpu_seconds': round(previous_cpu + process_time() - start, 6)})
    except CpuCap:
        status = 'capped'
    if status == 'closed':
        assert len(output) == len(ERASURES)
    result = {'status': status, 'masks': output, 'witness': witness, 'cpu_cap': capacity,
              'cpu_seconds': round(previous_cpu + process_time() - start, 6)}
    digest = write_json(destination, result)
    print(f'{route}: {status}, {len(output)} masks, {digest}')


if __name__ == '__main__':
    main()
