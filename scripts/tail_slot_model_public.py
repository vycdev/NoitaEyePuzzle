"""Public tail-rotation/top-swap model controls; no recovery or puzzle inputs.

Every key, plaintext and seed in this file is public. Passing these checks
earns no planted-key recovery credit and supplies no Eye-message evidence.
"""
from __future__ import annotations

import argparse
from collections import deque
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
from pathlib import Path
import random

DEADLINE = datetime(2026, 10, 19, 8, 53, 13, tzinfo=timezone.utc)
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
SEED = 17108203


def clock():
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError('Research deadline reached; no new public control run.')


def physical_action(deck, offset):
    """Materialized physical action; no fixed-site coordinates or extractor."""
    m = len(deck) - 1
    if not 0 <= offset < m:
        raise ValueError('Offset outside tail ring.')
    tail = deck[1:]
    tail = tail[offset:] + tail[:offset]
    updated = [tail[0], deck[0]] + tail[1:]
    return updated


def physical_inverse(deck, offset):
    unswapped = [deck[1], deck[0]] + deck[2:]
    tail = unswapped[1:]
    if offset:
        tail = tail[-offset:] + tail[:-offset]
    return [unswapped[0]] + tail


def encode(initial, actions):
    deck, stream = list(initial), []
    for offset in actions:
        deck = physical_action(deck, offset)
        stream.append(deck[0])
    return stream, deck


def physical_extract(initial, streams):
    """Oracle derives the only physical action by literal current position."""
    forced = []
    for stream in streams:
        deck, offsets = list(initial), []
        for label in stream:
            position = deck.index(label)
            if position == 0:
                return None
            offset = position - 1
            offsets.append(offset)
            deck = physical_action(deck, offset)
        forced.append(offsets)
    return forced


def fixed_site_extract(initial, streams):
    """Independent immutable-site bookkeeping; never rotates a deck array."""
    m = len(initial) - 1
    coordinates = {site: x for x, site in enumerate(initial[1:])}
    forced = []
    for stream in streams:
        held, head = initial[0], 0
        location = {label: label for label in initial[1:]}
        offsets = []
        for label in stream:
            if label == held:
                return None
            site = location.pop(label)
            new_head = coordinates[site]
            offsets.append((new_head - head) % m)
            location[held] = site
            held, head = label, new_head
        forced.append(offsets)
    return forced


def record(forced):
    if forced is None:
        return None
    bank = list(dict.fromkeys(k for stream in forced for k in stream))
    names = {k: j for j, k in enumerate(bank)}
    return {'offset_palette': sorted(bank), 'forced_offsets': forced,
            'anonymous_bank': bank,
            'action_streams': [[names[k] for k in stream] for stream in forced]}


def complete_map(n, streams, extractor):
    return [(list(deck), record(extractor(deck, streams)))
            for deck in itertools.permutations(range(n))]


def words(n, length):
    return [list(w) for w in itertools.product(range(n), repeat=length)
            if all(a != b for a, b in zip(w, w[1:]))]


def tiny_controls():
    cases = []
    for n in (3, 4):
        for length in range(1, 5):
            cases += [(n, 'single', [w]) for w in words(n, length)]
    n3 = words(3, 3)
    cases += [(3, 'unordered_pair_including_diagonal', [a, b])
              for a, b in itertools.combinations_with_replacement(n3, 2)]
    n4 = words(4, 3)
    ordered = [(a, b) for a in n4 for b in n4 if a != b]
    selected = random.Random(SEED).sample(ordered, 100)
    cases += [(4, 'ordered_distinct_word_pair', [a, b]) for a, b in selected]
    for n in (3, 4):
        for a in range(n):
            cases.append((n, 'forbidden_adjacent', [[a, a]]))
            for b in range(n):
                if a != b:
                    cases.append((n, 'forbidden_internal_adjacent', [[a, b, b, a]]))
                    cases.append((n, 'forbidden_joint_adjacent', [[a, b, a], [b, b, a]]))
    digest = hashlib.sha256()
    groups, deck_maps, threshold_checks, aba_checks = {}, 0, 0, 0
    for n, kind, streams in cases:
        clock()
        physical = complete_map(n, streams, physical_extract)
        site = complete_map(n, streams, fixed_site_extract)
        if physical != site:
            raise AssertionError('Complete deck maps disagree: ' + repr((n, kind, streams)))
        deck_maps += len(physical)
        tally = groups.setdefault(f'n{n}_{kind}', {'cases': 0, 'feasible_initial_decks': 0})
        tally['cases'] += 1
        tally['feasible_initial_decks'] += sum(v is not None for _, v in physical)
        if kind.startswith('forbidden') and any(v is not None for _, v in physical):
            raise AssertionError('Adjacent output repeat accepted.')
        for k in range(1, min(3, n - 1) + 1):
            first = [deck for deck, value in physical if value is not None and len(value['offset_palette']) <= k]
            second = [deck for deck, value in site if value is not None and len(value['offset_palette']) <= k]
            if first != second:
                raise AssertionError('K-threshold feasible deck sets differ.')
            threshold_checks += 1
            label = f'feasible_at_K{k}'
            tally[label] = tally.get(label, 0) + bool(first)
        for _, value in site:
            if value is None:
                continue
            for stream, offsets in zip(streams, value['forced_offsets'], strict=True):
                for t in range(2, len(stream)):
                    if (stream[t] == stream[t - 2]) != (offsets[t] == 0):
                        raise AssertionError('Internal ABA/zero-offset equivalence failed.')
                    aba_checks += 1
        digest.update((json.dumps([n, kind, streams, physical], separators=(',', ':')) + '\n').encode())
    return {'cases': len(cases), 'initial_deck_map_entries': deck_maps,
            'K_threshold_checks': threshold_checks, 'internal_ABA_checks': aba_checks,
            'groups': groups, 'complete_map_sha256': digest.hexdigest(),
            'pair_policy': 'All78 unordered n3 pairs including diagonal;100 seeded distinct ordered n4 pairs with unequal constituent words.'}


def unit_deck(initial, unit):
    m = len(initial) - 1
    tail = [None] * m
    for x, label in enumerate(initial[1:]):
        tail[unit * x % m] = label
    return [initial[0]] + tail


def full_known_key(k):
    rng, n = random.Random(SEED + k), 83
    initial = rng.sample(range(n), n)
    bank = list(range(k - 1)) + [81]
    common = [rng.randrange(k) for _ in range(2)]
    plains = [common + [rng.randrange(k) for _ in range(length - 2)] for length in LENGTHS]
    steps = [[bank[j] for j in plain] for plain in plains]
    streams = [encode(initial, action)[0] for action in steps]
    forced = fixed_site_extract(initial, streams)
    if forced != steps or physical_extract(initial, streams) != steps:
        raise AssertionError('Known-X forced offsets differ from public actions.')
    if any(encode(initial, action)[0] != stream for action, stream in zip(forced, streams, strict=True)):
        raise AssertionError('Forced-offset physical re-encryption failed.')
    aba_checks = 0
    for stream, action in zip(streams, steps, strict=True):
        for t in range(2, len(stream)):
            if (stream[t] == stream[t - 2]) != (action[t] == 0):
                raise AssertionError('Full-size internal ABA law failed.')
            aba_checks += 1
    units = [u for u in range(82) if math.gcd(u, 82) == 1]
    if len(units) != 40:
        raise AssertionError('Wrong unit-group size.')
    unit_events = 0
    for u in units:
        transformed = unit_deck(initial, u)
        transformed_steps = [[u * offset % 82 for offset in action] for action in steps]
        transformed_streams = [encode(transformed, action)[0] for action in transformed_steps]
        if transformed_streams != streams or fixed_site_extract(transformed, streams) != transformed_steps:
            raise AssertionError('Unit conjugacy failed.')
        unit_events += sum(map(len, streams))
    common_offsets = [bank[j] for j in common]
    first_two, postsecond = encode(initial, common_offsets)
    alternatives = set()
    for u, v in itertools.product(bank, repeat=2):
        alternative = physical_inverse(physical_inverse(postsecond, v), u)
        observed, end = encode(alternative, [u, v])
        if observed != first_two or end != postsecond:
            raise AssertionError('Two-step reset alternative failed.')
        if fixed_site_extract(alternative, [first_two]) != [[u, v]]:
            raise AssertionError('Reset alternative extraction failed.')
        alternatives.add(tuple(alternative))
    if len(alternatives) != k * k or tuple(initial) not in alternatives:
        raise AssertionError('Reset alternatives were not K-squared distinct decks.')
    public_material = {'initial': initial, 'bank': bank, 'plaintext': plains, 'streams': streams}
    return {'K': k, 'n': n, 'events': sum(map(len, streams)),
            'known_X_forced_offsets_exact': True, 're_encryption_exact': True,
            'unit_conjugacies': len(units), 'unit_conjugacy_events': unit_events,
            'two_step_reset_alternatives': len(alternatives),
            'distinct_initial_decks': len(alternatives), 'internal_ABA_checks': aba_checks,
            'public_material_sha256': hashlib.sha256(json.dumps(public_material, separators=(',', ':')).encode()).hexdigest(),
            'seed': SEED + k, 'bank': bank, 'common_prefix_actions': common,
            'labels_seen': len({c for s in streams for c in s}),
            'actions_seen': len({j for p in plains for j in p})}


def reachability_controls():
    banks, position_edges, aba_cases = 0, 0, 0
    for n in range(3, 10):
        m, initial = n - 1, list(range(n))
        for size in range(1, min(3, m) + 1):
            for bank in itertools.combinations(range(m), size):
                # Read literal old-card/new-position permutations, then BFS.
                maps = []
                for offset in bank:
                    moved = physical_action(initial, offset)
                    maps.append([moved.index(old_position) for old_position in initial])
                queue, reached = deque([0]), {0}
                while queue:
                    old = queue.popleft()
                    for permutation in maps:
                        target = permutation[old]
                        position_edges += 1
                        if target not in reached:
                            reached.add(target)
                            queue.append(target)
                predicted = 1 + m // math.gcd(m, *bank)
                if len(reached) != predicted:
                    raise AssertionError('Reachability capacity law failed.')
                any_aba = False
                for action in itertools.product(bank, repeat=3):
                    stream, _ = encode(initial, action)
                    aba = stream[0] == stream[2]
                    if aba != (action[2] == 0):
                        raise AssertionError('Internal ABA iff last offset zero failed.')
                    any_aba |= aba
                    aba_cases += 1
                if any_aba != (0 in bank):
                    raise AssertionError('ABA bank-level existence law failed.')
                banks += 1
    return {'banks': banks, 'physical_position_BFS_edges': position_edges,
            'three_action_ABA_cases': aba_cases,
            'formula': 'Reachable cards = 1+(n-1)/gcd(n-1,bank offsets).',
            'scope': 'All nonempty bank subsets of sizes1..3 over n3..9; all action triples over each bank.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    clock()
    if args.output.exists():
        raise ValueError('Preserve prior receipt; choose a fresh output path.')
    tiny = tiny_controls()
    clock()
    known = [full_known_key(k) for k in (27, 30)]
    clock()
    reachability = reachability_controls()
    source = Path(__file__).resolve()
    raw = source.read_bytes()
    result = {
        'schema': 'tail-slot-model-public-v1', 'status': 'PASS',
        'tiny': tiny, 'public_known_key': known, 'reachability': reachability,
        'source_pin': {'path': str(source), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()},
        'public_seed': SEED, 'lengths': LENGTHS,
        'framing': 'One common reset deck; tail1..n-1 rotated left k, swap positions0/1, emit new top; forward; no empty slots.',
        'credit': {'fitted_recovery_runs': 0, 'fresh_gate_credit': 0, 'actual_input_runs': 0},
        'limits': 'Public mathematical/model controls only; no unknown-key recovery, uniqueness, plaintext or Eye evidence.',
        'regeneration': 'python scripts/tail_slot_model_public.py --output <fresh-receipt.json>',
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write('\n')
    print(json.dumps({'status': 'PASS', 'tiny_cases': tiny['cases'],
                      'full_size_fitted_recovery_runs': 0, 'actual_input_runs': 0}))


if __name__ == '__main__':
    main()
