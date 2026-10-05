"""Calibrate the pair-overlap bound on a freshly generated physical cipher."""
import hashlib
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BOUND_PATH = ROOT / 'results' / 'hold_assignment_bound_design_v1' / 'bound_design.py'
MODEL_PATH = ROOT / 'scripts' / 'general_orbit_probe.py'
STARTED_PATH = HERE / 'STARTED.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def encrypt(plain, base, hold, initial):
    """Literal emit, swap with hold, then apply old-position -> B[old]."""
    deck, cipher = list(initial), []
    for selected in plain:
        if selected == hold:
            raise ValueError('plaintext selected the hold')
        cipher.append(deck[selected])
        deck[selected], deck[hold] = deck[hold], deck[selected]
        moved = [None] * len(deck)
        for old, card in enumerate(deck):
            moved[base[old]] = card
        deck = moved
    return cipher


def decrypt(cipher, base, hold, initial):
    deck, plain = list(initial), []
    for card in cipher:
        selected = deck.index(card)
        if selected == hold:
            raise AssertionError('cipher selected the hold')
        plain.append(selected)
        deck[selected], deck[hold] = deck[hold], deck[selected]
        moved = [None] * len(deck)
        for old, value in enumerate(deck):
            moved[base[old]] = value
        deck = moved
    return plain


def cycle_partition(base, hold):
    unseen = set(range(len(base))) - {hold}
    cycles = []
    while unseen:
        start = min(unseen)
        current, cycle = start, []
        while current not in cycle:
            cycle.append(current)
            unseen.remove(current)
            current = base[current]
        if current != start:
            raise AssertionError('base is not a permutation cycle partition')
        cycles.append(cycle)
    return cycles


def frame(cipher, hold, size):
    deck = list(range(size))
    labels = []
    for card in cipher:
        coordinate = deck.index(card)
        labels.append(coordinate)
        deck[coordinate], deck[hold] = deck[hold], deck[coordinate]
    return labels


def gauge(base, hold, initial):
    transformed = [None] * len(base)
    for old, image in enumerate(base):
        transformed[initial[old]] = initial[image]
    return transformed, initial[hold]


def addresses(base, hold):
    result = {}
    cycles = cycle_partition(base, hold)
    for cycle in cycles:
        for offset, label in enumerate(cycle):
            result[label] = offset
    return result, cycles


def main():
    if sys.flags.optimize:
        raise RuntimeError('optimized Python forbidden')
    menu = json.loads(STARTED_PATH.read_text(encoding='utf-8-sig'))
    actual_hashes = {
        'calibration_source_sha256': sha(__file__),
        'bound_source_sha256': sha(BOUND_PATH),
        'model_source_sha256': sha(MODEL_PATH),
    }
    for key, actual in actual_hashes.items():
        if menu[key] != actual:
            raise RuntimeError((key, 'frozen source hash mismatch', menu[key], actual))

    bound_module = load_module('frozen_pairwise_bound', BOUND_PATH)
    model_module = load_module('documented_four_heavy_model', MODEL_PATH)
    rng = random.Random(menu['seed'])
    size, physical_hold = 83, 0

    # A predetermined multi-cycle permutation on nonheld coordinates.
    cycle_lengths = [2, 3, 5, 7, 11, 13, 17, 24]
    if sum(cycle_lengths) != size - 1:
        raise AssertionError('cycle lengths do not cover all nonheld positions')
    order = list(range(1, size))
    rng.shuffle(order)
    base = list(range(size))
    cycles, cursor = [], 0
    for length in cycle_lengths:
        cycle = order[cursor:cursor + length]
        cursor += length
        cycles.append(cycle)
        for a, b in zip(cycle, cycle[1:] + cycle[:1]):
            base[a] = b

    initial = list(range(size))
    rng.shuffle(initial)
    codes = [cycle[0] for cycle in cycles]
    codes.extend(rng.sample([x for x in order if x not in codes], 27 - len(codes)))
    code_set = set(codes)
    lengths = [114] * 8 + [115]
    plaintexts = {}
    ciphertexts = {}
    for i, length in enumerate(lengths):
        name = f'synthetic_message_{i}'
        plain = [rng.choice(codes) for _ in range(length)]
        plaintexts[name] = plain
        ciphertexts[name] = encrypt(plain, base, physical_hold, initial)

    # The exact same deck and key are reset for every message.
    for name, plain in plaintexts.items():
        if encrypt(plain, base, physical_hold, initial) != ciphertexts[name]:
            raise AssertionError('same-reset deterministic replay failed')

    gauged_base, gauged_hold = gauge(base, physical_hold, initial)
    known_plain = {name: [initial[q] for q in seq] for name, seq in plaintexts.items()}
    known_codes = {initial[q] for q in code_set}
    if len(known_codes) != 27:
        raise AssertionError('known support is not 27')
    if set(known_codes) & {gauged_hold}:
        raise AssertionError('hold was included in support')

    address, true_cycles = addresses(gauged_base, gauged_hold)
    if sorted(map(len, true_cycles)) != sorted(cycle_lengths):
        raise AssertionError('gauge changed the planted cycle lengths')

    # Independently extract T_x from body ciphertext by repeated literal
    # hold-swaps in the gauged identity frame; each message resets step t=0.
    times = {}
    frame_labels = {}
    event_checks = 0
    for name, cipher in ciphertexts.items():
        labels = frame(cipher, gauged_hold, size)
        frame_labels[name] = labels
        for t, label in enumerate(labels):
            if label == gauged_hold:
                raise AssertionError(('forbidden hold selection', name, t))
            times.setdefault(label, set()).add(t)
            # Known-key recurrence from the physical plaintext through the
            # gauged cycle address; this checks generation and T extraction.
            decoded = known_plain[name][t]
            cycle_length = len(next(c for c in true_cycles if decoded in c))
            if address[decoded] != (address[label] + t) % cycle_length:
                raise AssertionError(('frame/address recurrence failed', name, t, label, decoded))
            event_checks += 1
    expected_labels = set(range(size)) - {gauged_hold}
    if set(times) != expected_labels:
        raise AssertionError(('not all nonhold labels observed', len(times), len(expected_labels)))

    new_bound, new_meta = bound_module.pairwise_distinct_bound(sorted(times), times)
    if new_bound > len(known_codes):
        raise AssertionError(('new bound exceeds known plaintext support', new_bound, len(known_codes)))

    # Compare the exact existing four-heavy implementation if it completes.
    old_row = model_module.case_for(ciphertexts, gauged_hold, size, {})
    if old_row.get('status') != 'necessary_relaxation_bound':
        raise AssertionError(('old bound unavailable', old_row.get('status')))
    old_bound = old_row['four_heavy_necessary_support']
    if old_bound > len(known_codes):
        raise AssertionError(('old bound exceeds planted support', old_bound, len(known_codes)))

    cycle_support = []
    for cycle in true_cycles:
        count = len(known_codes & set(cycle))
        cycle_support.append({'cycle_length': len(cycle), 'planted_support': count})
    result = {
        'status': 'PASS',
        'seed': menu['seed'],
        'model': 'synthetic common reset; emit selected card; swap fixed hold; apply one fixed permutation B fixing hold',
        'physical_parameters': {
            'size': size, 'physical_hold': physical_hold, 'gauged_hold': gauged_hold,
            'cycle_lengths': sorted(cycle_lengths), 'same_initial_deck_each_message': True,
            'plaintext_support_size': len(known_codes), 'message_count': len(lengths),
            'body_lengths': lengths, 'body_event_count': event_checks,
        },
        'known_key_checks': {
            'encryption_same_reset_replays': len(ciphertexts),
            'literal_frame_address_recurrence_events': event_checks,
            'observed_nonhold_labels': len(times),
            'all_82_nonhold_labels_observed': True,
            'true_cycle_support': cycle_support,
        },
        'calibration': {
            'new_pairwise_designated_bound': new_bound,
            'new_bound_metadata': new_meta,
            'old_four_heavy_bound': old_bound,
            'combined_max_if_computed_by_caller': max(new_bound, old_bound),
            'known_plaintext_support': len(known_codes),
            'both_bounds_le_known_support': True,
            'time_set_cardinality': {
                'min': min(map(len, times.values())),
                'median': sorted(map(len, times.values()))[len(times) // 2],
                'max': max(map(len, times.values())),
            },
        },
        'scope': 'synthetic only; no actual input, private fixture, ninth body, corpus, or numeric archive read',
    }
    out = HERE / 'result.json'
    out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
