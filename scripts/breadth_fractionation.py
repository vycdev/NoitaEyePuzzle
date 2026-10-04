"""Synthetic-only coordinate fractionation controls; this file opens no Eye data.

One fixed distinct base5 triple per plaintext character, shared across bodies.
Each body starts a fresh period; final short blocks use their actual length.
The prospective screen uses canonical trigram digit expansion, no phase scan,
periods1..136 and each body's forward/reversed complete digit stream. For the
fixed bodies of at most136 characters, larger periods are identical to136.
Support is invariant under a common digit bijection or permutation of recovered
codeword axes / encoding coordinate-row order. This does not cover arbitrary
per-ciphertrigram digit-position shuffles before deinterleaving. Small support is
a necessary condition, not decoded plaintext or proof that this model is used.
"""
from collections import Counter
import json
import hashlib
from pathlib import Path
import random

PERIODS = tuple(range(1, 137))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)


def expand(values):
    if any(type(v) is not int or not 0 <= v < 125 for v in values):
        raise ValueError('base5 triples required')
    return [digit for v in values for digit in (v // 25, (v // 5) % 5, v % 5)]


def deinterleave(digits, period):
    if period not in PERIODS or type(period) is not int:
        raise ValueError('fixed period1..136 required')
    if len(digits) % 3 or any(type(d) is not int or not 0 <= d < 5 for d in digits):
        raise ValueError('complete canonical base5 digit stream required')
    output = []
    for at in range(0, len(digits), 3 * period):
        block = digits[at:at + 3 * period]
        width = len(block) // 3
        output.extend(25 * block[j] + 5 * block[width + j] + block[2 * width + j]
                      for j in range(width))
    return output


def screen(bodies):
    if len(bodies) != 8 or any(not body for body in bodies):
        raise ValueError('eight nonempty digit bodies required')
    rows = []
    for direction in ('forward', 'reverse'):
        source = bodies if direction == 'forward' else [body[::-1] for body in bodies]
        for period in PERIODS:
            transformed = [deinterleave(body, period) for body in source]
            fit = set(v for body in transformed[:6] for v in body)
            held = set(v for body in transformed[6:] for v in body)
            rows.append({'period': period, 'direction': direction,
                         'fit_support': len(fit), 'holdout_support': len(held),
                         'full_support': len(fit | held)})
    return rows


def encode(values, period):
    # Independent encoder: flatten coordinate rows of each plaintext block.
    output = []
    for at in range(0, len(values), period):
        matrix = [[v // 25, (v // 5) % 5, v % 5] for v in values[at:at + period]]
        output.extend(cell[coordinate] for coordinate in range(3) for cell in matrix)
    return output


def passing(rows, cap):
    return [[r['period'], r['direction']] for r in rows if r['full_support'] <= cap]


def controls():
    roundtrips = 0
    for period in PERIODS:
        for length in range(1, 2 * period + 2):
            values = [(37 * i + 19) % 125 for i in range(length)]
            assert deinterleave(encode(values, period), period) == values
            assert deinterleave(expand(values), 1) == values
            roundtrips += 1
    fixtures = []
    for index, (period, size, direction) in enumerate(((2, 27, 'forward'),
            (5, 30, 'reverse'), (67, 27, 'forward'), (136, 30, 'reverse'))):
        key = random.Random(4000 + index).sample(range(125), size)
        rng = random.Random(5000 + index)
        plain = [[rng.randrange(size) for _ in range(length)] for length in LENGTHS]
        plain[0][:size] = list(range(size))  # Predetermined complete fit coverage.
        expected = [[key[c] for c in body] for body in plain]
        bodies = [encode(body, period) for body in expected]
        if direction == 'reverse':
            bodies = [body[::-1] for body in bodies]
        recovered = [deinterleave(body if direction == 'forward' else body[::-1], period)
                     for body in bodies]
        assert recovered == expected
        inverse = {value: char for char, value in enumerate(key)}
        assert [[inverse[v] for v in body] for body in recovered] == plain
        rows = screen(bodies)
        assert [period, direction] in passing(rows, size)
        null = [body[:] for body in bodies]
        shuffle = random.Random(6000 + index)
        for before, after in zip(bodies, null):
            shuffle.shuffle(after)
            assert Counter(before) == Counter(after)
        null_rows = screen(null)
        fixtures.append({'period': period, 'alphabet_size': size, 'direction': direction,
            'exact_codeword_and_known_key_plaintext_roundtrip': True,
            'positive_passing27': passing(rows, 27), 'positive_passing30': passing(rows, 30),
            'period_ambiguity': len(passing(rows, size)) != 1,
            'null_passing27': passing(null_rows, 27), 'null_passing30': passing(null_rows, 30),
            'null_minimum_support': min(r['full_support'] for r in null_rows)})
    return {'status': 'SYNTHETIC_CONTROLS_COMPLETED', 'Eye_data_used': False,
        'roundtrip_boundary_checks': roundtrips, 'fixed_periods': list(PERIODS),
        'directions': ['forward', 'reverse'], 'body_lengths': list(LENGTHS),
        'candidate_settings_per_screen': 272, 'fixed_planted_fixtures': fixtures,
        'scope': 'structural period/support recovery; unknown character key not recovered',
        'generator_matches_observed_Eye_83_support_or_no_adjacent_repeat': False,
        'nulls': 'perbody five-direction-count-preserving shuffles; no probability claim'}


if __name__ == '__main__':
    result = controls()
    source = Path(__file__).read_bytes()
    result['source'] = {'path': 'scratch/breadth_fractionation_v1/prototype.py',
        'sha256': hashlib.sha256(source).hexdigest(), 'size_bytes': len(source)}
    path = Path(__file__).with_name('synthetic_result.json')
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print(json.dumps(result, sort_keys=True))
