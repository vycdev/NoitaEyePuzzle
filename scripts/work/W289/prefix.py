"""Worst-case contiguous prefixes of the first hyperbola under chart swaps."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from random import Random
import signal
from time import process_time

from protocol import P, RESULTS, positions, relabel, stencil, write_json
from exhaustive import LAYOUTS, PERM_COUNT, normalized_shapes, plant_coefficients, possible_endpoints, syndrome_columns
from aliases import extend
from audit import apply, exact_prefix_dependencies, first_repeat, interpolation_basis, legal_first_curve, prefix_witness
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_word

CPU_TOTAL = 1200
CPU_PREFIX = 600
SEED = 20261209289


@lru_cache(maxsize=None)
def coverage_patterns(group_sizes, threshold):
    """Pattern in which each element selects counts from one frequency class."""
    patterns = []
    for width in range(1, 5):
        allowed = [(count, size) for count, size in group_sizes if count]
        for choice in product(*(range(min(width, size) + 1) for _, size in allowed)):
            if sum(choice) == width and sum(count * k for (count, _), k in zip(allowed, choice)) >= threshold:
                patterns.append(choice)
    return patterns


def visible_supports(counts, n):
    layers = {}
    for z, count in sorted(counts.items()):
        layers.setdefault(count, []).append(z)
    frequencies = sorted(layers)
    pattern = tuple((degree, len(layers[degree])) for degree in frequencies)
    for choice in coverage_patterns(pattern, n - 6):
        lists = [tuple(combinations(layers[frequency], k)) for frequency, k in zip(frequencies, choice) if k]
        for chunks in product(*lists):
            yield tuple(sorted(z for chunk in chunks for z in chunk))


def verify_supports(counts, threshold, proposed):
    literal = {local for width in range(1, 5) for local in combinations(sorted(counts), width)
               if sum(counts[output] for output in local) >= threshold}
    assert sorted(proposed) == sorted(literal)


def alternate_words(word, supports, plan):
    observed = set(word)
    other_names = set(range(P)) - observed
    columns = syndrome_columns(plan.checks, word, observed)
    for support in supports:
        for layout in LAYOUTS[len(support)]:
            for unseen in possible_endpoints(layout, support, columns, other_names):
                values = support + unseen
                substitution = dict(zip(support, (values[k] for k in layout)))
                yield tuple(substitution.get(z, z) for z in word)


def check_length(n, budget):
    start = process_time()
    cells = stencil(P, (1,), range(1, n + 1))
    unused = stencil(P, (1,), range(n + 1, n + 4))
    stencil_plan = Stencil(cells, P)
    rank, dependencies = exact_prefix_dependencies(cells, P)
    assert rank == stencil_plan.rank == 7
    samples = set(Random(SEED + n).sample(range(PERM_COUNT), 128))
    shapes = normalized_shapes(cells)
    interpolation = interpolation_basis(tuple(range(1, 8)), P)
    counts = Counter()
    witness = None
    status = 'universal'
    last_closed = None
    signal.setitimer(signal.ITIMER_PROF, budget)
    try:
        for i, (law, word) in enumerate(shapes):
            frequencies = Counter(word)
            if sum(sorted(frequencies.values())[-4:]) < n - 6:
                counts['frequency_bound'] += 1
                supports = []
            else:
                supports = list(visible_supports(frequencies, n))
                counts['supports'] += len(supports)
                counts['shapes_with_supports'] += bool(supports)
            if i in samples:
                verify_supports(frequencies, n - 6, supports)
                counts['literal_support_checks'] += 1
            ambient = set(alternate_words(word, supports, stencil_plan)) if supports else set()
            counts['ambient_alternatives'] += len(ambient)
            for projected in sorted(ambient):
                assert prefix_witness(dependencies, projected, P) is None
                assert extend(word, projected) is not None
                values = tuple(t**3 * z % P for t, z in enumerate(projected[:7], 1))
                restriction = apply(interpolation, values, P)
                formed = legal_first_curve(restriction, projected)
                if formed is not None:
                    table = direct_table(formed, P)
                    if first_repeat(table) is not None or positions(table, cells) != projected:
                        formed = None
                outcome, data = solve_word(stencil_plan, projected, {})
                assert formed == (data if outcome == 'accepted' else None)
                if formed is not None:
                    break
            else:
                formed = None
            if formed is not None:
                verify_supports(frequencies, n - 6, supports)
                first = plant_coefficients(law)
                true_one, true_two = (direct_table(form, P) for form in (first, formed))
                assert first != formed and first_repeat(true_one) is None and first_repeat(true_two) is None
                assert positions(true_one, cells) == word and positions(true_two, cells) == projected
                cycles, faults = extend(word, projected)
                reported = relabel(word, faults[0])
                assert reported == relabel(projected, faults[1])
                witness = {'law': law, 'forms': (first, formed), 'cycles': cycles, 'faults': faults,
                           'reported': reported, 'next_three': [relabel(positions(table, unused), fault)
                                                                for table, fault in zip((true_one, true_two), faults)]}
                status = 'alias'
                counts['closed'] += 1
                last_closed = law
                break
            counts['closed'] += 1
            last_closed = law
            if (i + 1) % 100_000 == 0:
                print(f'prefix {n}: {i+1} shapes closed in {process_time() - start:.2f} CPU s', flush=True)
    except CpuCap:
        status = 'capped'
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    if status == 'universal':
        assert counts['closed'] == PERM_COUNT and counts['literal_support_checks'] == 128
    return {'prefix': n, 'status': status, 'last_closed': last_closed, 'counts': counts,
            'example': witness, 'cpu_seconds': round(process_time() - start, 6), 'budget': budget}


def main():
    start = process_time()
    samples = []
    tested = {}
    original = signal.signal(signal.SIGPROF, hit_cap)
    lower, upper = 9, 31

    def go(n):
        remaining = CPU_TOTAL - (process_time() - start)
        if remaining <= 0:
            return 'capped'
        report = check_length(n, min(remaining, CPU_PREFIX))
        samples.append(report)
        tested[n] = report['status']
        print(f'prefix {n} {report["status"]} after {report["counts"]["closed"]} shapes', flush=True)
        return report['status']

    try:
        status = go(12)
        if status == 'universal':
            upper = 12
            status = go(11)
            if status == 'alias':
                lower = 11
            if status == 'universal':
                upper = 11
                status = go(10)
                if status == 'alias':
                    lower = 10
                if status == 'universal':
                    upper = 10
        elif status == 'alias':
            lower = 12
            middle = 14
            while middle < upper and middle > lower:
                status = go(middle)
                if status == 'capped':
                    break
                if status == 'alias':
                    lower = middle
                    if middle == 14:
                        middle = 18
                        continue
                    if middle == 18 and upper == 31:
                        break
                else:
                    upper = middle
                if upper - lower <= 1:
                    break
                middle = (upper + lower) // 2
    finally:
        signal.signal(signal.SIGPROF, original)
    result = {'highest_ambiguous': lower, 'lowest_proved': upper, 'tested': tested,
              'stages': samples, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'prefix.json', result)
    print(f'{digest} {result}', flush=True)


if __name__ == '__main__':
    main()
