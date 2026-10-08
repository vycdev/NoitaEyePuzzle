"""Finite proof-lemma controls for biased linear deck output; no Eye inputs."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/linear_deck_bias_v1'


def main():
    protocol_bytes = (OUT / 'PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    for path, expected in protocol['frozen_hashes'].items():
        if sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise RuntimeError('Frozen source/proof mismatch: ' + path)
    deadline = time.monotonic() + protocol['budget_seconds']
    digest = sha256()
    cases = 0

    def record(row):
        nonlocal cases
        cases += 1
        if cases > protocol['case_cap'] or time.monotonic() > deadline:
            raise RuntimeError('UNKNOWN: frozen proof-control budget exceeded')
        digest.update((json.dumps(row, separators=(',', ':')) + '\n').encode())

    n, p = 83, 101
    alphabet = range(n)
    ap_ratios = {p - 1, 2, pow(2, -1, p)}
    four_sizes, three_sizes = Counter(), Counter()
    for t in range(2, p):
        four = {(x + t * y) % p for x in range(4)
                for y in range(4) if x != y}
        assert len(four) >= 6
        three = {(q[1] + t * q[2]) % p for q in permutations(range(3))}
        assert len(three) == (4 if t in ap_ratios else 6)
        four_sizes[len(four)] += 1
        three_sizes[len(three)] += 1
        record(['normalized_blocks', t, sorted(four), sorted(three)])

    star_checks = 0
    for u, v in combinations(sorted(ap_ratios), 2):
        assert (u * pow(v, -1, p)) % p not in ap_ratios
        star_checks += 1
        record(['no_four_value_AP_star', u, v])

    # Every integer target in the claimed k-subset-sum interval has a witness.
    subset_witnesses = 0
    subset_image_sizes = Counter()
    for k in range(1, n):
        base = k * (k - 1) // 2
        image = set()
        for target in range(k * (n - k) + 1):
            m, r = divmod(target, k)
            y = [m] * (k - r) + [m + 1] * r
            x = [i + value for i, value in enumerate(y)]
            assert len(x) == len(set(x)) == k
            assert 0 <= x[0] <= x[-1] < n
            assert sum(x) == base + target
            image.add(sum(x) % p)
            subset_witnesses += 1
            record(['subset_witness', k, target, x])
        expected = 83 if k in (1, 82) else 101
        assert len(image) == expected
        subset_image_sizes[len(image)] += 1

    pair_sizes = Counter()
    minimum_ordinary_target_multiplicity = n * n
    for t in range(1, p):
        counts = [0] * p
        for x in alphabet:
            for y in alphabet:
                if x != y:
                    counts[(x + t * y) % p] += 1
        expected_image = set(range(1, p)) if t == p - 1 else set(range(p))
        assert {z for z, count in enumerate(counts) if count} == expected_image
        if t != p - 1:
            assert min(counts) >= 64
            minimum_ordinary_target_multiplicity = min(
                minimum_ordinary_target_multiplicity, min(counts))
        pair_sizes[len(expected_image)] += 1
        record(['off_diagonal_dense_pair', t, counts])

    inv = pow(n, -1, p)
    centered = {(x - 41) % p for x in alphabet}
    square_sum = sum(x * x for x in centered) % p
    assert square_sum == 71
    preserving_scales = [d for d in range(1, p)
                         if {d * x % p for x in centered} == centered]
    assert preserving_scales == [1, 100]
    record(['centered_interval', square_sum, preserving_scales])

    w = [j * inv % p for j in alphabet]
    plus = [(j + 1) % n for j in alphabet]
    minus = [(j - 1) % n for j in alphabet]
    coeff_plus = [(w[(j - 1) % n] - w[j]) % p for j in alphabet]
    coeff_minus = [(w[(j + 1) % n] - w[j]) % p for j in alphabet]
    assert Counter(coeff_plus) == Counter({74: 1, 73: 82})
    assert Counter(coeff_minus) == Counter({27: 1, 28: 82})
    assert coeff_plus[0] == 74 and coeff_minus[-1] == 27
    assert sum(coeff_plus) % p == sum(coeff_minus) % p == 0

    def step(q, action):
        after = [q[action[j]] for j in alphabet]
        c = (sum(w[j] * (after[j] - q[j]) for j in alphabet) + 41) % p
        return after, c

    witnesses = []
    for offset in alphabet:
        q = [(j + offset) % n for j in alphabet]
        after_plus, cp = step(q, plus)
        after_minus, cm = step(q, minus)
        assert cp == q[0] and cm == 82 - q[-1]
        back, cpm = step(after_plus, minus)
        back2, cmp = step(after_minus, plus)
        assert back == back2 == q
        assert cpm == 82 - cp and cmp == 82 - cm
        _, cpp = step(after_plus, plus)
        _, cmm = step(after_minus, minus)
        assert cpp != cp and cmm != cm
        if cp == cpm or cm == cmp:
            witnesses.append({'offset': offset, 'plus_then_minus': [cp, cpm],
                              'minus_then_plus': [cm, cmp]})
        record(['cycle_actions', offset, cp, cm, cpm, cmp, cpp, cmm])
    assert witnesses == [
        {'offset': 41, 'plus_then_minus': [41, 41], 'minus_then_plus': [42, 40]},
        {'offset': 42, 'plus_then_minus': [42, 40], 'minus_then_plus': [41, 41]}]

    result = {
        'status': 'PASS_FINITE_PROOF_CONTROLS_NOT_EYE_RECOVERY',
        'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'protocol_sha256': sha256(protocol_bytes).hexdigest(),
        'case_count': cases,
        'case_digest_sha256': digest.hexdigest(),
        'four_block_image_histogram': dict(sorted(four_sizes.items())),
        'three_block_image_histogram': dict(sorted(three_sizes.items())),
        'non_AP_star_checks': star_checks,
        'subset_sum_witnesses': subset_witnesses,
        'subset_sum_image_histogram': dict(sorted(subset_image_sizes.items())),
        'dense_pair_image_histogram': dict(sorted(pair_sizes.items())),
        'minimum_ordinary_target_multiplicity': minimum_ordinary_target_multiplicity,
        'centered_interval_square_sum': square_sum,
        'centered_interval_preserving_scales': preserving_scales,
        'positive_coefficient_counts': dict(sorted(Counter(coeff_plus).items())),
        'negative_coefficient_counts': dict(sorted(Counter(coeff_minus).items())),
        'adjacent_repeat_witnesses': witnesses,
        'actual_eye_input_access': False,
        'limits': 'Controls check proof lemmas and one explicit action boundary. They are not a permutation-key search, universal proof by enumeration, or planted-key recovery gate.'
    }
    output = OUT / 'RESULT.json'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'status': result['status'], 'case_count': cases,
                      'result_sha256': sha256(output.read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
