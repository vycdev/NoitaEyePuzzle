"""Exact search for nearby separated Latin tables with a chart ambiguity."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
import signal
from time import process_time

from protocol import BULK, DOSES, FIT, HELD, P, RESULTS, charts, positions, relabel, write_json
from audit import audit_case, exact_prefix_dependencies, first_repeat
from family import separated_coefficients
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_dose

POINTS = tuple(range(1, 10))
CAP = 600


def product_at(roots):
    coefficients = [1]
    for root in roots:
        coefficients = [(a - root * b) % P for a, b in zip([0, *coefficients], [*coefficients, 0])]
    return coefficients


def differences():
    for changes in (3, 4):
        for support in combinations(range(9), changes):
            agreement = [t for i, t in enumerate(POINTS) if i not in support]
            for root in (None,) if changes == 3 else (None, *(t for t in range(P) if t - 1 not in support)):
                yield support, root, product_at(agreement if root is None else [*agreement, root])


def causes(deltas):
    """Necessary condition on distinct nonzero steps of a two-swap permutation."""
    possible = set(deltas)
    if len(possible) <= 2:
        return True
    pairs = sum((-v) % P in possible for v in possible)
    if len(possible) == 3:
        return pairs == 2 or sum(possible) % P == 0
    return pairs == 4


def axis_polynomials():
    axis = {}
    for gain in range(1, P):
        axis[gain, 0, 0] = tuple(gain * t % P for t in range(P))
        for shift in range(P):
            axis[3 * gain * shift**2 % P, 3 * gain * shift % P, gain] = tuple(
                gain * ((t + shift)**3 - shift**3) % P for t in range(P))
    assert len(axis) == (P - 1) * (P + 1)
    return axis


def extend(left, right):
    """Return one minimal full permutation extending the observed mapping."""
    pairs = {}
    inverse = {}
    for a, b in zip(left, right):
        if pairs.setdefault(a, b) != b or inverse.setdefault(b, a) != a:
            return None
    changed = {a: b for a, b in pairs.items() if a != b}
    target_set = set(changed.values())
    closed = changed.copy()
    for start in changed.keys() - target_set:
        end = changed[start]
        while end in changed:
            end = changed[end]
        closed[end] = start
    cycles = []
    remaining = set(closed)
    while remaining:
        start = min(remaining)
        parts = [start]
        remaining.remove(start)
        nxt = closed[start]
        while nxt != start:
            remaining.remove(nxt)
            parts.append(nxt)
            nxt = closed[nxt]
        cycles.append(tuple(parts))
    swaps = [tuple(sorted((cycle[0], end))) for cycle in cycles for end in cycle[1:]]
    if len(swaps) > 2:
        return None
    # Involutions are applied in this order to the first normalized word.
    if len(swaps) == 1:
        swaps.append(())
    assert relabel(relabel(left, swaps[0]), swaps[1]) == tuple(right)
    return tuple(map(len, cycles)), tuple(swaps)


def scan():
    forms = axis_polynomials()
    xs = tuple(t for t, _ in FIT[:9])
    ys = tuple(y for _, y in FIT[:9])
    x_words = {axis: tuple(word[x] for x in xs) for axis, word in forms.items()}
    y_words = {axis: tuple(word[y] for y in ys) for axis, word in forms.items()}

    @lru_cache(maxsize=16384)
    def completions(diff):
        matches = []
        for old in forms:
            new = ((old[0] + diff[0]) % P, (old[1] + diff[1]) % P, (old[2] + diff[2]) % P)
            if new in forms:
                matches.append((old, new))
        return matches

    totals = {3: Counter(), 4: Counter()}
    examples = {}
    successful = []
    capped = False
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        for support, root, polynomial in differences():
            report = totals[len(support)]
            report['started'] += 1
            delta = tuple(sum(value * t**i for i, value in enumerate(polynomial)) * pow(t, -3, P) % P
                          for t in POINTS)
            assert tuple(i for i, value in enumerate(delta) if value) == support
            if not causes(delta[i] for i in support):
                report['ruled_out_by_discrepancies'] += 1
                report['closed'] += 1
                continue
            polynomial += [0] * (7 - len(polynomial))
            x_axis = completions(tuple(polynomial[4:]))
            y_axis = completions(tuple(polynomial[2::-1]))
            report['axis_pairs'] += len(x_axis) * len(y_axis)
            for x1, x2 in x_axis:
                for y1, y2 in y_axis:
                    left = tuple((a + b) % P for a, b in zip(x_words[x1], y_words[y1]))
                    right = tuple((a + d) % P for a, d in zip(left, delta))
                    got = extend(left, right)
                    if got is None:
                        continue
                    cycle_sizes, swaps = got
                    kind = '-'.join(map(str, cycle_sizes))
                    report[f'cycle_{kind}'] += 1
                    first = separated_coefficients(0, x1, y1)
                    second = separated_coefficients(polynomial[3], x2, y2)
                    successful.append((first, second, swaps))
                    examples.setdefault((len(support), kind), (support, root, first, second, swaps))
            report['closed'] += 1
    except CpuCap:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)
    if not capped:
        assert [totals[n]['closed'] for n in (3, 4)] == [84, 10080]
    return capped, totals, examples, successful


def literal_value(coefficients, x, y):
    return sum(a * x**i * y**j for (i, j), a in
               zip(((i, j) for i in range(4) for j in range(4)), coefficients)) % P


def exact_pairs(successful):
    distinct = set()
    for first, second, swaps in successful:
        assert (first, second) not in distinct
        distinct.add((first, second))
        left = [literal_value(first, x, y) for x, y in FIT[:9]]
        right = [literal_value(second, x, y) for x, y in FIT[:9]]
        assert relabel(left, swaps[0]) == relabel(right, swaps[1])
        assert all(len({sum(a * x**i for i, a in enumerate(axis)) % P for x in range(P)}) == P
                   for table in (first, second) for axis in (table[:4], table[::4]))


def verify_example(example):
    supports, root, first, second, faults = example
    plants = [direct_table(coefficients, P) for coefficients in (first, second)]
    assert all(first_repeat(table) is None for table in plants)
    assert plants[0] != plants[1]
    words = [relabel(positions(table, FIT), fault) for table, fault in zip(plants, faults)]
    assert words[0][:9] == words[1][:9]
    assert tuple(i for i, (x, y) in enumerate(FIT[:9]) if plants[0][x][y] != plants[1][x][y]) == supports
    output = {'support_indices': supports, 'extra_root': root, 'forms': (first, second), 'faults': faults,
              'shared_first_word': words[0][:9], 'results': []}
    for table_i, (plant, word) in enumerate(zip(plants, words)):
        record = {'world': table_i, 'doses': {}}
        expected = tuple(tuple(row) for row in plant)
        for dose in DOSES:
            cells = FIT[:9 * dose]
            sample = word[:len(cells)]
            outcome = solve_dose(Stencil(cells, P), sample, HELD)
            # Convert tuple-valued certificates to the on-disk main-seal representation.
            import json
            audit_case({'labels': word}, dose, json.loads(json.dumps(outcome)), exact_prefix_dependencies(cells, P))
            fitted = outcome['survivors']
            assert any(r['table'] == expected for r in fitted)
            if dose == 1:
                assert all(any(r['table'] == tuple(tuple(row) for row in candidate) for r in fitted)
                           for candidate in plants)
            record['doses'][dose] = {'tables': len(fitted), 'charts': outcome['outcomes']['accepted'],
                                     'first_coefficients': [r['coefficients'] for r in fitted]}
        record['holds'] = relabel(positions(plant, HELD), faults[table_i])
        output['results'].append(record)
    extras = (HELD[0], FIT[9], FIT[18], FIT[27])
    output['extra_cells'] = [(cell, *(relabel((plant[cell[0]][cell[1]],), fault)[0]
                                     for plant, fault in zip(plants, faults))) for cell in extras]
    return output


def main():
    start = process_time()
    capped, totals, examples, successful = scan()
    checked = process_time()
    sealed = write_json(BULK / 'aliases_all.json', successful)
    exact_pairs(successful)
    verified = {f'{n}-{kind}': verify_example(example) for (n, kind), example in examples.items()}
    receipt = {'capped': capped, 'scope': totals, 'pairs_verified': len(successful), 'pair_seal': sealed,
               'examples': verified, 'scan_cpu_seconds': round(checked - start, 6),
               'replay_cpu_seconds': round(process_time() - checked, 6)}
    digest = write_json(RESULTS / 'aliases.json', receipt)
    print(f'aliases {digest}  {len(successful)} pair(s)  {list(verified)}  capped={capped}')
    print(totals)


if __name__ == '__main__':
    main()
