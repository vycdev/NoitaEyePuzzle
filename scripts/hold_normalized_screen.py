"""One preregistered fixed-hold support screen after common-prefix normalization."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BOUND = ROOT / 'scripts/hold_occupant_bound.py'
BOUND_SHA = 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
SEED = 2026100520


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def bound_module():
    if sha(BOUND.read_bytes()) != BOUND_SHA:
        raise ValueError('Bound dependency differs from reviewed frozen source')
    spec = importlib.util.spec_from_file_location('frozen_occupant_bound', BOUND)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalize(rows, size):
    if not rows or any(not values for _, values in rows):
        raise ValueError('Common-prefix normalization needs nonempty bodies')
    first = [values[0] for _, values in rows]
    if len(set(first)) != 1:
        return {'status': 'NOT_APPLICABLE', 'reason': 'First emitted cards differ', 'first_cards': first}
    hold = first[0]
    times = {x: set() for x in range(size) if x != hold}
    frames = []
    for name, full in rows:
        deck = list(range(size))
        positions = list(range(size))
        sequence = []
        for t, card in enumerate(full[1:]):
            selected = positions[card]
            if selected == hold:
                return {'status': 'FORBIDDEN_HOLD_SELECTION', 'hold': hold,
                        'body': name, 'suffix_time': t, 'original_time': t + 1}
            times[selected].add(t)
            sequence.append(selected)
            held_card = deck[hold]
            deck[selected], deck[hold] = held_card, card
            positions[held_card], positions[card] = selected, hold
        frames.append([name, sequence])
    serialized = {str(x): sorted(ts) for x, ts in sorted(times.items())}
    return {'status': 'APPLICABLE', 'hold': hold, 'first_cards': first,
            'suffix_lengths': [len(values) - 1 for _, values in rows],
            'suffix_events': sum(len(values) - 1 for _, values in rows),
            'time_sets': serialized, 'frames': frames,
            'observed_frame_labels': sum(bool(ts) for ts in times.values()),
            'time_sets_sha256': sha(json.dumps(serialized, sort_keys=True, separators=(',', ':')).encode())}


def physical_step(deck, selected, base, hold):
    result = deck[selected]
    temp = list(deck)
    temp[selected], temp[hold] = temp[hold], temp[selected]
    moved = [None] * len(deck)
    for old, card in enumerate(temp):
        moved[base[old]] = card
    return result, moved


def synthetic_controls(module):
    rng = random.Random(SEED)
    size, hold = 7, 2
    base = list(range(size))
    nonheld = [x for x in range(size) if x != hold]
    shuffled = nonheld.copy()
    rng.shuffle(shuffled)
    for x, y in zip(nonheld, shuffled):
        base[x] = y
    initial = list(range(size))
    rng.shuffle(initial)
    support = sorted(rng.sample(nonheld, 3))
    first_code = support[0]
    first_card, post = physical_step(initial, first_code, base, hold)
    normalized_base = [None] * size
    for old in range(size):
        normalized_base[post[old]] = post[base[old]]
    normalized_support = {post[p] for p in support}
    rows, plaintext = [], []
    for index, length in enumerate((7, 9, 11, 13)):
        plain = [first_code] + [rng.choice(support) for _ in range(length - 1)]
        deck, values = list(initial), []
        for selected in plain:
            card, deck = physical_step(deck, selected, base, hold)
            values.append(card)
        rows.append([str(index), values])
        plaintext.append(plain)
    norm = normalize(rows, size)
    if norm['status'] != 'APPLICABLE' or norm['hold'] != first_card:
        raise ValueError('Physical normalization failed')
    checks = 0
    for body_index, (_, frame) in enumerate(norm['frames']):
        # A separate slow extraction checks the position-table implementation.
        slow_deck, slow_frame = list(range(size)), []
        for card in rows[body_index][1][1:]:
            pos = slow_deck.index(card)
            slow_frame.append(pos)
            slow_deck[pos], slow_deck[first_card] = slow_deck[first_card], slow_deck[pos]
        if frame != slow_frame:
            raise ValueError('Optimized and literal frames differ')
        for t, label in enumerate(frame):
            decoded = label
            for _ in range(t):
                decoded = normalized_base[decoded]
            if decoded != post[plaintext[body_index][t + 1]] or decoded not in normalized_support:
                raise ValueError('Normalized frame recurrence failed')
            checks += 1
    times = {int(x): set(ts) for x, ts in norm['time_sets'].items()}
    result = module.evaluate(times, 2)
    exact = module.exact_oracle(times)
    if not result['baseline'] <= result['enhanced'] <= exact <= len(support):
        raise ValueError('Physical support floor/oracle failed')
    if normalize([['a', [0, 1]], ['b', [1, 2]]], 3)['status'] != 'NOT_APPLICABLE':
        raise ValueError('Differing-prefix guard failed')
    if normalize([['a', [0, 0]], ['b', [0, 1]]], 3)['status'] != 'FORBIDDEN_HOLD_SELECTION':
        raise ValueError('Held-selection guard failed')
    empty = normalize([['a', [0]], ['b', [0]]], 3)
    if empty['time_sets'] != {'1': [], '2': []} or empty['suffix_events'] != 0:
        raise ValueError('Empty/unseen coordinate handling failed')
    return {'status': 'PASS_SYNTHETIC_ONLY', 'seed': SEED, 'recurrence_checks': checks,
            'rows': rows, 'base': base, 'initial': initial, 'support': support,
            'normalized': norm, 'baseline': result['baseline'], 'enhanced': result['enhanced'],
            'exact': exact, 'guards': ['different prefixes', 'held selection', 'empty/unseen labels']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual'])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    expected = None
    if args.mode == 'actual':
        brief = BRIEF.read_text(encoding='utf-8-sig')
        matches = re.findall(r'^SHA256:\s*([0-9a-f]{64})\s*$', brief, re.MULTILINE)
        if len(matches) != 1:
            raise ValueError('Literal brief digest missing or ambiguous')
        expected = matches[0]
    source_hash = sha(Path(__file__).read_bytes())
    write_new(args.output / 'STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(), 'mode': args.mode,
        'source_sha256': source_hash, 'bound_dependency_sha256': BOUND_SHA,
        'input_path': INPUT.relative_to(ROOT).as_posix() if expected else None,
        'expected_input_sha256_from_literal_brief': expected,
        'model': 'Common arbitrary reset deck, fixed hold h, common arbitrary base B fixing h; emit selected card, swap with h, apply B; shared arbitrary nonempty support excludes h.',
        'menu': 'One shared-first-card check; drop exactly one output per body; identity suffix reset, hold=common first card, time restarts at zero; include all 82 nonheld coordinates even if unobserved; exact eight-designated baseline and all-occupant floors/partition DP. No tuning or retries.',
        'decisions': 'Unequal prefixes NOT_APPLICABLE; held selection contradicts declared model; valid lower bound s excludes supports <s only; caps/errors UNKNOWN; a bound <=27 is not a feasible key.',
        'timeout_seconds': 60, 'control_seed': SEED, 'actual_input_access_yet': False,
    })
    t0 = time.monotonic()
    try:
        module = bound_module()
        if args.mode == 'controls':
            result = synthetic_controls(module)
        else:
            raw = INPUT.read_bytes()
            if sha(raw) != expected:
                raise ValueError('Actual input digest mismatch')
            data = json.loads(raw.decode('utf-8-sig'))
            rows = data['body_rows']
            if len(rows) != 8 or sum(len(values) for _, values in rows) != 914:
                raise ValueError('Unexpected isolated input dimensions')
            if any(type(x) is not int or not 0 <= x < 83 for _, values in rows for x in values):
                raise ValueError('Invalid card label')
            result = normalize(rows, 83)
            result['input_sha256'] = expected
            if result['status'] == 'APPLICABLE':
                times = {int(x): set(ts) for x, ts in result['time_sets'].items()}
                result['bound'] = module.evaluate(times, 8)
                result['status'] = 'BOUND_COMPLETED'
                result['scope'] = 'Necessary support bound for original common-reset fixed-hold model via equivalent normalized suffix. First eight extensively reused; no ninth/markers/key/plaintext.'
        elapsed = time.monotonic() - t0
        if elapsed > 60:
            raise TimeoutError('Declared wall-clock cap exceeded')
        result['elapsed_seconds'] = elapsed
        write_new(args.output / 'result.json', result)
        write_new(args.output / 'COMPLETION.json', {
            'status': result['status'], 'source_sha256': source_hash,
            'result_sha256': sha((args.output / 'result.json').read_bytes()),
            'elapsed_seconds': elapsed, 'actual_input_read': args.mode == 'actual',
        })
        summary = {key: result[key] for key in ('status', 'hold', 'suffix_events', 'observed_frame_labels', 'elapsed_seconds') if key in result}
        if 'bound' in result:
            summary.update(baseline=result['bound']['baseline'], enhanced=result['bound']['enhanced'])
        print(json.dumps(summary))
    except Exception as error:
        write_new(args.output / 'ERROR.json', {'status': 'UNKNOWN_ERROR', 'type': type(error).__name__,
                  'message': str(error), 'elapsed_seconds': time.monotonic() - t0})
        raise


if __name__ == '__main__':
    main()
