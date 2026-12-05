#!/usr/bin/env python3
"""Independently recompute the two nonzero screens' frozen null draws."""

from itertools import permutations, product
import argparse
from collections import defaultdict
import json
import random
import resource
import time

import free_starts
import phases
import replay
import screen
import slopes


def count_phases(bodies, lines):
    return sum(phases.direct_arm(bodies, lines[unit], unit, law)[0]['passes']
               for unit, law in product(screen.UNITS, screen.LAWS))


def syllable_coefficient_audit(bodies, lines):
    raw_windows = free_starts.complete_windows(bodies, 8, 'raw')
    join_names = ('on', 'myl', 'lyn')
    left_indices = tuple(lines[0].index(token) for token in join_names)
    middle_indices = tuple(lines[1].index(token) for token in join_names)
    right_indices = tuple(lines[2].index(token) for token in ('myl', 'lyn', 'hen'))
    left_refs, middle_refs, right_refs = (
        [(at, raw, raw[j] - raw[i], raw[k] - raw[i]) for at, raw in raw_windows]
        for i, j, k in (left_indices, middle_indices, right_indices)
    )
    source = lines[0] + lines[1] + lines[2]
    training = replay.signature(source[:16])
    entire = replay.signature(source)
    first_hen = source.index('hen')
    passes = 0
    for b in range(83):
        increments = tuple(b * j for j in range(8))
        shifts = tuple((b * (j - i), b * (k - i)) for i, j, k in
                       (left_indices, middle_indices, right_indices))
        second, third = defaultdict(list), defaultdict(list)
        for where, ranks, p, q in middle_refs:
            second[((p - shifts[1][0]) % 83, (q - shifts[1][1]) % 83)].append((where, ranks))
        for where, ranks, p, q in right_refs:
            third[((p - shifts[2][0]) % 83, (q - shifts[2][1]) % 83)].append((where, ranks))
        for left_at, left, p, q in left_refs:
            left_key = (p - shifts[0][0]) % 83, (q - shifts[0][1]) % 83
            for middle_at, middle in second.get(left_key, ()):
                if left_at >= middle_at:
                    continue
                left_on, middle_on = left_indices[0], middle_indices[0]
                aligned_left = tuple((value - step) % 83 for value, step in zip(left, increments))
                offset = middle[middle_on] - increments[middle_on] - aligned_left[left_on]
                aligned_middle = tuple((value - step - offset) % 83 for value, step in zip(middle, increments))
                chart = aligned_left + aligned_middle
                if replay.signature(chart) != training:
                    continue
                myl = aligned_left[left_indices[1]]
                lyn = aligned_left[left_indices[2]]
                key = (lyn - myl) % 83, (chart[first_hen] - myl) % 83
                for right_at, right in third.get(key, ()):
                    if middle_at >= right_at:
                        continue
                    money_on = right_indices[0]
                    offset = right[money_on] - increments[money_on] - myl
                    complete = chart + tuple((value - step - offset) % 83 for value, step in zip(right, increments))
                    passes += replay.signature(complete) == entire
    return passes


def letter_coefficient_audit(bodies, lines):
    windows = free_starts.complete_windows(bodies, 21, 'raw')
    possible = set(range(83))
    for line in lines:
        double = next(i for i, (a, b) in enumerate(zip(line, line[1:])) if a == b == 'l')
        shape = replay.signature(line)
        slopes_from_double = set()
        for _, ranks in windows:
            b = (ranks[double + 1] - ranks[double]) % 83
            if b in possible and replay.signature((value - b * j) % 83 for j, value in enumerate(ranks)) == shape:
                slopes_from_double.add(b)
        possible.intersection_update(slopes_from_double)
        if not possible:
            return 0
    return sum(phases.direct_arm(slopes.precorrect(bodies, b), lines, 'letter', 'raw')[0]['passes']
               for b in possible)


def count_slopes(bodies, lines):
    return syllable_coefficient_audit(bodies, lines['syllable']) + letter_coefficient_audit(bodies, lines['letter'])


def inverse_witnesses(physical, parts, identity, truth, mode):
    unique = set()
    count = 0
    decoded = []
    context_cells = 0
    correct_context_cells = 0
    for unit in screen.UNITS:
        lines = replay.word_lines(parts, identity, unit)
        if mode == 'slopes':
            witnesses = truth['eye'][unit][1]
        else:
            witnesses = [(b, row) for b, law in enumerate(screen.LAWS)
                         for row in truth['eye'][f'{unit}/{law}']['records']]
        for b, witness in witnesses:
            seen = []
            cipher_to_token, token_to_cipher = {}, {}
            for (panel, start), phase, line in zip(witness['starts'], witness['phases'], lines):
                values = []
                for j, token in enumerate(line):
                    _, digits, raw = physical[screen.NAMES[panel]][start + j]
                    offset = b * (start + j) + phase
                    corrected = (int(digits, 5) - offset) % 83
                    assert token_to_cipher.setdefault(token, corrected) == corrected
                    assert cipher_to_token.setdefault(corrected, token) == token
                    assert (token_to_cipher[token] + offset) % 83 == raw
                    values.append(raw)
                    seen.append((raw, offset))
                decoded.append(values)
            observed_plaintext = tuple(cipher_to_token[(raw - offset) % 83] for raw, offset in seen)
            assert observed_plaintext == lines[0] + lines[1] + lines[2]
            panel, ix = witness['starts'][2]
            start = ix + len(lines[2])
            phase = witness['phases'][2]
            tail = phases.context_source(unit)
            body = physical[screen.NAMES[panel]]
            digits_after = [digits for _, digits, _ in body[start:start + len(tail)]]
            if len(digits_after) < len(tail):
                assert witness['context'] == 'short' and not witness['context_forecasts']
            else:
                projected = tuple((int(digits, 5) - b * (start + j) - phase) % 83
                                  for j, digits in enumerate(digits_after))
                confirms = [[j, token, token_to_cipher[token], projected[j]] for j, token in enumerate(tail)
                            if token in token_to_cipher]
                assert confirms == witness['context_forecasts']
                correct = sum(want == got for _, _, want, got in confirms)
                if correct != len(confirms):
                    assert witness['context'] == 'forecast'
                context_cells += len(confirms)
                correct_context_cells += correct
            unique.add(unit)
            count += 1
    assert count == truth['eye_count']
    verse = [' '.join(''.join(word) for word in words) for words in parts]
    return {
        'physical_witnesses': count,
        'unit_representations_read': sorted(unique),
        'unique_literal_inverse': verse if count else [],
        'first_excerpts_ranks': decoded[:3],
        'context_forecasts_replayed': context_cells,
        'context_forecasts_correct': correct_context_cells,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('phases', 'slopes'))
    parser.add_argument('--witnesses-only', action='store_true')
    args = parser.parse_args()
    mode = args.mode
    resource.setrlimit(resource.RLIMIT_CPU, (720, 725))
    t0 = time.monotonic()
    truth = json.loads((screen.OUTPUT / (mode + '.json')).read_text(encoding='utf-8'))
    physical, _ = replay.physical()
    bodies = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    function = count_phases if mode == 'phases' else count_slopes
    physical_seed = 3362199 if mode == 'phases' else 3364199
    rng = random.Random(physical_seed)
    audit = {**inverse_witnesses(physical, parts, identity, truth, mode),
             'source_draws': 0, 'structure_draws': 0}
    output = screen.OUTPUT / (mode + '_null_replay.json')
    if args.witnesses_only:
        prior = json.loads(output.read_text(encoding='utf-8'))
        prior.update({key: value for key, value in audit.items() if not key.endswith('_draws')})
        output.write_text(json.dumps(prior, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(prior))
        return
    for key, packets in (
        ('source', ((bodies, orders) for orders in product(*(permutations(order) for order in identity)))),
        ('structure', ((free_starts.relabel(bodies, rng), identity) for _ in range(199))),
    ):
        expected = truth['source_null'] if key == 'source' else truth['physical_null'] if mode == 'phases' else truth['structure_null']
        for i, (packet, orders) in enumerate(packets, 1):
            source = {unit: replay.word_lines(parts, orders, unit) for unit in screen.UNITS}
            assert function(packet, source) == expected[i - 1], (mode, key, i)
            audit[key + '_draws'] = i
            if i % 20 == 0 or i == len(expected):
                audit['wall_seconds'] = time.monotonic() - t0
                output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
                print(f'{mode}: {key} {i}/{len(expected)}', flush=True)
    print(json.dumps(audit))


if __name__ == '__main__':
    main()
