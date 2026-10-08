"""Exact inventory bounds for raw affine first differences over a prime field.

This is a family-property calculation, not an unknown plaintext/key solver.
The prior state need not belong to the post-output text alphabet.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/coordinate_order_eye_v1/REPRESENTATION.json'
INPUT_SHA = '45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3'
PROTOCOL = ROOT / 'results/affine_difference_inventory_v1/PROTOCOL.json'
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4']
FIELD = 101


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def residues(cipher, offset, prime):
    total = 0
    out = []
    for value in cipher:
        total = (total + value - offset) % prime
        out.append(total)
    return out


def inventory_table(cipher, prime):
    return [len(set(residues(cipher, b, prime))) for b in range(prime)]


def encode(states, initial, scale, offset, prime):
    out = []
    previous = initial
    for state in states:
        out.append((scale * (state - previous) + offset) % prime)
        previous = state
    return tuple(out)


def small_oracle(prime, max_length):
    """Enumerate forward state words and keys, independently of integration."""
    words_checked = encodings = 0
    for length in range(1, max_length + 1):
        best = {}
        for states in itertools.product(range(prime), repeat=length):
            used = len(set(states))
            for initial in range(prime):
                for scale in range(1, prime):
                    for offset in range(prime):
                        cipher = encode(states, initial, scale, offset, prime)
                        best[cipher] = min(used, best.get(cipher, prime + 1))
                        encodings += 1
        assert len(best) == prime ** length
        for cipher, exact in best.items():
            assert min(inventory_table(cipher, prime)) == exact
            words_checked += 1
    return {'field': prime, 'max_length': max_length,
            'all_cipher_words_compared': words_checked,
            'forward_encodings_enumerated': encodings}


def controls():
    oracles = [small_oracle(3, 5), small_oracle(5, 4)]
    assert min(inventory_table([0, 1, 0], 3)) == 2
    assert inventory_table([2], 5) == [1] * 5
    assert min(inventory_table([4] * 12, 5)) == 1
    rng = random.Random(2026100803)
    plants = 32
    checked_states = 0
    for case in range(plants):
        size = 1 + case * 3 % 83
        codebook = rng.sample(range(FIELD), size)
        initial = next(x for x in range(FIELD) if x not in codebook)
        states = codebook + [rng.choice(codebook) for _ in range(140 - size)]
        rng.shuffle(states)
        scale, offset = rng.randrange(1, FIELD), rng.randrange(FIELD)
        cipher = encode(states, initial, scale, offset, FIELD)
        values = residues(cipher, offset, FIELD)
        assert values == [(scale * (x - initial)) % FIELD for x in states]
        assert len(set(values)) == size
        assert min(inventory_table(cipher, FIELD)) <= size
        # The converse construction is valid for EVERY offset, not just true b.
        for b in range(FIELD):
            recovered_states = residues(cipher, b, FIELD)
            assert encode(recovered_states, 0, 1, b, FIELD) == cipher
        shift = rng.randrange(FIELD)
        assert encode([(x + shift) % FIELD for x in states],
                      (initial + shift) % FIELD, scale, offset, FIELD) == cipher
        checked_states += len(states)
    return {'exhaustive_forward_oracles': oracles, 'field101_plants': plants,
            'plant_states_checked': checked_states,
            'all101_offset_converse_replays_per_plant': True,
            'one_state_ties_first_event_external_seed_and_translation_checked': True,
            'one_state_negative_control_minimum': 2,
            'scope': 'Property controls with visible generated states; not blind unknown-key recovery.'}


def extract_bodies(value, path='$'):
    found = []
    if isinstance(value, list) and 95 <= len(value) <= 140 and all(type(x) is int for x in value):
        found.append((path, value))
    elif isinstance(value, dict):
        for key, item in value.items():
            found.extend(extract_bodies(item, path + '.' + key))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            found.extend(extract_bodies(item, f'{path}[{i}]'))
    return found


def run():
    protocol = json.loads(PROTOCOL.read_text(encoding='utf-8'))
    assert protocol['source_sha256'] == digest(Path(__file__)), 'frozen source mismatch'
    assert protocol['input']['sha256'] == INPUT_SHA
    checked = controls()  # No actual packet access unless all controls pass.
    assert digest(INPUT) == INPUT_SHA, 'input mismatch'
    found = extract_bodies(json.loads(INPUT.read_text(encoding='utf-8')))
    assert [len(row) for _, row in found] == LENGTHS, 'unexpected packet shape'
    assert all(0 <= x < 83 for _, row in found for x in row)
    rows = []
    supports = []
    for name, (path, body) in zip(NAMES, found):
        sets = [set(residues(body, b, FIELD)) for b in range(FIELD)]
        counts = [len(s) for s in sets]
        minimum = min(counts)
        rows.append({'message': name, 'packet_path': path, 'length': len(body),
                     'counts_by_offset_0_through100': counts,
                     'exact_independent_body_minimum': minimum,
                     'minimizing_offsets': [b for b, k in enumerate(counts) if k == minimum],
                     'unbiased_raw_difference_count': counts[0]})
        supports.append(sets)
    independent = max(r['exact_independent_body_minimum'] for r in rows)
    common_offset_counts = [max(len(s[b]) for s in supports) for b in range(FIELD)]
    common_reset_counts = [len(set().union(*(s[b] for s in supports))) for b in range(FIELD)]
    return {
        'status': 'EXACT_INVENTORY_CENSUS_NOT_A_DECODER',
        'source_sha256': digest(Path(__file__)), 'protocol_sha256': digest(PROTOCOL),
        'input_sha256': INPUT_SHA,
        'input_scope': 'Exactly eight full marker-omitted bodies, no further cropping; previously reused data, not held out. No ninth raw body.',
        'controls': checked, 'field': FIELD, 'rows': rows,
        'independent_offsets_minimum_inventory': independent,
        'common_offset_bodywise_count_by_offset': common_offset_counts,
        'common_offset_bodywise_lower_bound': min(common_offset_counts),
        'common_scale_offset_and_reset_union_by_offset': common_reset_counts,
        'common_scale_offset_and_reset_exact_minimum': min(common_reset_counts),
        'raw_difference_common_reset_inventory': common_reset_counts[0],
        'interpretation': 'An inventory cap below a reported bound is impossible in its declared family. Inventory minima construct abstract residue classes, not semantic text or a validated common-key Eye encoder.',
        'scope': 'Raw numeric labels c=a*(x_i-x_previous)+b mod101; arbitrary injective state codebook, nonzero scales, offsets and seeds as stated. Initial seed excluded from text inventory. No arbitrary nonlinear output relabeling, hidden state, internal resets or variable-length coding.',
        'solve_status': 'Unsolved; no recovered plaintext/key, no natural explanation of all checksum boundaries or trie closure, no novelty claim.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not args.controls_only and args.output is None:
        parser.error('--output is required for an actual-input census')
    if args.output is not None and args.output.exists():
        parser.error('refusing to overwrite an existing result')
    result = controls() if args.controls_only else run()
    if args.output is not None:
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    if args.controls_only:
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps({k: result[k] for k in ['status', 'independent_offsets_minimum_inventory',
            'common_offset_bodywise_lower_bound', 'common_scale_offset_and_reset_exact_minimum',
            'raw_difference_common_reset_inventory']}, indent=2))
