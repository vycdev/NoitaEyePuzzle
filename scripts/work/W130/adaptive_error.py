"""Finite transcript screen for eight adaptive queries with one wrong output."""

from collections import Counter
from functools import lru_cache
from itertools import product
import json
from random import Random
from time import perf_counter

from adaptive import CROSS
from algebra import powers
from family import ridge_coefficients, separated_coefficients
from near_alternatives import planted_coefficients
from partial import shape_values, shapes
from screen import LEGAL, OUT, P, make_table


SEED = 20261273130
SIXTH_CELLS = tuple(product(range(3, P), repeat=2))[:256]


@lru_cache(maxsize=None)
def evaluation_vector(x, y, p):
    terms_x, terms_y = powers(x, p), powers(y, p)
    return tuple((4 * i + j, terms_x[i] * terms_y[j] % p) for i in range(4) for j in range(4 - i))


def value(form, x, y, p):
    return sum(form[index] * term for index, term in evaluation_vector(x, y, p)) % p


@lru_cache(maxsize=32_768)
def axis_options(points, p):
    if len({z for _, z in points}) != len(points):
        return ()
    (x, y), (x1, y1) = points[:2]
    result = []
    for i, (coeff, outputs) in enumerate(zip(shapes(p), shape_values(p))):
        gain = (y1 - y) * pow((outputs[x1] - outputs[x]) % p, -1, p) % p
        constant = (y - gain * outputs[x]) % p
        if all((gain * outputs[t] + constant) % p == z for t, z in points[2:]):
            result.append((tuple(gain * a % p for a in coeff), constant, None if i == 0 else i - 1, gain))
    return tuple(result)


@lru_cache(maxsize=None)
def cube_roots(p):
    return {pow(x, 3, p): x for x in range(p)}


def ridge_candidates(main_axis, other, reversed_axes, p):
    other_one, paired_output = next((t, z) for t, z in other if t)
    for _, constant, center, gain in main_axis:
        if center is None:
            continue
        offset = (constant - gain * center**3) % p
        b = (cube_roots(p)[(paired_output - offset) * pow(gain, -1, p) % p] - center) * pow(other_one, -1, p) % p
        if b and all((gain * (b * t + center)**3 + offset) % p == z for t, z in other):
            if reversed_axes:
                inverse = pow(b, -1, p)
                yield ridge_coefficients(gain * b**3 % p, inverse, center * inverse % p, offset, p)
            else:
                yield ridge_coefficients(gain, b, center, offset, p)


def candidates(prefix, p):
    possibilities = set()
    for omitted in range(-1, 5):
        for origin in range(p) if omitted == 0 else (prefix[0],):
            x_points = ((0, origin), *((i, prefix[i]) for i in (1, 2) if i != omitted))
            y_points = ((0, origin), *((i - 2, prefix[i]) for i in (3, 4) if i != omitted))
            x_options = axis_options(x_points, p)
            y_options = axis_options(y_points, p)
            for (x, d, _, _), (y, other_d, _, _) in product(x_options, y_options):
                assert d == other_d == origin
                possibilities.add(separated_coefficients(origin, x, y))
            if len(x_points) == 3:
                possibilities.update(ridge_candidates(x_options, y_points, False, p))
            else:
                assert len(y_points) == 3
                possibilities.update(ridge_candidates(y_options, x_points, True, p))
    scored = {form: sum(value(form, x, y, p) != out for (x, y), out in zip(CROSS, prefix)) for form in possibilities}
    assert all(score <= 1 for score in scored.values())
    return sorted(form for form, score in scored.items() if score == 0), sorted(form for form, score in scored.items() if score == 1)


def sixth_query(clean, used):
    for x, y in SIXTH_CELLS:
        clean_outputs = {value(form, x, y, P) for form in clean}
        if len(clean_outputs) != len(clean):
            continue
        counts = Counter(value(form, x, y, P) for form in used)
        if any(counts[z] + len(clean) - int(z in clean_outputs) > (19 if z in clean_outputs else 39)
               for z in range(P)):
            continue
        return (x, y)
    return None


def accept(clean, used, point, reply):
    good, downgraded = [], []
    for form in clean:
        (good if value(form, *point, P) == reply else downgraded).append(form)
    return good, downgraded + [form for form in used if value(form, *point, P) == reply]


def next_query(clean, used, history, depth):
    assert len(clean) <= 1
    for point in product(range(P), repeat=2):
        if point in history:
            continue
        replies = [value(form, *point, P) for form in used]
        sizes = Counter(replies)
        if depth == 7:
            if clean:
                reply = value(clean[0], *point, P)
                if sizes[reply] == 0 and max(sizes.values(), default=0) <= 6:
                    return point
            elif max(sizes.values(), default=0) <= 7:
                return point
        else:
            assert depth == 8 and not clean
            if len(sizes) == len(replies):
                return point
    raise AssertionError('no separating query despite the degree bound')


def replay(clean, used, sixth, truth, error_index, offset):
    history = list(CROSS)
    for step in (6, 7, 8):
        if len(clean) + len(used) == 1:
            break
        point = sixth if step == 6 else next_query(clean, used, history, step)
        history.append(point)
        x, y = point
        true_reply = sum(truth[4 * i + j] * x**i * y**j for i in range(4) for j in range(4)) % P
        reply = (true_reply + (offset if step == error_index else 0)) % P
        clean, used = accept(clean, used, point, reply)
        assert truth in clean or truth in used
    assert clean + used == [truth]
    return len(history)


def exhaustive_tiny():
    p = 11
    candidates_to_check = []
    for law in (*LEGAL, 'linear_sum'):
        chart = make_table(law, ((1, 0),) * 3, None, p)
        prefix = tuple(chart[x][y] for x, y in CROSS)
        candidates_to_check.extend([prefix, ((prefix[0] + 1) % p, *prefix[1:]), (*prefix[:4], (prefix[4] + 3) % p)])
    expected = [{} for _ in candidates_to_check]
    axis = [((a, 0, 0), a, 2 * a % p) for a in range(1, p)]
    for a, h in product(range(1, p), range(p)):
        axis.append(((3 * a * h * h % p, 3 * a * h % p, a), a * ((1 + h)**3 - h**3) % p,
                     a * ((2 + h)**3 - h**3) % p))

    def compare(observed, make_form):
        matched = []
        for i, prefix in enumerate(candidates_to_check):
            disagreements = sum(a != b for a, b in zip(observed, prefix))
            if disagreements <= 1:
                matched.append((i, disagreements))
        if matched:
            form = make_form()
            for i, disagreements in matched:
                expected[i][form] = disagreements

    for x, y, d in product(axis, axis, range(p)):
        observed = (d, (x[1] + d) % p, (x[2] + d) % p, (y[1] + d) % p, (y[2] + d) % p)
        compare(observed, lambda: separated_coefficients(d, x[0], y[0]))
    for a, b, c in product(range(1, p), range(1, p), range(p)):
        base = tuple(a * (x + b * y + c)**3 % p for x, y in CROSS)
        for d in range(p):
            observed = tuple((v + d) % p for v in base)
            compare(observed, lambda: ridge_coefficients(a, b, c, d, p))
    for prefix, truth in zip(candidates_to_check, expected):
        clean, used = candidates(prefix, p)
        assert {**dict.fromkeys(clean, 0), **dict.fromkeys(used, 1)} == truth
    return {'prefixes': len(candidates_to_check), 'tables': 170500, 'candidates': sum(map(len, expected))}


def main():
    start = perf_counter()
    tiny = exhaustive_tiny()
    rng = Random(SEED)
    records = []
    successes = 0
    paths = Counter()
    for group in range(24):
        law = (*LEGAL, 'linear_sum')[group // 6]
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        plant = make_table(law, axes, None, P)
        truth = planted_coefficients(plant)
        prefix = [plant[x][y] for x, y in CROSS]
        for i in range(-1, 5):
            received = prefix.copy()
            if i >= 0:
                received[i] = (received[i] + rng.randrange(1, P)) % P
            clean, used = candidates(tuple(received), P)
            assert truth in (clean if i == -1 else used)
            sixth = sixth_query(clean, used)
            if sixth is not None:
                successes += 1
                tests = [(0, 0)]
                if i == -1:
                    tests.extend(product((6, 7, 8), (1, P - 1)))
                for position, delta in tests:
                    paths[replay(clean, used, sixth, truth, position, delta)] += 1
            records.append({'group': group + 1, 'law': law, 'axes': axes, 'prefix': received,
                            'early_error_at': i, 'clean': len(clean), 'used': len(used), 'sixth': sixth})
    diagnostic = []
    for _ in range(32):
        prefix = tuple(rng.randrange(P) for _ in range(5))
        clean, used = candidates(prefix, P)
        sixth = sixth_query(clean, used) if clean or used else None
        diagnostic.append({'prefix': prefix, 'clean': len(clean), 'used': len(used), 'sixth': sixth})
    result = {'seconds': perf_counter() - start, 'seed': SEED, 'tiny': tiny, 'certified': successes,
              'paths_by_length': dict(paths), 'qualified': successes >= 140, 'records': records,
              'diagnostic': diagnostic}
    (OUT / 'adaptive_error.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key not in ('records', 'diagnostic')}, indent=2))


if __name__ == '__main__':
    main()
