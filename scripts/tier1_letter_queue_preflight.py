"""Synthetic checks for the held-card/FIFO-queue return law; no Eye input."""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_letter_queue_preflight_20261016'
ALPHABETS = {
    'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
    'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
    'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
    'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?',
}


def slots(n, p):
    return [0, *range(p + 1, 83, n)]


def flat_step(deck, n, p):
    indices = slots(n, p)
    old = [deck[i] for i in indices]
    result = list(deck)
    for i, value in zip(indices, old[1:] + old[:1]):
        result[i] = value
    return old[1], result


def unpack(deck, n):
    return deck[0], [deque(deck[p + 1::n]) for p in range(n)]


def pack(held, queues):
    n = len(queues)
    result = [None] * 83
    result[0] = held
    for p, queue in enumerate(queues):
        for i, value in zip(range(p + 1, 83, n), queue):
            result[i] = value
    assert None not in result
    return result


def queue_step(held, queues, p):
    emitted = queues[p].popleft()
    queues[p].append(held)
    return emitted


def main():
    cases = []
    pair_checks = 0
    return_events = 0
    message_events = 0
    action_checks = 0
    for label, alphabet in ALPHABETS.items():
        n = len(alphabet)
        assert n == int(label[2:])
        positions = [slots(n, p) for p in range(n)]
        assert sorted(i for row in positions for i in row[1:]) == list(range(1, 83))
        lengths = [len(row) - 1 for row in positions]
        assert min(lengths) >= 2

        # Literal position permutations and their inverses, plus a connected
        # slot orbit: all queues share 0 and collectively contain all 83 slots.
        orbit = {0}
        permutations = []
        for p in range(n):
            emitted, moved = flat_step(list(range(83)), n, p)
            assert emitted == p + 1 and sorted(moved) == list(range(83))
            inverse = [None] * 83
            for i, old_position in enumerate(moved):
                inverse[old_position] = i
            assert all(moved[inverse[i]] == i for i in range(83))
            permutations.append(moved)
            action_checks += 1
        while True:
            enlarged = orbit | {permutation[i] for permutation in permutations for i in orbit}
            if enlarged == orbit:
                break
            orbit = enlarged
        assert len(orbit) == 83

        # A is the currently held card. After ANY q,r no next output equals A.
        for q in range(n):
            _, after_q = flat_step(list(range(83)), n, q)
            for r in range(n):
                output, _ = flat_step(after_q, n, r)
                assert output != 0
                pair_checks += 1

        # Show the bound is attained, with a physically separate queue oracle.
        for p, length in enumerate(lengths):
            held, queues = unpack(list(range(83)), n)
            outputs = []
            for _ in range(length + 1):
                held = queue_step(held, queues, p)
                outputs.append(held)
                return_events += 1
            assert 0 not in outputs[:-1] and outputs[-1] == 0

        # Supplied-key controls only: no unknown-key or blinded recovery credit.
        deck = list(range(83))
        random.Random(119083 + n).shuffle(deck)
        start = deck.copy()
        text = ('THE EYES FOLLOW THESE WORDS ' if label.startswith('EN')
                else 'SALAINEN VIESTI ODOTTAA TÄÄLLÄ ') * 4
        held, queues = unpack(start, n)
        wire = []
        for character in text:
            p = alphabet.index(character)
            output, deck = flat_step(deck, n, p)
            assert output != held
            held = queue_step(held, queues, p)
            assert held == output and pack(held, queues) == deck
            wire.append(output)
            message_events += 1

        held, queues = unpack(start, n)
        decoded = []
        for output in wire:
            fronts = [queue[0] for queue in queues]
            assert len(set(fronts)) == n
            p = fronts.index(output)
            decoded.append(alphabet[p])
            held = queue_step(held, queues, p)
            assert held == output
        assert ''.join(decoded) == text and pack(held, queues) == deck
        cases.append({'alphabet': label, 'queue_lengths': lengths,
                      'minimum_return_gap': min(lengths) + 1,
                      'reachable_slots': len(orbit),
                      'given_key_plaintext_characters': len(text),
                      'wire_sha256': hashlib.sha256(bytes(wire)).hexdigest()})

    source = Path(__file__).read_bytes()
    result = {
        'status': 'NOTHING_FOR_BALANCED_FIFO_QUEUES_WITH_HELD_CARD',
        'cases': cases, 'position_actions_checked': action_checks,
        'all_two_action_return_checks': pair_checks,
        'bound_attainment_queue_events': return_events,
        'independent_flat_queue_message_events': message_events,
        'exact_given_key_plaintext_cases': len(cases),
        'blind_or_fitted_key_recovery_credit': 0,
        'actual_input_accesses': 0, 'actual_key_trials': 0,
        'readable_actual_plaintext': 0,
        'historical_witness': {'source': 'notes/BLOCK_DISCARD_DECK_20261016.md',
                               'message': 'W2', 'positions': [21, 22, 23],
                               'labels': [12, 21, 12], 'gap': 2},
        'scope': 'Every initial labeling and reset in this balanced FIFO/held-card family, N<=41, with each body symbol one ordinary event and no hidden interior resets.',
        'limit': 'Does not exclude stacks, overlapping pockets, variable queue lengths, inter-queue shuffles or other GAK/deck mechanisms.',
        'executed_source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
                            'bytes': len(source), 'sha256': hashlib.sha256(source).hexdigest()},
        'regenerate': 'python scripts/tier1_letter_queue_preflight.py',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / 'RESULT.json'
    if target.exists():
        raise SystemExit('Preserve existing executed result; do not rerun automatically.')
    target.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
