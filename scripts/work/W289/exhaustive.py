"""Exhaust chart-induced table ambiguities on the W289 hyperbolas."""

import argparse
from collections import Counter
from itertools import combinations, permutations
from random import Random
import signal
from time import process_time

from protocol import FIT, HELD, P, RESULTS, positions, relabel, write_json
from aliases import extend
from audit import curve_coefficients, exact_prefix_dependencies, first_repeat, legal_first_curve, prefix_witness
from family import ridge_coefficients, separated_coefficients
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_word

CAP = 1500
PERM_COUNT = (P - 1) * P + (P + 1)**2 * (P - 1)
AUDIT_SEED = 20261208289
INVERSES = (0, *(pow(i, -1, P) for i in range(1, P)))


def normalized_shapes(cells):
    xs = tuple(x for x, _ in cells)
    ys = tuple(y for _, y in cells)
    cube = tuple(t**3 % P for t in range(P))
    for slope in range(1, P):
        linear = tuple((x + slope * y) % P for x, y in cells)
        for shift in range(P):
            offset = cube[shift]
            yield ('ridge', slope, shift), tuple((cube[(v + shift) % P] - offset) % P for v in linear)
    first = [xs]
    second = [ys]
    for shift in range(P):
        for axis, coords in ((first, xs), (second, ys)):
            axis.append(tuple((cube[(x + shift) % P] - cube[shift]) % P for x in coords))
    scaled = [[tuple(v * gain % P for v in row) for gain in range(1, P)] for row in second]
    for i, xs in enumerate(first):
        for j, words in enumerate(scaled):
            for gain, ys in enumerate(words, 1):
                yield ('separated', i, j, gain), tuple((x + y) % P for x, y in zip(xs, ys))


def sum_cover(partial, frequencies):
    needed = 3 - sum(frequencies.get(label, 0) for label in partial)
    if needed <= 0:
        yield partial
        return
    slots = 4 - len(partial)
    if not slots:
        return
    possible = tuple((z, n) for z, n in frequencies.items() if z not in partial)
    for z, n in possible:
        if n >= needed:
            yield partial | {z}
    if slots >= 2 and needed > 1:
        small = tuple((z, n) for z, n in possible if n < needed)
        for (z, n), (w, m) in combinations(small, 2):
            if n + m >= needed:
                yield partial | {z, w}
        if slots >= 3 and needed == 3:
            for names in combinations((z for z, n in small if n == 1), 3):
                yield partial.union(names)


def visible_supports(word, dose):
    names = Counter(word)
    if sum(sorted(names.values(), reverse=True)[:4]) < 3 * dose:
        return set(), True
    curves = [Counter(word[i:i+9]) for i in range(0, len(word), 9)]
    curves.sort(key=len)
    # A product with <=4 moved visible labels must cover each curve with one of
    # these minimal additions. Every superset up to four labels is also eligible.
    pool = {frozenset()}
    for curve in curves:
        pool = {extended for partial in pool for extended in sum_cover(partial, curve)}
        if not pool:
            return set(), False
    supports = set()
    for partial in pool:
        remainder = names.keys() - partial
        for extra in range(5 - len(partial)):
            for additions in combinations(remainder, extra):
                supports.add(tuple(sorted(partial.union(additions))))
    return supports, False


def literal_supports(word):
    names = sorted(set(word))
    curves = [tuple(word[i:i+9]) for i in range(0, len(word), 9)]
    return {subset for width in range(1, 5) for subset in combinations(names, width)
            if all(sum(z in subset for z in curve) >= 3 for curve in curves)}


def relative_layouts():
    options = {}
    for width in range(1, 5):
        partial = set()
        for size in range(max(2, width), 5):
            for mapping in permutations(range(size)):
                if any(i == z for i, z in enumerate(mapping)):
                    continue
                if size == 4 and any(mapping[mapping[i]] != i for i in range(size)):
                    continue
                unseen = {}
                word = tuple(z if z < width else unseen.setdefault(z, width + len(unseen)) for z in mapping[:width])
                partial.add(word)
        options[width] = tuple(sorted(partial))
    return options


LAYOUTS = relative_layouts()


def syndrome_columns(checks, word, names):
    columns = {z: [0] * len(checks) for z in names}
    for j, (i, weights) in enumerate(checks):
        columns[word[i]][j] += 1
        for index, value in weights:
            columns[word[index]][j] -= value
    return {z: tuple(a % P for a in values) for z, values in columns.items()}


def possible_endpoints(layout, support, columns, unseen):
    m = len(support)
    unknowns = max(0, max(layout) + 1 - m)
    groups = tuple(columns[z] for z in support)
    reported = tuple(support[target] if target < m else 0 for target in layout)
    differences = tuple(a - b for a, b in zip(reported, support))
    if not unknowns:
        if all(sum(a * b for a, b in zip(row, differences)) % P == 0 for row in zip(*groups)):
            yield ()
        return

    terms = [groups[layout.index(m + i)] for i in range(unknowns)]
    a = terms[0]
    b = terms[1] if unknowns == 2 else tuple(0 for _ in a)
    pivot_x = next((i for i, term in enumerate(a) if term), None)
    if pivot_x is None and unknowns == 2:
        pivot_y = next((i for i, term in enumerate(b) if term), None)
    else:
        pivot_y = None

    def residual(i):
        return -sum(group[i] * delta for group, delta in zip(groups, differences)) % P

    if pivot_x is None and pivot_y is None:
        if all(residual(i) == 0 for i in range(len(a))):
            yield from permutations(sorted(unseen), unknowns)
        return
    if pivot_y is not None:
        p = pivot_y
        y = residual(p) * INVERSES[b[p]] % P
        if y in unseen and all(residual(i) == b[i] * y % P for i in range(len(a))):
            yield from ((x, y) for x in sorted(unseen) if x != y)
        return

    p = pivot_x
    x_if_y_zero = residual(p) * INVERSES[a[p]] % P
    slope = -b[p] * INVERSES[a[p]] % P
    if unknowns == 1:
        if x_if_y_zero in unseen and all(residual(i) == a[i] * x_if_y_zero % P for i in range(len(a))):
            yield (x_if_y_zero,)
        return
    independent = next((i for i in range(len(a)) if (a[i] * slope + b[i]) % P), None)
    if independent is not None:
        i = independent
        denominator = (a[i] * slope + b[i]) % P
        y = (residual(i) - a[i] * x_if_y_zero) * INVERSES[denominator] % P
        candidates = (y,) if y in unseen else ()
    else:
        candidates = sorted(unseen)
    for y in candidates:
        x = (x_if_y_zero + slope * y) % P
        if x in unseen and x != y and all(residual(i) == (a[i] * x + b[i] * y) % P for i in range(len(a))):
            yield x, y


def independently_decoded(word, dose, rank):
    coefficients, restriction = curve_coefficients(word, dose)
    if rank != 16:
        coefficients = legal_first_curve(restriction, word)
        if coefficients is None:
            return None
    table = direct_table(coefficients, P)
    if first_repeat(table) is not None or positions(table, FIT[:9 * dose]) != word:
        return None
    return coefficients


def plant_coefficients(law):
    if law[0] == 'ridge':
        _, b, c = law
        return ridge_coefficients(1, b, c, -c**3 % P, P)
    _, i, j, gain = law

    def shape(index, scale):
        c = index - 1
        return (3 * scale * c**2 % P, 3 * scale * c % P, scale) if index else (scale, 0, 0)

    return separated_coefficients(0, shape(i, 1), shape(j, gain))


def example_for(law, word, projected, coefficients, dose):
    first = plant_coefficients(law)
    one, two = (direct_table(array, P) for array in (first, coefficients))
    assert first != coefficients and first_repeat(one) is None and first_repeat(two) is None
    cells = FIT[:9 * dose]
    assert positions(one, cells) == word and positions(two, cells) == projected
    expected = extend(word, projected)
    assert expected is not None
    cycles, faults = expected
    assert relabel(word, faults[0]) == relabel(projected, faults[1])
    return {'law': law, 'forms': (first, coefficients), 'cycle_sizes': cycles, 'faults': faults,
            'shared_physical_word': relabel(word, faults[0]),
            'held_words': [relabel(positions(table, HELD), fault) for table, fault in zip((one, two), faults)]}


def solve_shape(word, supports, stencil, dose, dependency):
    names = set(word)
    unseen = set(range(P)) - names
    columns = syndrome_columns(stencil.checks, word, names)
    ambient = set()
    layouts = 0
    for support in supports:
        for layout in LAYOUTS[len(support)]:
            layouts += 1
            for extra in possible_endpoints(layout, support, columns, unseen):
                possible = support + extra
                apply = {z: possible[to] for z, to in zip(support, layout)}
                transformed = tuple(apply.get(z, z) for z in word)
                ambient.add(transformed)

    tables = {}
    for changed in sorted(ambient):
        assert not prefix_witness(dependency, changed, P)
        assert extend(word, changed) is not None
        status, coefficient = solve_word(stencil, changed, {})
        reference = independently_decoded(changed, dose, stencil.rank)
        assert reference == (coefficient if status == 'accepted' else None)
        if reference is not None:
            tables[changed] = reference
    return tables, len(ambient), layouts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dose', type=int, choices=(2, 4))
    parser.add_argument('--cpu', type=int, default=CAP)
    args = parser.parse_args()
    assert 0 < args.cpu <= CAP
    start = process_time()
    cells = FIT[:9 * args.dose]
    stencil = Stencil(cells, P)
    rank, dependencies = exact_prefix_dependencies(cells, P)
    assert rank == stencil.rank
    trusted = set(Random(AUDIT_SEED).sample(range(PERM_COUNT), 128))
    counts = {kind: Counter() for kind in ('ridge', 'separated')}
    examples = {}
    last_closed = None
    capped = False
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, args.cpu)
    try:
        for i, (law, word) in enumerate(normalized_shapes(cells)):
            tally = counts[law[0]]
            supports, early = visible_supports(word, args.dose)
            if i in trusted:
                assert supports == literal_supports(word)
                tally['literal_shape_audits'] += 1
            if supports:
                fits, ambient, layouts = solve_shape(word, supports, stencil, args.dose, dependencies)
                tally['coverage_supports'] += len(supports)
                tally['shapes_with_coverage_support'] += 1
                tally['layouts_tested'] += layouts
                tally['ambient_alternatives'] += ambient
                tally['ambient_shapes'] += bool(ambient)
                for changed, form in sorted(fits.items()):
                    witness = example_for(law, word, changed, form, args.dose)
                    examples.setdefault(law[0], witness)
                    tally['legal_alternatives'] += 1
                tally['shapes_with_legal_alternative'] += bool(fits)
            tally['frequency_bound'] += early
            tally['closed'] += 1
            last_closed = law
            if (i + 1) % 50_000 == 0:
                print(f'{args.dose} curves: {i+1} shapes closed in {process_time() - start:.1f} CPU s', flush=True)
    except CpuCap:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    closed = sum(c['closed'] for c in counts.values())
    if not capped:
        assert closed == PERM_COUNT
        assert sum(c['literal_shape_audits'] for c in counts.values()) == 128
    output = {'curves': args.dose, 'closed_shapes': closed, 'total_shapes': PERM_COUNT, 'capped': capped,
              'last_closed': last_closed, 'counts': counts, 'examples': examples,
              'cpu_seconds': round(process_time() - start, 6), 'cpu_budget': args.cpu}
    digest = write_json(RESULTS / f'exhaustive_{args.dose}.json', output)
    print(f'{digest} {output}', flush=True)


if __name__ == '__main__':
    main()
