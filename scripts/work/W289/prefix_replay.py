"""Independently replay a first-curve prefix using rank on moved-name supports."""

import argparse
from collections import Counter
from itertools import product
import signal
from time import process_time

from protocol import P, RESULTS, positions, relabel, stencil, write_json
from aliases import extend
from audit import apply, exact_prefix_dependencies, first_repeat, interpolation_basis, legal_first_curve, prefix_witness
from family import ridge_coefficients, separated_coefficients
from independent_replay import direct_table
from partial_replay import candidate_from_basis, reduce_rows
from solver import CpuCap, hit_cap
from two_replay import dependent

CAP = 750


def words(cells):
    axes = tuple([(1, 0, 0)] + [(3 * c*c % P, 3 * c % P, 1) for c in range(P)])
    xd = tuple(tuple((a*x + b*x*x + c*x*x*x) % P for x, _ in cells) for a, b, c in axes)
    yd = tuple(tuple((a*y + b*y*y + c*y*y*y) % P for _, y in cells) for a, b, c in axes)
    for gain in range(1, P):
        y_adjusted = tuple(tuple(z * gain % P for z in col) for col in yd)
        for (i, xs), (j, ys) in product(enumerate(xd), enumerate(y_adjusted)):
            yield ('separated', i, j, gain), tuple((x + y) % P for x, y in zip(xs, ys))
    for c in range(P):
        for slope in range(1, P):
            yield ('ridge', slope, c), tuple(((x + slope * y + c)**3 - c**3) % P for x, y in cells)


def supports(ranked, threshold):
    # The upper bound on the contribution of the tail is monotone as weights decrease.
    cap = [0]
    for _, count in ranked:
        cap.append(cap[-1] + count)
    size = len(ranked)

    def visit(i, chosen, count, slots):
        for pos in range(i, size):
            if count + cap[min(size, pos + slots)] - cap[pos] < threshold:
                break
            value, repetitions = ranked[pos]
            after = count + repetitions
            current = chosen + (value,)
            if after >= threshold:
                yield current
            if slots > 1:
                yield from visit(pos + 1, current, after, slots - 1)

    return visit(0, (), 0, 4)


def names_in_null(word, names, constraints):
    columns = {name: [0] * 6 for name in names}
    for k, (i, support) in enumerate(constraints):
        columns[word[i]][k] += 1
        for j, v in support:
            columns[word[j]][k] -= v
    return {z: tuple(value % P for value in column) for z, column in columns.items()}


def alternate(word, support, columns):
    matrix = [tuple(row) + (0,) for row in zip(*(columns[z] for z in support))]
    basis, pivots, inconsistent = reduce_rows(matrix, len(support), P)
    assert not inconsistent and len(pivots) < len(support)
    free = [i for i in range(len(support)) if i not in pivots]
    for weights in product(range(1, P), repeat=len(free)):
        shifts = candidate_from_basis(basis, pivots, dict(zip(free, weights)), len(support), P)
        if all(shifts):
            actions = dict(zip(support, ((z + dx) % P for z, dx in zip(support, shifts))))
            yield tuple(actions.get(z, z) for z in word)


def verify_original(law, word, changed, coefficient, cells):
    if law[0] == 'ridge':
        _, slope, shift = law
        form = ridge_coefficients(1, slope, shift, -shift**3 % P, P)
    else:
        _, first, second, gain = law

        def axis(index, scale):
            if not index:
                return scale, 0, 0
            c = index - 1
            return 3 * scale * c**2 % P, 3 * scale * c % P, scale

        form = separated_coefficients(0, axis(first, 1), axis(second, gain))
    a, b = [direct_table(fitted, P) for fitted in (form, coefficient)]
    assert first_repeat(a) is None and first_repeat(b) is None and a != b
    _, swaps = extend(word, changed)
    shared = relabel(positions(a, cells), swaps[0])
    assert shared == relabel(positions(b, cells), swaps[1])
    return {'law': law, 'coefficients': [form, coefficient], 'faults': swaps, 'shared': shared}


def run(length):
    start = process_time()
    cells = stencil(P, (1,), range(1, length + 1))
    threshold = length - 6
    rank, constraints = exact_prefix_dependencies(cells, P)
    assert rank == 7 and len(constraints) == length - 7
    basis = interpolation_basis(tuple(range(1, 8)), P)
    totals = {law: Counter() for law in ('ridge', 'separated')}
    witness = None
    status = 'universal'
    last_shape = None
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        for i, (law, word) in enumerate(words(cells), 1):
            counts = totals[law[0]]
            frequencies = Counter(word)
            ranked = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
            if sum(n for _, n in ranked[:4]) < threshold:
                counts['frequency_bound'] += 1
            else:
                columns = names_in_null(word, frequencies, constraints)
                cache = {(): ()}
                qualified = 0
                for support in supports(ranked, threshold):
                    qualified += 1
                    if dependent(support, columns, cache) is not None:
                        continue
                    counts['singular_supports'] += 1
                    for changed in alternate(word, support, columns):
                        counts['kernel_vectors'] += 1
                        common = extend(word, changed)
                        if common is None:
                            continue
                        assert prefix_witness(constraints, changed, P) is None
                        counts['ambient_alternatives'] += 1
                        samples = tuple(t**3 * z % P for t, z in enumerate(changed[:7], 1))
                        first_curve = apply(basis, samples, P)
                        coeff = legal_first_curve(first_curve, changed)
                        if coeff is None:
                            continue
                        full = direct_table(coeff, P)
                        if first_repeat(full) is None and positions(full, cells) == changed:
                            witness = verify_original(law, word, changed, coeff, cells)
                            break
                    if witness is not None:
                        break
                counts['supports'] += qualified
                counts['shapes_with_supports'] += bool(qualified)
            counts['closed'] += 1
            last_shape = law
            if witness is not None:
                status = 'alias'
                break
            if i % 100_000 == 0:
                print(f'prefix replay {length}: {i} shapes in {process_time() - start:.1f} CPU s', flush=True)
    except CpuCap:
        status = 'capped'
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    if status == 'universal':
        assert totals['separated']['closed'] == 578592 and totals['ridge']['closed'] == 6806
    result = {'status': status, 'last': last_shape, 'counts': totals, 'witness': witness,
              'cpu_seconds': round(process_time() - start, 6)}
    filename = 'prefix_replay.json' if length == 12 else f'prefix_replay_{length}.json'
    digest = write_json(RESULTS / filename, result)
    print(f'{digest} {result}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('length', default=12, nargs='?', choices=(11, 12), type=int)
    run(parser.parse_args().length)
