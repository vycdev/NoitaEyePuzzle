"""Independently verify the finite witness that defeats a pair-only screen."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
Q = [18, 21, 26, 33, 35, 41, 48, 59, 60, 64, 69]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    peer = ROOT / 'results/offset_multibody_bound_v1/RESULT_attempt02.json'
    save('ROTOR_REVIEW_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': sha(Path(__file__).read_bytes()),
        'peer_sha256': sha(peer.read_bytes()), 'fixed_witness': Q,
        'positive_count': 20, 'seed': 10062177, 'lengths': LENGTHS,
        'scope': 'Exact finite algebraic witness plus separately constructed physical positives; no Eye input.',
    })
    difference = {(a-b) % 83 for a in Q for b in Q}
    assert len(Q) == len(set(Q)) == 11 and difference == set(range(83))
    recorded = json.loads(peer.read_bytes())
    assert recorded['difference_basis'] == Q and len(recorded['difference_witnesses']) == 83
    for d, (a, b) in enumerate(recorded['difference_witnesses']):
        assert a in Q and b in Q and (a-b) % 83 == d
    # A simple independent 14-point construction also covers all residues.
    elementary = list(range(9)) + [9, 18, 27, 36, 45]
    assert {(a-b) % 83 for a in elementary for b in elementary} == set(range(83))
    rng = random.Random(10062177)
    total_pairs = 0
    for _ in range(20):
        x = list(range(83))
        rng.shuffle(x)
        inverse = {coordinate: label for label, coordinate in enumerate(x)}
        support = rng.sample(range(83), 24)
        offsets = [rng.randrange(83) for _ in LENGTHS]
        for length, offset in zip(LENGTHS, offsets):
            symbols = [rng.randrange(24) for _ in range(length)]
            cipher = [inverse[(i+offset+support[p]) % 83] for i, p in enumerate(symbols)]
            assert all(x[c] == (i+offset+support[p]) % 83 for i, (c, p) in enumerate(zip(cipher, symbols)))
            genuine_differences = {(a-b) % 83 for a in support for b in support}
            for i in range(length):
                for j in range(i):
                    if cipher[i] == cipher[j]:
                        assert (i-j) % 83 in genuine_differences
                        assert (i-j) % 83 in difference
                        total_pairs += 1
    save('ROTOR_REVIEW_RESULT.json', {
        'status': 'PASS', 'difference_basis': Q, 'coverage': 83, 'explicit_witnesses_checked': 83,
        'independent_simple_basis': elementary, 'valid_bijective_positives': 20,
        'repeated_label_pairs_checked': total_pairs,
        'conclusion': 'Every possible observed pair difference is allowed by an 11-element Q. The necessary condition that all within-body repeated-label phase differences lie in Q-Q cannot exclude any stream at K<=30.',
        'scope_limit': 'The real model also requires common label coordinates, distinct x values, shared Q, and consistent body offsets. Those discarded constraints may discriminate; this is a limit of the relaxation, not a rotor-family exclusion.',
        'producer_corrections': 'v1 checked plaintext rather than ciphertext and did not guarantee image24. Corrected controls are separate; this root witness check does not depend on the invalid positive.',
        'new_eye_input_access': False,
    })
    print('ROTOR_PAIR_RELAXATION_POWER_LIMIT_VERIFIED')


if __name__ == '__main__':
    main()
