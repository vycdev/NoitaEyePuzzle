"""A second two-curve census using Laurent coefficients and finite kernels."""

from collections import Counter
from itertools import combinations, product
import signal
from time import process_time

from protocol import FIT, P, RESULTS, positions, write_json
from aliases import extend
from audit import curve_coefficients, exact_prefix_dependencies, first_repeat, interpolation_basis, legal_first_curve
from independent_replay import direct_table
from partial_replay import candidate_from_basis, reduce_rows
from solver import CpuCap, hit_cap

CAP = 1500
CELLS = FIT[:18]
INV = (0, *(pow(v, -1, P) for v in range(1, P)))


def normalized_words():
    for slope in range(1, P):
        for c in range(P):
            yield ('ridge', slope, c), tuple(((x + slope * y + c)**3 - c**3) % P for x, y in CELLS)
    axes = tuple([(1, 0, 0)] + [(3 * c*c % P, 3 * c % P, 1) for c in range(P)])
    x_axis = tuple(tuple((a*x + b*x*x + c*x*x*x) % P for x, _ in CELLS) for a, b, c in axes)
    y_axis = tuple(tuple((a*y + b*y*y + c*y*y*y) % P for _, y in CELLS) for a, b, c in axes)
    for gain in range(1, P):
        lookup = tuple(gain * value % P for value in range(P))
        adjusted = [tuple(lookup[z] for z in col) for col in y_axis]
        for (i, xs), (j, ys) in product(enumerate(x_axis), enumerate(adjusted)):
            yield ('separated', i, j, gain), tuple((a + b) % P for a, b in zip(xs, ys))


def weights():
    basis = interpolation_basis(tuple(range(1, 8)), P)
    low = tuple(t**3 * a % P for t, a in enumerate(basis[0], 1)) + (0, 0)
    high = tuple(t**3 * a % P for t, a in enumerate(basis[6], 1)) + (0, 0)
    local = []
    for t in (8, 9):
        local.append(tuple(sum(t**i * factor for i, factor in enumerate(col)) * s**3 % P
                           for s, col in enumerate(zip(*basis), 1)) +
                     tuple(-t**3 % P if v == t else 0 for v in (8, 9)))
    blank = (0,) * 9
    checks = (local[0] + blank, local[1] + blank, blank + local[0], blank + local[1],
              high + tuple(-v % P for v in high), tuple(-8 * v % P for v in low) + low)
    for row in checks:
        assert all(sum(a * x**i * y**j for a, (x, y) in zip(row, CELLS)) % P == 0
                   for i in range(4) for j in range(4))
    _, pivots, _ = reduce_rows([row + (0,) for row in checks], len(CELLS), P)
    assert len(pivots) == 6 and exact_prefix_dependencies(CELLS, P)[0] == 12
    return tuple(zip(*checks))


def adequate(total):
    return ((total + 0x55) & 0x88) == 0x88


def coverage(names, packed):
    groups = {}
    singles = [(z, packed[z]) for z in names]
    for i, (z, a) in enumerate(singles):
        if adequate(a):
            yield (z,)
        for w, b in singles[i+1:]:
            size = a + b
            groups.setdefault(size, []).append((z, w))
            if adequate(size):
                yield z, w
    for weight, pairing in groups.items():
        following_singles = [z for z, count in singles if adequate(weight + count)]
        right_pairings = [value for score, value in groups.items() if adequate(weight + score)]
        for a, b in pairing:
            for c in following_singles:
                if c > b:
                    yield a, b, c
            for matches in right_pairings:
                for c, d in matches:
                    if c > b:
                        yield a, b, c, d


def columns_for(word, weighted, counts):
    result = {z: [0] * 6 for z in counts}
    for z, vector in zip(word, weighted):
        col = result[z]
        col[0] += vector[0]
        col[1] += vector[1]
        col[2] += vector[2]
        col[3] += vector[3]
        col[4] += vector[4]
        col[5] += vector[5]
    return {z: tuple(v % P for v in col) for z, col in result.items()}


def dependent(support, columns, cache):
    # Cache elimination state for shared prefixes of the sorted supports.
    if support not in cache:
        previous = dependent(support[:-1], columns, cache)
        if previous is None:
            cache[support] = None
        else:
            reduced = list(columns[support[-1]])
            for pivot, vector in previous:
                a = reduced[pivot]
                if a:
                    for j in range(pivot + 1, 6):
                        reduced[j] = (reduced[j] - a * vector[j]) % P
                    reduced[pivot] = 0
            j = next((i for i, value in enumerate(reduced) if value), None)
            if j is None:
                cache[support] = None
            else:
                vector = tuple(v * INV[reduced[j]] % P for v in reduced)
                cache[support] = tuple(sorted((*previous, (j, vector))))
    return cache[support]


def alternatives(word, support, columns):
    matrix = [tuple(row) + (0,) for row in zip(*(columns[z] for z in support))]
    basis, pivots, inconsistent = reduce_rows(matrix, len(support), P)
    assert not inconsistent and len(pivots) < len(support)
    free = [i for i in range(len(support)) if i not in pivots]
    ambient = checked = 0
    legal = []
    for values in product(range(1, P), repeat=len(free)):
        shifts = candidate_from_basis(basis, pivots, dict(zip(free, values)), len(support), P)
        if not all(shifts):
            continue
        checked += 1
        table = {z: (z + change) % P for z, change in zip(support, shifts)}
        corrected = tuple(table.get(z, z) for z in word)
        if extend(word, corrected) is None:
            continue
        ambient += 1
        _, restriction = curve_coefficients(corrected, 2)
        coefficients = legal_first_curve(restriction, corrected)
        if coefficients is None:
            continue
        plant = direct_table(coefficients, P)
        if first_repeat(plant) is None and positions(plant, CELLS) == corrected:
            legal.append(coefficients)
    return checked, ambient, legal


def main():
    start = process_time()
    weighted = weights()
    outcomes = {family: Counter() for family in ('separated', 'ridge')}
    retained = {}
    last_closed = None
    capped = False
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        for i, (law, word) in enumerate(normalized_words(), 1):
            counts = outcomes[law[0]]
            frequencies = Counter(word)
            if sum(sorted(frequencies.values())[-4:]) < 6:
                counts['frequency_bound'] += 1
            else:
                packed = Counter(word[:9])
                for name in word[9:]:
                    packed[name] += 16
                options = coverage(sorted(frequencies), packed)
                cache = {(): ()}
                columns = None
                qualified = ambient = 0
                for support in options:
                    qualified += 1
                    if columns is None:
                        columns = columns_for(word, weighted, frequencies)
                    if dependent(support, columns, cache) is not None:
                        continue
                    counts['singular_supports'] += 1
                    checked, possible, legal = alternatives(word, support, columns)
                    counts['kernel_vectors'] += checked
                    counts['ambient_alternatives'] += possible
                    counts['legal_alternatives'] += len(legal)
                    ambient += possible
                    if legal:
                        retained.setdefault(str(law), legal[0])
                counts['coverage_supports'] += qualified
                counts['shapes_with_coverage_support'] += bool(qualified)
                counts['ambient_shapes'] += bool(ambient)
            counts['closed'] += 1
            last_closed = law
            if i % 100_000 == 0:
                print(f'two-curve independent replay: {i} shapes in {process_time() - start:.1f} CPU s', flush=True)
    except CpuCap:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    result = {'capped': capped, 'last_closed': last_closed, 'kind_counts': outcomes,
              'example_coefficients': list(retained.items())[:8], 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'two_replay.json', result)
    print(f'{digest} {result}', flush=True)


if __name__ == '__main__':
    main()
