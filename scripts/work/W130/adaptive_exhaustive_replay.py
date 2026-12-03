"""Independent parameter enumeration for the universal adaptive one-error result."""

from array import array
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from time import perf_counter

from adaptive_error import candidates, sixth_query
from family import ridge_coefficients, separated_coefficients
from screen import OUT, P


INVERSE = tuple(0 if i == 0 else pow(i, -1, P) for i in range(P))
LIMIT = 600


def canonical(word):
    origin = word[0]
    divisor = next((v - origin for v in reversed(word) if v != origin), 0)
    inv = INVERSE[divisor % P]
    if not inv:
        return None, origin, 0
    code = 0
    for symbol in word[1:]:
        code = code * P + (symbol - origin) * inv % P
    return code, origin, inv


def axis_parameters(t):
    for gain in range(1, P):
        yield (gain, 0, 0), (gain, 2 * gain % P, t * gain % P)
        for center in range(P):
            low, middle = 3 * gain * center**2 % P, 3 * gain * center % P
            yield (low, middle, gain), tuple((low * z + middle * z**2 + gain * z**3) % P for z in (1, 2, t))


def normal_forms(point):
    x, y = point
    outputs_y = tuple(axis_parameters(y))
    for x_form, (at_one, at_two, at_x) in axis_parameters(x):
        if at_one == 1:
            for y_form, (y_one, y_two, at_y) in outputs_y:
                yield ((0, 1, at_two, y_one, y_two), (at_x + at_y) % P, (x_form, y_form))
    for b in range(1, P):
        for c in range(P):
            gain = INVERSE[((1 + c)**3 - c**3) % P]
            offset = -gain * c**3 % P
            at_two, y_one, y_two, at_point = ((gain * t**3 + offset) % P
                                               for t in (2 + c, b + c, 2 * b + c, x + b * y + c))
            yield ((0, 1, at_two, y_one, y_two), at_point, (gain, b, c, offset))


def independent_histograms(point):
    exact = defaultdict(list)
    total = 0
    for prefix, reply, _ in normal_forms(point):
        exact[prefix].append(reply)
        total += 1
    assert total == 585398
    observed = [defaultdict(lambda: array('H', [0]) * P) for _ in range(5)]
    for prefix, outputs in exact.items():
        for i, index in enumerate(observed):
            code, base, gain = canonical(prefix[:i] + prefix[i + 1:])
            assert code is not None
            histogram = index[code]
            for out in outputs:
                histogram[(out - base) * gain % P] += 1
    projected = [{code: (max(histogram), histogram) for code, histogram in index.items()} for index in observed]
    return exact, projected


def certify(prefix, exact, projected):
    clean = exact.get(prefix, ())
    components = []
    upper = len(clean)
    for i, library in enumerate(projected):
        code, base, gain = canonical(prefix[:i] + prefix[i + 1:])
        if code in library:
            highest, histogram = library[code]
            upper += highest
            components.append((base, gain, histogram))
    if not components:
        assert not clean
        return 0
    if len(set(clean)) != len(clean):
        return -1
    if upper > 39:
        replies = range(P)
    else:
        replies = clean
    for z in replies:
        used = len(clean) + sum(histogram[(z - base) * gain % P] for base, gain, histogram in components)
        if z in clean:
            used -= 6
            bound = 19
        else:
            bound = 39
        if used > bound:
            return -1
    return 1


def direct_residuals(prefixes):
    results = [dict() for _ in prefixes]
    projections = [[canonical(prefix[:i] + prefix[i + 1:]) for i in range(5)] for prefix in prefixes]
    for cross, _, recipe in normal_forms((3, 3)):
        signatures = [canonical(cross[:i] + cross[i + 1:]) for i in range(5)]
        for i, target in enumerate(projections):
            for (head, origin, gain), (wanted, out_origin, out_gain) in zip(signatures, target):
                if head != wanted:
                    continue
                multiplier = gain * INVERSE[out_gain] % P
                shift = (out_origin - origin * multiplier) % P
                score = sum((multiplier * a + shift) % P != b for a, b in zip(cross, prefixes[i]))
                assert score <= 1
                if len(recipe) == 2:
                    form = separated_coefficients(0, *recipe)
                else:
                    form = ridge_coefficients(*recipe, P)
                transformed = tuple((multiplier * v + (shift if j == 0 else 0)) % P for j, v in enumerate(form))
                results[i][transformed] = score
    return results


def main():
    start = perf_counter()
    prior = json.loads((OUT / 'adaptive_exhaustive.json').read_text(encoding='utf-8'))
    prefixes = [(0, 0, 0, 0, 0)]
    prefixes.extend((0, 1, a, b, c) for a, b, c in product(range(P), repeat=3))
    prefixes.extend((0, 0, 1, b, c) for b, c in product(range(P), repeat=2))
    prefixes.extend((0, 0, 0, 1, c) for c in range(P))
    prefixes.append((0, 0, 0, 0, 1))
    audit = []
    digest = sha256()
    cap = False
    checked_residuals = []
    for item in prior['bulk']:
        if perf_counter() - start >= LIMIT:
            cap = True
            break
        point = tuple(item['cell'])
        exact, projected = independent_histograms(point)
        residual = []
        totals = Counter()
        for i, prefix in enumerate(prefixes):
            if i % 1024 == 0 and perf_counter() - start >= LIMIT:
                cap = True
                break
            result = certify(prefix, exact, projected)
            totals[result] += 1
            if result == -1:
                residual.append(prefix)
            else:
                digest.update(bytes((*prefix, *(point if result else (0, 0)))))
        if cap:
            break
        checked = {'cell': list(point), 'certified': totals[1], 'impossible': totals[0], 'remaining': len(residual)}
        assert checked == item
        audit.append(checked)
        prefixes = residual
    if not cap and prefixes:
        for prefix, forms in zip(prefixes, direct_residuals(prefixes)):
            clean = sorted(form for form, error in forms.items() if not error)
            used = sorted(form for form, error in forms.items() if error)
            assert (clean, used) == candidates(prefix, P)
            query = sixth_query(clean, used)
            assert query is not None
            checked_residuals.append({'prefix': prefix, 'query': query, 'clean': len(clean), 'used': len(used)})
            digest.update(bytes((*prefix, *query)))
    if not cap:
        assert digest.hexdigest() == prior['digest_sha256']
    result = {'seconds': perf_counter() - start, 'audit': audit, 'capped': cap,
              'fully_reconciled': not cap, 'residuals': checked_residuals, 'digest_sha256': digest.hexdigest()}
    (OUT / 'adaptive_exhaustive_replay.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
