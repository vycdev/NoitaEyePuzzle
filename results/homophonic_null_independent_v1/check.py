"""Independent synthetic calibration for a shared homophone map plus one null."""
from __future__ import annotations
import itertools
import json
import random
import time

SEED = 2026100523
TINY_CASES = 250
MIN_CHARS = 2
POSITIVE_SOURCE = 'ABACADABBCADABACAD'
POSITIVE_WINDOWS = [(0, 6), (6, 6)]
POSITIVE_KEY = {'A': [0, 3], 'B': [2], 'C': [1], 'D': [4]}
NULL_LABEL = 7
INSERT_AFTER = [1, 4]


def encode_window(window, key, null_label, insert_after):
    seen = {letter: 0 for letter in key}
    out = []
    for i, letter in enumerate(window):
        values = key[letter]
        out.append(values[seen[letter] % len(values)])
        seen[letter] += 1
        if i in insert_after:
            out.append(null_label)
    return out


def fast_local_options(body, source, null_label):
    projected = [x for x in body if x != null_label]
    if not projected or len(projected) > len(source):
        return []
    options = []
    for start in range(len(source) - len(projected) + 1):
        mapping = {}
        for label, char in zip(projected, source[start:start + len(projected)]):
            if label in mapping and mapping[label] != char:
                break
            mapping[label] = char
        else:
            options.append((start, mapping))
    return options


def fast_witnesses(bodies, source, min_chars=MIN_CHARS):
    candidates = sorted(set(itertools.chain.from_iterable(bodies)))
    witnesses = set()
    for q in candidates:
        option_lists = [fast_local_options(body, source, q) for body in bodies]
        if any(not choices for choices in option_lists):
            continue
        def merge(index, current, starts):
            if index == len(option_lists):
                if len(set(current.values())) >= min_chars:
                    witnesses.add((q, tuple(starts), tuple(sorted(current.items()))))
                return
            for start, local in option_lists[index]:
                if all(label not in current or current[label] == char for label, char in local.items()):
                    merge(index + 1, {**current, **local}, starts + [start])
        merge(0, {}, [])
    return sorted(witnesses)


def literal_oracle(bodies, source, min_chars=MIN_CHARS):
    """Brute force each null choice, start tuple, and character by character."""
    candidates = sorted(set(itertools.chain.from_iterable(bodies)))
    witnesses = set()
    for q in candidates:
        projected = [[x for x in body if x != q] for body in bodies]
        if any(not row or len(row) > len(source) for row in projected):
            continue
        start_ranges = [range(len(source) - len(row) + 1) for row in projected]
        for starts in itertools.product(*start_ranges):
            assigned = {}
            valid = True
            for row, start in zip(projected, starts):
                for offset in range(len(row)):
                    label = row[offset]
                    char = source[start + offset]
                    if label in assigned and assigned[label] != char:
                        valid = False
                        break
                    assigned[label] = char
                if not valid:
                    break
            if valid and len(set(assigned.values())) >= min_chars:
                witnesses.add((q, tuple(starts), tuple(sorted(assigned.items()))))
    return sorted(witnesses)


def make_positive():
    rows = []
    for start, length in POSITIVE_WINDOWS:
        window = POSITIVE_SOURCE[start:start + length]
        rows.append(encode_window(window, POSITIVE_KEY, NULL_LABEL, INSERT_AFTER))
    planted_map = tuple(sorted({label: char for row, (start, length) in zip(rows, POSITIVE_WINDOWS)
                                for label, char in zip([x for x in row if x != NULL_LABEL],
                                    POSITIVE_SOURCE[start:start + length])}.items()))
    return rows, planted_map


def controls():
    start_time = time.monotonic()
    positive_bodies, planted_map = make_positive()
    fast = fast_witnesses(positive_bodies, POSITIVE_SOURCE)
    oracle = literal_oracle(positive_bodies, POSITIVE_SOURCE)
    if fast != oracle:
        raise AssertionError('positive matcher/oracle mismatch')
    planted = (NULL_LABEL, (0, 6), planted_map)
    if planted not in fast:
        raise AssertionError(('exact planted witness missing', planted, fast))
    alternatives = [{'null_label': q, 'starts': list(starts),
                     'used_map': [[label, char] for label, char in mapping]}
                    for q, starts, mapping in fast]

    negatives = {
        'shared_key_conflict': {'source': 'AB', 'bodies': [[0, 7, 1], [1, 7, 0]]},
        'one_null_vs_two_null_labels': {'source': 'AB', 'bodies': [[0, 7, 1, 8]]},
        'one_character_alphabet': {'source': 'AAAAAAAA', 'bodies': [[0, 7, 0], [0, 7, 0]]},
    }
    negative_receipts = {}
    for name, case in negatives.items():
        found = fast_witnesses(case['bodies'], case['source'])
        literal = literal_oracle(case['bodies'], case['source'])
        if found != literal:
            raise AssertionError((name, 'matcher/oracle disagreement'))
        if found:
            raise AssertionError((name, 'expected no qualifying shared-map witness', found))
        negative_receipts[name] = {'source': case['source'], 'bodies': case['bodies'],
                                   'witness_count': 0, 'fast_equals_literal_oracle': True}

    rng = random.Random(SEED)
    random_receipts = []
    for case_id in range(TINY_CASES):
        source = ''.join(rng.choice('ABC') for _ in range(7))
        bodies = [[rng.randrange(4) for _ in range(rng.randrange(3, 7))] for _ in range(2)]
        left, right = fast_witnesses(bodies, source), literal_oracle(bodies, source)
        if left != right:
            raise AssertionError(('random oracle mismatch', case_id, source, bodies, left, right))
        random_receipts.append({'case': case_id, 'source': source, 'bodies': bodies,
                                'witness_count': len(left)})
    elapsed = time.monotonic() - start_time
    if elapsed > 60:
        raise TimeoutError('synthetic control cap exceeded')
    return {
        'status': 'PASS_SYNTHETIC_ONLY',
        'scope': 'one shared stationary label-to-character map, one globally chosen null label removed from every body, independent contiguous source-window starts, at least two distinct source characters; no language fitting',
        'positive': {
            'source': POSITIVE_SOURCE, 'windows': [{'start': a, 'length': b} for a, b in POSITIVE_WINDOWS],
            'key': POSITIVE_KEY, 'homophone_rule': 'cycle through each character list by its occurrence order, restarting per body',
            'null_label': NULL_LABEL, 'insert_after_local_positions': INSERT_AFTER,
            'bodies': positive_bodies, 'planted_used_map': [[k, v] for k, v in planted_map],
            'planted_witness': {'null_label': NULL_LABEL, 'starts': [0, 6],
                                'used_map': [[k, v] for k, v in planted_map]},
            'all_alternative_witnesses': alternatives,
            'witness_count': len(fast), 'fast_equals_literal_oracle': True,
        },
        'negatives': negative_receipts,
        'random_oracle': {'seed': SEED, 'case_count': TINY_CASES,
                          'fast_equals_literal_oracle_all_cases': True,
                          'total_witnesses': sum(x['witness_count'] for x in random_receipts),
                          'cases': random_receipts},
        'elapsed_seconds': elapsed,
    }


if __name__ == '__main__':
    print(json.dumps(controls(), sort_keys=True))
