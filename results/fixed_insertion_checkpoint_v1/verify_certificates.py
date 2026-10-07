"""Multiply every independent rejection certificate; no elimination imports."""
import base64
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SCREEN = ROOT / 'results/fixed_insertion_finnish_screen_v2'
CERT = ROOT / 'results/fixed_insertion_finnish_certificate_v1/attempt_04'
POOL = ROOT / 'results/fixed_insertion_source_pool_v1'
POLICIES = ['finnish_letters', 'finnish_spaces', 'folded_ascii_letters', 'folded_ascii_spaces']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    paths = [Path(__file__), SCREEN / 'EVENTS.json', SCREEN / 'KERNELS.json',
             SCREEN / 'STARTED.json', SCREEN / 'RESULT.json', SCREEN / 'SOURCE_VERIFICATION.json',
             CERT / 'CERTIFICATES.json', CERT / 'RESULT.json', CERT / 'verify_certificates.py',
             ROOT / 'results/fixed_insertion_exact_v2/RESULT.json',
             ROOT / 'results/fixed_insertion_oracle_v2/VERDICTS.json']
    paths += [SCREEN / (p + '_verdicts.json') for p in POLICIES]
    paths += [POOL / (p + '_triples.json') for p in POLICIES]
    pins = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins,
         'scope': 'Every saved modular certificate and complete source offset coverage. No actual snapshot, raw book, private fixture, or ninth read.',
         'method': 'Direct dense integer weighted sum of original coefficient-difference rows, reduced mod3. Require exactly one nonzero coordinate equal1. No imported gate/solver/eliminator.'})
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins})
    document = load(SCREEN / 'EVENTS.json')
    events, n = document['events'], document['dimension']
    assert n == 82 and len(events) == 144
    assert all(len(e['coefficients']) == n and 2*e['constant_L'] + sum(e['coefficients']) == 82 for e in events)
    kernels = load(SCREEN / 'KERNELS.json')
    certs = load(CERT / 'CERTIFICATES.json')
    assert [k['id'] for k in kernels] == list(range(len(kernels)))
    assert sorted(c['id'] for c in certs) == list(range(len(kernels)))
    weight_counts, coordinates = Counter(), Counter()
    for cert in certs:
        entry = kernels[cert['id']]
        pattern = base64.b64decode(entry['pattern_base64'], validate=True)
        assert len(pattern) == len(events)
        previous = {}
        pairs = []
        for i, char in enumerate(pattern):
            if char in previous:
                pairs.append((i, previous[char]))
            else:
                previous[char] = i
        total = [0] * n
        assert len({r for r, _ in cert['weights']}) == len(cert['weights'])
        for row, multiplier in cert['weights']:
            assert type(row) is int and 0 <= row < len(pairs) and multiplier in (1, 2)
            a, b = pairs[row]
            for col in range(n):
                total[col] += multiplier * (events[a]['coefficients'][col] - events[b]['coefficients'][col])
        expected = [0] * n
        assert type(cert['coordinate']) is int and 0 <= cert['coordinate'] < n
        expected[cert['coordinate']] = 1
        assert [v % 3 for v in total] == expected, cert['id']
        assert entry['verdict']['status'] == 'EXCLUDED'
        weight_counts[len(cert['weights'])] += 1
        coordinates[cert['coordinate']] += 1
    covered = set()
    policies = []
    for name in POLICIES:
        cases = load(SCREEN / (name + '_verdicts.json'))
        pool = load(POOL / (name + '_triples.json'))
        assert sorted([c[:3] for c in cases]) == sorted(pool)
        assert len({tuple(c[:3]) for c in cases}) == len(cases)
        assert all(0 <= c[3] < len(kernels) for c in cases)
        covered.update(c[3] for c in cases)
        policies.append({'policy': name, 'complete_offset_triples_certified': len(cases)})
    assert covered == set(range(len(kernels)))
    exact = load(ROOT / 'results/fixed_insertion_exact_v2/RESULT.json')
    oracle = load(ROOT / 'results/fixed_insertion_oracle_v2/VERDICTS.json')
    assert exact['status'] == 'PASS_SCOPED_CONTROLS'
    assert oracle['unknown_count'] == 0 and not oracle['false_matches'] and not oracle['false_exclusions']
    assert sum(exact['tiny_counts'].values()) + oracle['comparison_count'] == 17149
    frozen_source_pins = load(SCREEN / 'STARTED.json')['pins']
    for rel, expected_sha in frozen_source_pins.items():
        assert sha(ROOT / rel) == expected_sha, rel
    for p in paths:
        assert sha(p) == pins[p.relative_to(ROOT).as_posix()]
    save('RESULT.json', {'status': 'PASS_INDEPENDENT_CERTIFICATE_REPLAY', 'goal': 'ACTIVE_UNSOLVED',
         'pins': pins, 'integer_row_combinations_checked': len(certs),
         'total_source_offset_triples_certified': sum(p['complete_offset_triples_certified'] for p in policies),
         'policies': policies, 'certificate_length_histogram': dict(weight_counts),
         'forced_zero_coordinate_histogram': dict(coordinates),
         'exact_tiny_oracle_comparisons': 17149, 'saved_positive_controls_recovered': exact['saved_positive_cases'],
         'control_events_decoded_per_solver': exact['events_decoded_per_solver'],
         'frozen_screen_pins_rechecked': len(frozen_source_pins),
         'conclusion': 'All four complete finite source pools are excluded under the frozen fixed-insertion/common-reset/injective-rank/forward-marker-omitted first-trio model. Broader mechanism, other texts, other framing and unknown content remain open. No verified Eye plaintext.'})
    print(json.dumps({'certificates': len(certs), 'offset_triples': sum(p['complete_offset_triples_certified'] for p in policies), 'status': 'PASS'}))


if __name__ == '__main__':
    main()
