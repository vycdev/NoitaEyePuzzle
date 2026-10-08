"""Synthetic checks of sparse discrepancies in fixed-base swap deck ciphers.

Only literal/generated permutations are used. No Eye data, language fixtures,
downloaded source modules, or solver answers are imported or executed.
"""
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/deck_discrepancy_v1'


def compose(a, b):
    return [a[b[i]] for i in range(len(a))]


def inverse(a):
    result = [0] * len(a)
    for i, value in enumerate(a):
        result[value] = i
    return result


def power(a, exponent):
    result = list(range(len(a)))
    for _ in range(exponent):
        result = compose(result, a)
    return result


def action(base, hold, selector):
    swap = list(range(len(base)))
    swap[hold], swap[selector] = swap[selector], swap[hold]
    return compose(swap, base)


def step(deck, base, hold, selector):
    # Literal selected-card swap, followed by a fixed pull permutation.
    moved = deck.copy()
    moved[hold], moved[selector] = moved[selector], moved[hold]
    after = [moved[base[i]] for i in range(len(base))]
    assert after[hold] == deck[selector] != deck[hold]
    return after


def discrepancy(left, right):
    return compose(right, inverse(left))


def support(perm):
    return {i for i, value in enumerate(perm) if i != value}


def controls(seed):
    cases = shared_checks = selector_checks = 0
    for n in range(3, 7):
        h = n - 1
        for raw in itertools.permutations(range(h)):
            base = list(raw) + [h]
            for p, q in itertools.permutations(range(h), 2):
                deck = list(reversed(range(n)))
                left, right = step(deck, base, h, p), step(deck, base, h, q)
                sigma = discrepancy(left, right)
                assert len(support(sigma)) == 3
                for t in range(9):
                    for chosen in range(h):
                        a, b = step(left, base, h, chosen), step(right, base, h, chosen)
                        assert discrepancy(a, b) == sigma
                        assert b[h] == sigma[a[h]]
                        selector_checks += 1
                    available = sum(left[x] == right[x] for x in range(h))
                    assert available >= max(0, h - 3)
                    chosen = (t + p) % h
                    left, right = step(left, base, h, chosen), step(right, base, h, chosen)
                    assert left != right
                    shared_checks += 1
                cases += 1
    rng = random.Random(seed)
    large_checks = 0
    for trial in range(64):
        n, h = 83, 82
        base = list(range(h)); rng.shuffle(base); base.append(h)
        book = rng.sample(range(h), 27)
        left = list(range(n)); rng.shuffle(left); right = left.copy()
        changes = 0
        for t in range(64):
            p = rng.choice(book)
            q = rng.choice([x for x in book if x != p]) if t % 9 == 0 else p
            before = discrepancy(left, right)
            left, right = step(left, base, h, p), step(right, base, h, q)
            changes += p != q
            sigma = discrepancy(left, right)
            assert len(support(sigma)) <= min(n, 3 * changes)
            if p == q:
                assert sigma == before
            allowed = sum(left[x] == right[x] for x in book)
            assert allowed >= max(0, len(book) - len(support(sigma)))
            large_checks += 1
    return {'exhaustive_small_branch_pairs': cases, 'shared_steps': shared_checks,
            'selector_children': selector_checks, 'large_generated_steps': large_checks}


def witness(seed):
    n, h = 83, 82
    base = list(range(1, 81)) + [0, 81, 82]
    book = list(range(26)) + [81]
    f81 = action(base, h, 81)
    star81 = list(range(n)); star81[h], star81[81] = star81[81], star81[h]
    assert power(f81, 81) == star81 and power(f81, 82) == base
    star0 = compose(action(base, h, 0), inverse(base))
    stars = [compose(compose(power(base, k), star0), inverse(power(base, k))) for k in range(81)]
    stars.append(star81)
    assert {tuple(sorted(support(x))) for x in stars} == {(i, h) for i in range(h)}
    assert all(x[x[i]] == i for x in stars for i in range(n))
    rng = random.Random(seed)
    initial = list(range(n)); rng.shuffle(initial)
    prefix = [rng.choice(book) for _ in range(24)]
    left = initial.copy(); common = []
    for p in prefix:
        left = step(left, base, h, p); common.append(left[h])
    right = left.copy()
    left, right = step(left, base, h, 0), step(right, base, h, 1)
    branch = [left[h], right[h]]
    assert branch[0] != branch[1]
    sigma = discrepancy(left, right)
    assert len(support(sigma)) == 3
    suffix, outputs, minima = [], [], []
    for t in range(128):
        matching = [p for p in book if left[p] == right[p]]
        minima.append(len(matching)); assert len(matching) >= 24
        # Deliberate constructive witness, not a random sample or fitted Eye text.
        rotated = book[t % len(book):] + book[:t % len(book)]
        p = next(p for p in rotated if p in matching)
        left, right = step(left, base, h, p), step(right, base, h, p)
        assert left[h] == right[h] and left != right
        assert discrepancy(left, right) == sigma
        suffix.append(p); outputs.append(left[h])
    for stream in [common + [x] + outputs for x in branch]:
        assert all(a != b for a, b in zip(stream, stream[1:]))
    return {'initial_deck': initial, 'base_pull_permutation': base, 'book': book,
            'hold': h, 'prefix_selectors': prefix, 'prefix_outputs': common,
            'branch_selectors': [0, 1], 'branch_outputs': branch,
            'common_suffix_selectors': suffix, 'common_suffix_outputs': outputs,
            'matching_suffix_length': len(outputs), 'discrepancy_moved_labels': sorted(support(sigma)),
            'minimum_matching_selectors': min(minima), 'full_states_equal_in_suffix': False,
            'group_generation': 'Powers of F81 recover B and swap(82,81); F0 B^-1 and conjugation by B recover every other star transposition, generating S83.',
            'verified_star_transpositions': len(stars),
            'uniform_common_suffix_probability_lower_bound': {'m': 27, 's': 3, 'L': 13,
                'exact_fraction': [24 ** 13, 27 ** 13], 'decimal': (24 / 27) ** 13}}


def run():
    protocol = json.loads((OUT / 'PROTOCOL.json').read_text(encoding='utf-8'))
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert source_hash == protocol['source_sha256']
    result = {'status': 'SYNTHETIC_DISCREPANCY_BOUND_AND_COUNTEREXAMPLE_PASS',
              'source_sha256': source_hash, 'controls': controls(protocol['control_seed']),
              'witness': witness(protocol['witness_seed']),
              'limits': protocol['limits']}
    with (OUT / 'RESULT.json').open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'controls': result['controls'],
                      'matching_suffix_length': result['witness']['matching_suffix_length'],
                      'uniform_lower_bound': result['witness']['uniform_common_suffix_probability_lower_bound']}, indent=2))


if __name__ == '__main__':
    run()
