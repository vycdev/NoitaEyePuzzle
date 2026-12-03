"""Certify and use a shorter one-error stencil for legal cubic Latin tables."""

from functools import lru_cache
from itertools import combinations
import json
from random import Random
from time import perf_counter

from family import ridge_coefficients, separated_coefficients
from fixed_queries import (apply_separated, prepare_separated, ridge_words, separated_legal, signature,
                           stencil_certificate)
from independent_replay import direct_table, symbolic_plant
from near_alternatives import planted_coefficients
from partial import two_completions
from screen import LEGAL, OUT, P, make_table


SEED = 20261243130


@lru_cache(maxsize=None)
def certify(points, independent=False):
    return stencil_certificate(points, independent)


def every_subset(points, width, independent=False):
    checked = 0
    for subset in combinations(points, width):
        checked += 1
        certificate = certify(subset, independent)
        if not certificate['valid']:
            return {'valid': False, 'checked': checked, 'failed_subset': subset, 'witness': certificate}
    return {'valid': True, 'checked': checked}


def build_deletion_index(points):
    for indices in combinations(range(len(points)), len(points) - 1):
        locations = tuple(points[j] for j in indices)
        separated = prepare_separated(locations)
        ridge = {}
        for b, c, word in ridge_words(locations):
            key = signature(word)
            assert key is not None and key not in ridge
            offset = next(i for i, out in enumerate(key) if out)
            inv = pow((word[offset] - word[0]) % P, -1, P)
            ridge[key] = (b, c, offset, word[0], inv)
        yield indices, separated, ridge


def decode(word, index):
    found = set()
    for indices, separated, ridge in index:
        observed = tuple(word[i] for i in indices)
        polynomial = apply_separated(separated, observed)
        if separated_legal(polynomial):
            found.add(separated_coefficients(polynomial[0], polynomial[1:4], polynomial[4:]))
        hit = ridge.get(signature(observed))
        if hit is not None:
            b, c, offset, first, inv = hit
            a = (observed[offset] - observed[0]) * inv % P
            d = (observed[0] - a * first) % P
            found.add(ridge_coefficients(a, b, c, d, P))
    assert len(found) <= 1
    return found


def independent_decode(word, points):
    cells = tuple((x, y, z) for (x, y), z in zip(points, word))
    result = set()
    for retained in combinations(cells, len(cells) - 1):
        result.update(two_completions(retained, P))
    return result


def audit_plants(rng, points):
    index = tuple(build_deletion_index(points))
    plants = []
    for law in (*LEGAL, 'linear_sum'):
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        plant = make_table(law, axes, None, P)
        assert symbolic_plant(law, axes, None, P) == plant
        truth = planted_coefficients(plant)
        independent_table = direct_table(truth, P)
        assert all(len(set(line)) == P for axis in (independent_table, zip(*independent_table)) for line in axis)
        word = [plant[x][y] for x, y in points]
        replay_word = [independent_table[x][y] for x, y in points]
        assert decode(word, index) == independent_decode(word, points) == {truth}
        checked = 0
        independent_cases = 1
        for i in range(len(points)):
            for delta in range(1, P):
                changed = word.copy()
                changed[i] = (changed[i] + delta) % P
                assert decode(changed, index) == {truth}
                detected = [(j, (z - corrected) % P) for j, (z, corrected) in enumerate(zip(changed, replay_word))
                            if z != corrected]
                assert detected == [(i, delta)]
                checked += 1
                if law == LEGAL[0] and delta in (1, P - 1):
                    assert independent_decode(changed, points) == {truth}
                    independent_cases += 1
        plants.append({'law': law, 'axes': axes, 'word': word, 'coefficients': truth,
                       'one_error_checks': checked, 'independent_exact_decodes': independent_cases})
    return plants


def main():
    start = perf_counter()
    rng = Random(SEED)
    attempts = []
    for _ in range(64):
        points = tuple(zip(rng.sample(range(P), 10), rng.sample(range(P), 10)))
        result = every_subset(points, 8)
        attempts.append({'points': points, 'result': result})
        if result['valid']:
            break
    certified = attempts[-1]['result']['valid']
    result = {'seed': SEED, 'qualified': certified, 'attempts': attempts}
    if certified:
        independent = every_subset(points, 8, True)
        assert independent == {'valid': True, 'checked': 45}
        nine_cell = [every_subset(subset, 7) for subset in combinations(points, 9)]
        for subset, check in zip(combinations(points, 9), nine_cell):
            if check['valid']:
                assert every_subset(subset, 7, True) == check
            elif not check['witness']['rank_below_seven']:
                checked = certify(check['failed_subset'], True)
                assert checked == check['witness']
        result.update({'independent': independent, 'nine_cell': nine_cell,
                       'plants': audit_plants(rng, points),
                       'lower_bound': 9, 'upper_bound': 9 if any(check['valid'] for check in nine_cell) else 10})
    result['seconds'] = perf_counter() - start
    (OUT / 'family_repair.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key not in ('attempts', 'nine_cell', 'plants')},
                     indent=2))


if __name__ == '__main__':
    main()
