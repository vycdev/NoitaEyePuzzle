"""Prove or refute shorter prefixes under chart and coordinate mistakes."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from time import process_time

from common import DIRECTIONS, HELD, P, RESULTS, CpuCap, charts, cpu_cap, read_json, repair_cells, shifted, stencil, write_json
from exhaustive import PERM_COUNT, normalized_shapes, plant_coefficients
from aliases import extend, product_at
from ambiguity import INVERSES
from audit import exact_prefix_dependencies
from fit import solve_packet
from hyperbola import lagrange_replay, read_restriction
from prefix import coverage_patterns
from prefix_replay import words
from w317_replay import independent_census, literal, rename
from w317_reveal import separating_query, table_grid

TOTAL = 1650
PRIMARY_CAP = 600
REPLAY_CAP = 900


def set_indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


@lru_cache(maxsize=60000)
def root_values(n, root_mask):
    knots = tuple(i+1 for i in set_indices(root_mask))
    inverse = [0] + [INVERSES[t**3 % P] for t in range(1, n+1)]
    values = []
    for t in range(1, n+1):
        a = inverse[t]
        for root in knots:
            a = a*(t-root) % P
        values.append(a)
    return tuple(values)


def null_basis(rows, width):
    echelon = {}
    for raw in rows:
        row = tuple(z % P for z in raw)
        for k, pivot in sorted(echelon.items()):
            if row[k]:
                v = row[k]
                row = tuple((a - v*b) % P for a, b in zip(row, pivot))
        key = next((i for i, z in enumerate(row) if z), None)
        if key is not None:
            v = INVERSES[row[key]]
            echelon[key] = tuple(z*v % P for z in row)
            if len(echelon) == width:
                return ()
    result = []
    for free in range(width):
        if free in echelon:
            continue
        vector = [0] * width
        vector[free] = 1
        for i, row in sorted(echelon.items(), reverse=True):
            vector[i] = -sum(a*b for a, b in zip(row[i+1:], vector[i+1:])) % P
        result.append(tuple(vector))
    return tuple(result)


def vectors(basis):
    if len(basis) == 1:
        for amp in range(1, P):
            yield tuple(a*amp % P for a in basis[0])
    elif basis:
        for gains in product(range(P), repeat=len(basis)):
            if any(gains):
                yield tuple(sum(a*b for a, b in zip(row, gains)) % P for row in zip(*basis))


def primary_kernel(n, root_mask, positions):
    values = root_values(n, root_mask)
    width = 7 - len(tuple(set_indices(root_mask)))
    assert width >= 1
    constraints = [(sites[0], k) for sites in positions for k in sites[1:]]
    if width == 1:
        if any(values[i] != values[j] for i, j in constraints):
            return
        for amp in range(1, P):
            yield tuple(values[sites[0]]*amp % P for sites in positions)
        return
    rows = (tuple(values[i]*(i+1)**k - values[j]*(j+1)**k for k in range(width))
            for i, j in constraints)
    basis = null_basis(rows, width)
    for vector in vectors(basis):
        yield tuple(values[s[0]] * sum(a*(s[0]+1)**k for k, a in enumerate(vector)) % P for s in positions)


@lru_cache(maxsize=300)
def parity_columns(n, erased):
    keep = tuple(i for i in range(n) if not ((erased >> i) & 1))
    cells = stencil(P, (1,), (i+1 for i in keep))
    rank, dependencies = exact_prefix_dependencies(cells, P)
    assert rank == 7
    rows = []
    for i, dependencies_here in dependencies:
        row = [0] * n
        row[keep[i]] = 1
        for j, value in dependencies_here:
            row[keep[j]] = -value
        rows.append(row)
    return tuple(zip(*rows))


@lru_cache(maxsize=180000)
def parity_kernel_basis(n, erased, positions):
    columns = parity_columns(n, erased)
    support_columns = [tuple(sum(row) for row in zip(*(columns[j] for j in sites))) for sites in positions]
    return null_basis(zip(*support_columns), len(positions))


def secondary_kernel(n, erased, positions):
    ordered = tuple(sorted(positions))
    basis = parity_kernel_basis(n, erased, ordered)
    if basis:
        order = tuple(ordered.index(group) for group in positions)
        for vector in vectors(basis):
            yield tuple(vector[j] for j in order)


def support_menu(frequencies, threshold):
    layers = {}
    for z, count in sorted(frequencies.items()):
        layers.setdefault(count, []).append(z)
    frequencies = sorted(layers)
    pattern = tuple((degree, len(layers[degree])) for degree in frequencies)
    for choice in coverage_patterns(pattern, threshold):
        lists = [tuple(combinations(layers[degree], k)) for degree, k in zip(frequencies, choice) if k]
        for chunks in product(*lists):
            yield tuple(z for chunk in chunks for z in chunk)


def independent_supports(frequencies, threshold):
    order = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))

    def visit(i, members, count, room):
        for j in range(i, len(order)):
            if count + sum(v for _, v in order[j:j+room]) < threshold:
                break
            z, k = order[j]
            group = (*members, z)
            if count+k >= threshold:
                yield group
            if room > 1:
                yield from visit(j+1, group, count+k, room-1)

    return visit(0, (), 0, 4)


def physical_alias(word, first_form, second_form, cells, erased, directions=DIRECTIONS):
    right = tuple(literal(second_form, *cell) for cell in cells)
    local = {(i, cell): literal(second_form, *cell)
             for i in erased for cell in (cells[i], *(shifted(cells[i], d, P) for d in directions))}
    for site in erased:
        for reporting_shift in directions:
            report = shifted(cells[site], reporting_shift, P)
            reported = cells[:site] + (report,) + cells[site+1:]
            for repair in (0, *(1 + len(directions)*i + d for i in erased for d in range(len(directions)))):
                adjusted = repair_cells(reported, repair, P, directions)
                test = list(right)
                for i in erased:
                    cell = adjusted[i]
                    key = (i, cell)
                    if key not in local:
                        local[key] = literal(second_form, *cell)
                    test[i] = local[key]
                compatibility = extend(word, tuple(test))
                if compatibility is not None:
                    left_repair = next(i for i in range(1, 1 + len(directions)*len(cells))
                                       if repair_cells(reported, i, P, directions) == cells)
                    return (first_form, second_form), (left_repair, repair), compatibility[1], reported
    return None


def verify_witness(raw, cells, directions=DIRECTIONS):
    forms, repairs, swaps, reported = raw
    grids = [table_grid(form) for form in forms]
    assert grids[0] != grids[1]
    assert all(len(set(line)) == P for table in grids for axis in (table, zip(*table)) for line in axis)
    emitted = [tuple(rename(swap, grid[x][y]) for x, y in repair_cells(reported, repair, P, directions))
               for swap, grid, repair in zip(swaps, grids, repairs)]
    assert emitted[0] == emitted[1] and repairs[0] != 0 and repair_cells(reported, repairs[0], P, directions) == cells
    primary = solve_packet(reported, emitted[0], HELD, directions)
    other = independent_census(reported, emitted[0], HELD, directions)
    assert primary['tables'] == other['tables'] and primary['forecasts'] == other['forecasts']
    completion = {form: dict(repairs_here) for form, repairs_here in primary['tables']}
    for form, repair, swap in zip(forms, repairs, swaps):
        assert charts(P).index(swap) in completion[form][repair]
    candidate_tables = primary['tables']
    picked = [entry for entry in candidate_tables if entry[0] in forms]
    query = separating_query(picked, reported, cells, directions)
    result = {'forms': forms, 'repairs': repairs, 'charts': swaps, 'reported': reported, 'word': emitted[0],
              'tables': len(completion), 'query': query, 'raw_forecast_domains': primary['forecasts']}
    if len(candidate_tables) > 2:
        result['query_for_all_tables'] = separating_query(candidate_tables, reported, cells, directions)
    return result


def check_length(n, route, cap, expectation):
    start = process_time()
    cells = stencil(P, (1,), range(1, n+1))
    erasures = [(i, j, (1 << i) | (1 << j), tuple(k for k in range(n) if k not in (i, j)))
                for i, j in combinations(range(n), 2)]
    threshold = n-8
    whole = (1 << n) - 1
    counts = Counter()
    held_witness = None
    status = 'closed'
    try:
        with cpu_cap(cap):
            source = normalized_shapes(cells) if route == 'primary' else words(cells)
            for law, word in source:
                frequencies = Counter(word)
                if sum(sorted(frequencies.values())[-4:]) >= threshold:
                    counts['eligible_shapes'] += 1
                    masks = {}
                    for i, z in enumerate(word):
                        masks[z] = masks.get(z, 0) | (1 << i)
                    supports = support_menu(frequencies, threshold) if route == 'primary' else independent_supports(frequencies, threshold)
                    for support in supports:
                        counts['eligible_supports'] += 1
                        grouping = tuple(masks[z] for z in support)
                        moved = sum(grouping)
                        support_size = sum(frequencies[z] for z in support)
                        for i, j, dropped, kept in erasures:
                            moved_kept = moved & ~dropped
                            visibility = support_size - ((moved >> i) & 1) - ((moved >> j) & 1)
                            if visibility < threshold or not all(g & ~dropped for g in grouping):
                                continue
                            counts['eligible_erasures'] += 1
                            positions = tuple(tuple(set_indices(g & ~dropped)) for g in grouping)
                            root_mask = whole ^ (moved_kept | dropped)
                            kernel = (primary_kernel(n, root_mask, positions) if route == 'primary'
                                      else secondary_kernel(n, dropped, positions))
                            singular = False
                            for shifts in kernel:
                                counts['nonnull_vectors'] += 1
                                singular = True
                                if not all(shifts):
                                    continue
                                names = dict(zip(support, shifts))
                                first = tuple(word[k] for k in kept)
                                second = tuple((word[k] + names.get(word[k], 0)) % P for k in kept)
                                if extend(first, second) is None:
                                    continue
                                counts['punctured_charts'] += 1
                                restriction = lagrange_replay([(k+1, z) for k, z in zip(kept[:7], second)])
                                form = read_restriction(restriction)
                                if form is None:
                                    continue
                                counts['punctured_legal_tables'] += 1
                                assert all(literal(form, *cells[k]) == z for k, z in zip(kept, second))
                                held_witness = physical_alias(word, plant_coefficients(law), form, cells, (i, j))
                                if held_witness:
                                    break
                            counts['singular_erasures'] += singular
                            if held_witness:
                                break
                        if held_witness:
                            break
                if held_witness:
                    status = 'witness'
                    break
                counts['closed_shapes'] += 1
                if counts['closed_shapes'] % 150_000 == 0:
                    print(f'{route} prefix={n}: {counts["closed_shapes"]} closed, '
                          f'{process_time()-start:.1f} CPU s', flush=True)
    except CpuCap:
        status = 'capped'
    if status == 'closed':
        assert counts['closed_shapes'] == PERM_COUNT and counts['eligible_shapes'] == expectation
    witness = verify_witness(held_witness, cells) if held_witness else None
    return {'length': n, 'route': route, 'status': status, 'counts': counts,
            'example': witness, 'cpu_seconds': round(process_time() - start, 6), 'cpu_cap': cap}


def next_prefix(reports):
    current = reports[-1]
    n, status = current['length'], current['status']
    if n == 18:
        return 16 if status == 'closed' else 20
    if n == 20:
        return 19 if status == 'closed' else None
    if n == 16 and status == 'witness':
        return 17
    if n in (16, 15, 14) and status == 'closed':
        return n - 1
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', choices=('primary', 'independent'))
    route = parser.parse_args().route
    a = read_json(RESULTS / 'frequency_primary.json')
    b = read_json(RESULTS / 'frequency_independent.json')
    assert a['count'] == b['count'] == PERM_COUNT and a['prefixes'] == b['prefixes']
    expected = {p['length']: p['eligible'] for p in a['prefixes']}
    start = process_time()
    results = []
    if route == 'primary':
        n = 18
        while n:
            cap = min(PRIMARY_CAP, TOTAL - (process_time()-start))
            if cap <= 0:
                break
            result = check_length(n, route, cap, expected[n])
            results.append(result)
            write_json(RESULTS / f'prefix_{route}.json', results)
            print(f'prefix {n}: {result["status"]} in {result["cpu_seconds"]:.3f} CPU s {result["counts"]}', flush=True)
            n = next_prefix(results)
    else:
        source = read_json(RESULTS / 'prefix_primary.json')
        for primary in sorted(source, key=lambda row: row['length']):
            if primary['status'] != 'closed':
                continue
            n = primary['length']
            cap = min(REPLAY_CAP, TOTAL - (process_time()-start))
            if cap <= 0:
                break
            result = check_length(n, route, cap, expected[n])
            if result['status'] == 'closed':
                assert result['counts'] == primary['counts'], (primary['counts'], result['counts'])
            results.append(result)
            write_json(RESULTS / f'prefix_{route}.json', results)
            print(f'prefix {n}: {result["status"]} in {result["cpu_seconds"]:.3f} CPU s {result["counts"]}', flush=True)


if __name__ == '__main__':
    main()
