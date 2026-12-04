"""A second four-curve certificate through full rank on moved-name supports."""

from collections import Counter
from itertools import combinations, product
import signal
from time import process_time

from protocol import FIT, P, RESULTS, read_json, write_json
from aliases import extend
from audit import curve_coefficients, exact_prefix_dependencies, first_repeat
from independent_replay import direct_table
from partial_replay import candidate_from_basis, reduce_rows
from solver import CpuCap, hit_cap

CAP = 600


def normalized_words():
    for slope in range(1, P):
        for c in range(P):
            yield 'ridge', tuple(((x + slope * y + c)**3 - c**3) % P for x, y in FIT)
    axes = tuple([(1, 0, 0)] + [(3 * c*c % P, 3 * c % P, 1) for c in range(P)])
    x_axis = tuple(tuple((a*x + b*x*x + c*x*x*x) % P for x, _ in FIT) for a, b, c in axes)
    y_axis = tuple(tuple((a*y + b*y*y + c*y*y*y) % P for _, y in FIT) for a, b, c in axes)
    scaled = tuple(tuple(gain * value % P for value in range(P)) for gain in range(1, P))
    for lookup in scaled:
        adjusted = [tuple(lookup[z] for z in col) for col in y_axis]
        for x_values, y_values in product(x_axis, adjusted):
            yield 'separated', tuple((a + b) % P for a, b in zip(x_values, y_values))


def candidate_subsets(word, names):
    # Four base-16 digits encode exact counts on the four independent curves.
    packed = {z: 0 for z in names}
    for i, z in enumerate(word):
        packed[z] += 1 << (4 * (i // 9))
    pairs = tuple(packed.items())
    for k in range(1, 5):
        for subset in combinations(pairs, k):
            total = sum(v for _, v in subset)
            # Counts never exceed 9, so adding 5 independently in each digit
            # tests count >= 3 by its high bit without creating a carry.
            if (total + 0x5555) & 0x8888 == 0x8888:
                yield tuple(z for z, _ in subset)


def matrix_for(word, support, constraints):
    index = {z: i for i, z in enumerate(support)}
    rows = []
    for position, dependency in constraints:
        row = [0] * len(support)
        if word[position] in index:
            row[index[word[position]]] = 1
        for source, value in dependency:
            if word[source] in index:
                row[index[word[source]]] -= value
        rows.append(tuple(v % P for v in row) + (0,))
    return rows


def enumerate_kernel(word, support, basis, pivots, counts):
    free = [i for i in range(len(support)) if i not in pivots]
    for values in product(range(1, P), repeat=len(free)):
        shifts = candidate_from_basis(basis, pivots, dict(zip(free, values)), len(support), P)
        if not all(shifts):
            continue
        moved = {z: (z + change) % P for z, change in zip(support, shifts)}
        corrected = tuple(moved.get(z, z) for z in word)
        counts['nonzero_shift_vectors'] += 1
        compatible = extend(word, corrected)
        if compatible is None:
            continue
        counts['chart_ambient_alternatives'] += 1
        fit, _ = curve_coefficients(corrected, 4)
        counts['legal_chart_alternatives'] += first_repeat(direct_table(fit, P)) is None


def main():
    start = process_time()
    previous = read_json(RESULTS / 'exhaustive_4.json')
    assert not previous['capped']
    rank, constraints = exact_prefix_dependencies(FIT, P)
    assert rank == 16
    audited = {law: Counter() for law in ('ridge', 'separated')}
    capped = False
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        for law, word in normalized_words():
            counts = audited[law]
            names = Counter(word)
            support_count = 0
            if sum(sorted(names.values())[-4:]) >= 12:
                for support in candidate_subsets(word, names):
                    support_count += 1
                    matrix = matrix_for(word, support, constraints)
                    basis, pivots, inconsistent = reduce_rows(matrix, len(support), P)
                    assert not inconsistent
                    counts['singular_supports'] += len(pivots) != len(support)
                    counts['full_column_rank'] += len(pivots) == len(support)
                    if len(pivots) != len(support):
                        enumerate_kernel(word, support, basis, pivots, counts)
            else:
                counts['frequency_bound'] += 1
            counts['closed'] += 1
            counts['coverage_supports'] += support_count
            counts['shapes_with_coverage_support'] += bool(support_count)
    except CpuCap:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    if not capped:
        for law, counts in audited.items():
            first = previous['counts'][law]
            for key in ('closed', 'coverage_supports', 'shapes_with_coverage_support', 'frequency_bound'):
                assert counts.get(key, 0) == first.get(key, 0)
            assert counts['chart_ambient_alternatives'] == first.get('ambient_alternatives', 0)
            assert counts['legal_chart_alternatives'] == first.get('legal_alternatives', 0)
    result = {'capped': capped, 'rank': rank, 'counts': audited,
              'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'four_replay.json', result)
    print(f'{digest} {result}', flush=True)


if __name__ == '__main__':
    main()
