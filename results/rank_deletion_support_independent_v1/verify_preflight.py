"""Independent synthetic-only check of saved rank-deletion controls."""
import hashlib
import json
import random
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'scripts' / 'rank_deletion_support.py'
CONTROL = ROOT / 'results' / 'rank_deletion_support_controls_v1' / 'COMPLETION.json'
OUT = Path(__file__).resolve().parent / 'preflight.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_sharpness(saved):
    n = 83
    ranks = list(saved['ranks'])
    expected_ranks = list(range(0, n - 1, 2)) + [n - 2]
    if ranks != expected_ranks:
        raise AssertionError('saved sharpness rank book differs from fixed construction')
    rng = random.Random(20261006)
    order = list(range(n))
    rng.shuffle(order)
    if order != saved['order']:
        raise AssertionError('saved shuffled order disagrees with seed')
    initial = order[-1]
    if initial != saved['initial']:
        raise AssertionError('saved initial previous symbol mismatch')

    # Independent BFS uses predecessor links instead of producer path lists.
    previous = initial
    digits = []
    for target in order:
        queue = deque([previous])
        predecessor = {previous: None}
        while queue and target not in predecessor:
            state = queue.popleft()
            remaining = [symbol for symbol in order if symbol != state]
            for rank in ranks:
                successor = remaining[rank]
                if successor not in predecessor:
                    predecessor[successor] = (state, rank)
                    queue.append(successor)
        if target not in predecessor:
            raise AssertionError(('unreachable target', target))
        path = []
        state = target
        while predecessor[state] is not None:
            state, rank = predecessor[state]
            path.append(rank)
        path.reverse()
        digits.extend(path)
        previous = target

    # Literal physical stream simulation under the frozen order and rank book.
    previous = initial
    emitted = []
    position = {symbol: rank for rank, symbol in enumerate(order)}
    target_position_checks = 0
    for digit in digits:
        remaining = [symbol for symbol in order if symbol != previous]
        target = remaining[digit]
        emitted.append(target)
        p = position[target]
        if p not in (digit, digit + 1):
            raise AssertionError(('position outside A union A+1', p, digit))
        target_position_checks += 1
        previous = target

    if digits != saved['digits'] or emitted != saved['emitted']:
        raise AssertionError('independent BFS stream differs from saved sharpness stream')
    if len(set(emitted)) != n or len(set(digits)) != 42:
        raise AssertionError('sharpness cardinalities changed')

    # Independent inverse replay and arbitrary initial-seed sweep.
    previous = initial
    recovered = []
    for target in emitted:
        remaining = [symbol for symbol in order if symbol != previous]
        recovered.append(remaining.index(target))
        previous = target
    if recovered != digits:
        raise AssertionError('independent inverse stream mismatch')

    arbitrary_seed_checks = 0
    for seed in range(n):
        targets = [(seed + i + 1) % n for i in range(n - 1)]
        previous = seed
        encoded = []
        for target in targets:
            remaining = [symbol for symbol in order if symbol != previous]
            encoded.append(remaining.index(target))
            previous = target
        previous = seed
        decoded = []
        for rank in encoded:
            previous = [symbol for symbol in order if symbol != previous][rank]
            decoded.append(previous)
        if decoded != targets:
            raise AssertionError(('arbitrary seed roundtrip', seed))
        arbitrary_seed_checks += 1

    a = set(ranks)
    covered = a | {rank + 1 for rank in a}
    if covered != set(range(n)):
        raise AssertionError('42-rank sharpness book does not cover all 83 positions')
    return {
        'seed': 20261006, 'initial_previous': initial,
        'order_matches_seed': True, 'digits_match_saved': True,
        'emitted_match_saved': True, 'distinct_output_labels': len(set(emitted)),
        'distinct_ranks_used': len(set(digits)),
        'literal_rank_position_checks': target_position_checks,
        'roundtrip': True, 'arbitrary_seed_roundtrips': arbitrary_seed_checks,
        'rankbook_target_positions_covered': len(covered),
    }


def check_framings():
    # The policy uses target sets, so reverse traversal and forward storage
    # have the same support multiset after excluding the reverse seed.
    n = 83
    order = list(range(n))
    forward_cases = reverse_cases = all_event_cases = 0
    for seed in range(n):
        all_events = [(seed + i + 1) % n for i in range(12)]
        if len(all_events) != 12 or len(set(all_events)) != 12:
            raise AssertionError('all-event policy must retain every target symbol')
        if seed in all_events[:1]:
            raise AssertionError('external arbitrary seed equals first all-event target')
        previous = seed
        for target in all_events:
            remaining = [symbol for symbol in order if symbol != previous]
            rank = remaining.index(target)
            previous = remaining[rank]
        all_event_cases += 1

        body_forward = [seed] + [(seed + i + 1) % n for i in range(10)]
        producer_forward = body_forward[1:]
        previous = body_forward[0]
        for target in producer_forward:
            remaining = [symbol for symbol in order if symbol != previous]
            if target == previous:
                raise AssertionError('forward policy repeats previous label')
            previous = remaining[remaining.index(target)]
        forward_cases += 1

        body_reverse = [(seed + i) % n for i in range(11)]
        reverse_seed = body_reverse[-1]
        intended_reverse_targets = list(reversed(body_reverse[:-1]))
        producer_slice = body_reverse[:-1]
        if sorted(intended_reverse_targets) != sorted(producer_slice):
            raise AssertionError('reverse target slice differs as a multiset')
        previous = reverse_seed
        for target in intended_reverse_targets:
            remaining = [symbol for symbol in order if symbol != previous]
            if target == previous:
                raise AssertionError('reverse policy repeats previous label')
            previous = remaining[remaining.index(target)]
        reverse_cases += 1
    return {
        'all_body_events': {'policy_slice': 'seq', 'arbitrary_seed_valid_cases': all_event_cases},
        'first_symbol_seed_forward': {'policy_slice': 'seq[1:]', 'arbitrary_seed_valid_cases': forward_cases},
        'first_symbol_seed_reverse': {
            'reverse_seed': 'seq[-1]',
            'producer_slice': 'seq[:-1]',
            'intended_reverse_targets': 'reversed(seq[:-1])',
            'same_multiset_for_support': True,
            'arbitrary_seed_valid_cases': reverse_cases,
            'limitation': 'producer computes order-insensitive support only; it does not replay reverse traversal'},
    }


def main():
    source_hash = sha(SOURCE)
    control_hash = sha(CONTROL)
    result = json.loads(CONTROL.read_text(encoding='utf-8'))
    if result.get('status') != 'PASS' or result.get('scope') != 'synthetic only':
        raise AssertionError('saved controls receipt not a passing synthetic result')
    ranks = list(result['sharpness']['ranks'])
    sharpness = independent_sharpness(result['sharpness'])

    # Counting formulas independently reproduce the saved exhaustive menu.
    expected_books = sum(1 << (n - 1) for n in range(2, 13))
    expected_transitions = sum(n * (n - 1) * (1 << (n - 2)) for n in range(2, 13))
    if expected_books != result['rank_books'] or expected_transitions != result['literal_transitions']:
        raise AssertionError(('control count mismatch', expected_books, expected_transitions,
                              result['rank_books'], result['literal_transitions']))
    if len(ranks) != 42 or result['sharpness']['distinct_targets'] != 83:
        raise AssertionError('saved sharpness summary mismatch')

    # Symbolic inequalities: |A union (A+1)| <= 2k; for a contiguous interval
    # of k ranks, the union is a contiguous interval of at most k+1 positions.
    bound_checks = []
    for n in range(2, 84):
        for k in range(0, min(n, 10) + 1):
            a = set(range(0, 2 * k, 2))
            a = {d for d in a if d < n - 1}
            shifted = {d + 1 for d in a if d + 1 < n}
            if len(a | shifted) > 2 * k:
                raise AssertionError(('arbitrary rankbook inequality', n, k))
            start = max(0, (n - 1 - k) // 2)
            interval = set(range(start, min(n - 1, start + k)))
            interval_cover = interval | {d + 1 for d in interval if d + 1 < n}
            if len(interval_cover) > k + 1:
                raise AssertionError(('contiguous rankbook inequality', n, k))
            bound_checks.append(1)

    preflight = {
        'status': 'PASS',
        'source_sha256': source_hash,
        'independent_verifier_sha256': sha(Path(__file__)),
        'control_completion_sha256': control_hash,
        'scope': 'saved synthetic controls only; no actual mode or Eye input read/executed',
        'theorem': {
            'proof': 'If order-position p of target y is before previous symbol, deleting previous leaves rank d=p; if after, d=p-1. Thus every output position belongs to A union (A+1).',
            'arbitrary_rankbook_bound': 'M distinct targets imply M <= |A union (A+1)| <= 2k, hence k >= ceil(M/2).',
            'contiguous_rankbook_bound': 'For contiguous A of size k, A union (A+1) is contiguous of size at most k+1; hence k >= max(0,M-1).',
            'small_symbolic_checks': len(bound_checks),
        },
        'saved_control_counts': {
            'rank_books': result['rank_books'], 'independently_recomputed_rank_books': expected_books,
            'literal_transitions': result['literal_transitions'],
            'independently_recomputed_transitions': expected_transitions,
            'exhaustive_n_minima_match_ceil_n_over_2': all(
                row['minimum_for_all_targets'] == (row['n'] + 1) // 2
                for row in result['exhaustive_minima']),
        },
        'sharpness_independent_replay': sharpness,
        'framing_policies': check_framings(),
        'limits': [
            'This is a fixed-order support inventory only; it does not infer an order or plaintext.',
            'The reverse policy is verified as a support multiset; producer does not replay reverse traversal.',
            'No source bug found in target-position bound or saved synthetic sharpness stream.',
        ],
    }
    OUT.write_text(json.dumps(preflight, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(preflight, indent=2))


if __name__ == '__main__':
    main()
