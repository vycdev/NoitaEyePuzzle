"""A scoped 11-cell counterexample search by differences of separated tables."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
import signal
from time import process_time

from protocol import P, RESULTS, charts, positions, relabel, stencil, write_json
from aliases import axis_polynomials, causes, extend, product_at
from audit import first_repeat
from family import separated_coefficients
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_dose

N = 11
CELLS = stencil(P, (1,), range(1, N + 1))
CAP = 180


def main():
    start = process_time()
    xs, ys = zip(*CELLS)
    x_inv = [pow(t, -3, P) for t in xs]
    forms = axis_polynomials()
    x_words = {axis: tuple(word[x] for x in xs) for axis, word in forms.items()}
    y_words = {axis: tuple(word[y] for y in ys) for axis, word in forms.items()}

    @lru_cache(maxsize=8192)
    def axes(diff):
        allowed = []
        a, b, d = diff
        for old in forms:
            new = ((old[0] + a) % P, (old[1] + b) % P, (old[2] + d) % P)
            if new in forms:
                allowed.append((old, new))
        return allowed

    def search():
        for size in (5, 6):
            tally = results[size]
            for support in combinations(range(N), size):
                agree = tuple(t for i, t in enumerate(xs) if i not in support)
                roots = (None,) if size == 5 else (None, *(t for t in range(P) if t - 1 not in support))
                for root in roots:
                    tally['started'] += 1
                    polynomial = product_at(agree if root is None else (*agree, root))
                    difference = tuple(inv * sum(a * t**i for i, a in enumerate(polynomial)) % P
                                       for t, inv in zip(xs, x_inv))
                    if not causes(difference[index] for index in support):
                        tally['ruled_out_by_discrepancies'] += 1
                    else:
                        polynomial.extend([0] * (7 - len(polynomial)))
                        for first_x, second_x in axes(tuple(polynomial[4:])):
                            for first_y, second_y in axes(tuple(polynomial[2::-1])):
                                tally['axis_pairs'] += 1
                                first_word = tuple((a + b) % P for a, b in zip(x_words[first_x], y_words[first_y]))
                                second_word = tuple((a + b) % P for a, b in zip(first_word, difference))
                                actual = extend(first_word, second_word)
                                if actual is not None:
                                    _, faults = actual
                                    first = separated_coefficients(0, first_x, first_y)
                                    second = separated_coefficients(polynomial[3], second_x, second_y)
                                    return verify(size, (first, second), faults)
                    tally['closed'] += 1
        return None

    results = {5: Counter(), 6: Counter()}
    stop = False
    witness = None
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        witness = search()
    except CpuCap:
        stop = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    if not stop and witness is None:
        assert results[5]['closed'] == 462 and results[6]['closed'] == 36036
    record = {'capped': stop, 'witness': witness, 'scopes': results,
              'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'prefix_witness_11.json', record)
    print(f'{digest} {record}')


def verify(distance, forms, faults):
    fitted = []
    normalized = []
    for coefficients, swap in zip(forms, faults):
        table = direct_table(coefficients, P)
        assert first_repeat(table) is None
        normalized.append(positions(table, CELLS))
        fitted.append(relabel(normalized[-1], swap))
    assert fitted[0] == fitted[1] and sum(a != b for a, b in zip(*normalized)) == distance
    outcome = solve_dose(Stencil(CELLS, P), fitted[0], ())
    expected = {entry['coefficients']: [charts(P)[i] for i, _ in entry['chart_forecasts']]
                for entry in outcome['survivors']}
    assert all(fault in expected[coeff] for coeff, fault in zip(forms, faults))
    return {'distance': distance, 'coefficients': forms, 'faults': faults, 'shared': fitted[0],
            'surviving_tables': len(expected)}


if __name__ == '__main__':
    main()
