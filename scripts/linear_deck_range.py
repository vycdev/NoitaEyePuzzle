"""Exact synthetic controls for raw linear deck differences; no Eye inputs."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/linear_deck_range_v1'


def parity(q):
    return sum(q[i] > q[j] for i in range(len(q))
               for j in range(i + 1, len(q))) % 2


def dot(a, q, p):
    return sum(x * y for x, y in zip(a, q)) % p


def main():
    protocol_bytes = (OUT / 'PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    for path, expected in protocol['frozen_hashes'].items():
        if sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise RuntimeError('Frozen input mismatch: ' + path)
    deadline = time.monotonic() + protocol['budget_seconds']
    digest = sha256()
    groups = []
    total = 0
    for n, p in protocol['small_cases']:
        decks = [(q, parity(q)) for q in permutations(range(n))]
        alphabet = set(range(n))
        symmetric_alphabet = alphabet & {-x % p for x in alphabet}
        assert len(symmetric_alphabet) == max(1, 2 * n - p)
        counts = Counter()
        size_histogram = Counter()
        for head in product(range(p), repeat=n - 1):
            if time.monotonic() > deadline or total >= protocol['case_cap']:
                raise RuntimeError('UNKNOWN: frozen control budget exceeded')
            a = head + ((-sum(head)) % p,)
            total += 1
            images = [set(), set()]
            for q, sign in decks:
                images[sign].add(dot(a, q, p))
            full = images[0] | images[1]
            assert full == {-x % p for x in full}
            if any(a):
                assert len(full) >= n
                assert not full <= alphabet
                counts['nonzero_rejected_by_raw_range'] += 1
            else:
                assert full == {0}
                counts['zero_admitted'] += 1
            if len(set(a)) < n:
                assert images[0] == images[1] == full
                counts['repeated_coefficient_parity_checks'] += 1
            else:
                counts['all_distinct_parity_cases_not_claimed'] += 1
            size_histogram[len(full)] += 1
            digest.update((json.dumps([n, p, a, sorted(images[0]),
                                      sorted(images[1])], separators=(',', ':'))
                           + '\n').encode())
        groups.append({'n': n, 'prime': p, 'coefficient_vectors': p ** (n - 1),
                       'counts': dict(sorted(counts.items())),
                       'image_size_histogram': dict(sorted(size_histogram.items()))})

    n, p = 83, 101
    inv = pow(n, -1, p)
    w = tuple(j * inv % p for j in range(n))
    t = tuple((j + 1) % n for j in range(n))
    difference = tuple((w[(j - 1) % n] - w[j]) % p for j in range(n))
    assert sum(difference) % p == 0
    assert difference == tuple(((j == 0) - inv) % p for j in range(n))
    raw, biased = [], []
    for k in range(n):
        q = tuple((j + k) % n for j in range(n))
        after = tuple(q[t[j]] for j in range(n))
        direct = (dot(w, after, p) - dot(w, q, p)) % p
        assert direct == dot(difference, q, p) == (q[0] - 41) % p
        raw.append(direct)
        biased.append((direct + 41) % p)
    assert len(set(raw)) == 83 and set(biased) == set(range(83))
    assert all(biased[j] != biased[(j + 1) % n] for j in range(n))
    assert (sum(biased) - sum(raw) - n * 41) % p == 0
    numeric = {
        'inverse83_mod101': inv,
        'symmetric_raw_alphabet_size': len(set(range(n)) & {-x % p for x in range(n)}),
        'sharp_bound_example_image_size': len(set(raw)),
        'sharp_bound_example_outside_raw_alphabet': sorted(set(raw) - set(range(n))),
        'bias41_escape_covers_raw_alphabet': True,
        'bias41_escape_no_adjacent_repeats_in_closed_cycle': True,
        'bias41_checksum_shift_for_length83': n * 41 % p,
        'interpretation': 'Bias changes checksum sums; this is not an Eye encoder.'
    }
    result = {
        'status': 'PASS_SYNTHETIC_CONTROLS_NOT_UNIVERSAL_PROOF',
        'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'protocol_sha256': sha256(protocol_bytes).hexdigest(),
        'small_case_count': total,
        'groups': groups,
        'small_case_digest_sha256': digest.hexdigest(),
        'numeric83': numeric,
        'actual_eye_input_access': False,
        'limits': 'Universal result follows from the cited theorem and proof. No generic A83 claim, nonlinear-potential exclusion, or key-recovery validation.'
    }
    (OUT / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n',
                                     encoding='utf-8', newline='\n')
    print(json.dumps({'status': result['status'], 'small_case_count': total,
                      'result_sha256': sha256((OUT / 'RESULT.json').read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
