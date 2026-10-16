#!/usr/bin/env python3
"""59 root proof receipts: source count equalities force a nonzero cut to0."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_long_additive_tablets_20261016'


def main():
    models = {r['id']: r for r in json.loads((OUT / 'generated/MODELS.json').read_text(encoding='utf-8'))}
    trials = json.loads((OUT / 'TRIALS.json').read_text(encoding='utf-8'))
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    wire = json.loads(raw)['messages']['east1']['values'][1:]
    certificates = []
    for trial in trials:
        assert trial['status'] == 'IMPOSSIBLE_FORCED_ZERO_CUT'
        source = models[trial['source']]['text']
        letters = ''.join(sorted(set(source)))
        forms, count = [], Counter()
        for ch in source:
            count[ch] += 1
            forms.append([count[c] % 83 for c in letters])
        first, rows, pairs = {}, [], []
        for j, C in enumerate(wire):
            if C in first:
                i = first[C]
                rows.append([(a - b) % 83 for a, b in zip(forms[j], forms[i])])
                pairs.append((i + 1, j + 1))
            else:
                first[C] = j
        basis, width = {}, len(letters)
        for j, row in enumerate(rows):
            row = list(row)
            weight = [int(j == k) for k in range(len(rows))]
            for pivot in sorted(basis):
                factor = row[pivot]
                brow, bw = basis[pivot]
                row = [(a - factor * b) % 83 for a, b in zip(row, brow)]
                weight = [(a - factor * b) % 83 for a, b in zip(weight, bw)]
            pivot = next((k for k, a in enumerate(row) if a), None)
            if pivot is not None:
                inv = pow(row[pivot], -1, 83)
                basis[pivot] = ([a * inv % 83 for a in row], [a * inv % 83 for a in weight])
        letter = trial['certificate']['letter']
        target = [int(ch == letter) for ch in letters]
        work, weights = list(target), [0] * len(rows)
        for pivot in sorted(basis):
            factor = work[pivot]
            row, w = basis[pivot]
            work = [(a - factor * b) % 83 for a, b in zip(work, row)]
            weights = [(a + factor * b) % 83 for a, b in zip(weights, w)]
        assert not any(work)
        # Verify directly using plaintext interval counts, without rowspace helpers.
        product = Counter()
        terms = []
        for (left, right), weight in zip(pairs, weights):
            if not weight:
                continue
            assert wire[left - 1] == wire[right - 1]
            for ch in source[left:right]:
                product[ch] += weight
            terms.append({'first_c': left, 'repeat_c': right,
                          'card': wire[left - 1], 'weight_mod83': weight})
        assert all(product[ch] % 83 == int(ch == letter) for ch in letters)
        certificates.append({'source': trial['source'], 'forced_zero_letter': letter,
                             'modulus': 83, 'terms': terms,
                             'meaning': 'Weighted equal-card interval sums equal f_letter, hence f_letter=0'})
    assert len(certificates) == 23
    assert json.loads((OUT / 'READING_PACKET.json').read_text()) == []
    assert json.loads((OUT / 'generated/TRACES.json').read_text()) == []
    for name, obj in [('CERTIFICATES.json', certificates), ('ROOT_CHECK.json', {
            'status': 'PASS', 'certificates': len(certificates),
            'interval_terms': sum(len(c['terms']) for c in certificates),
            'verified_with': 'Direct weighted counts between equal-card events; no imported13 solver',
            'candidate_replays': 0, 'root_check_not_independent_Tier2_review': True,
            'outputs_and_reading_empty': True})]:
        target_path = OUT / name
        assert not target_path.exists()
        target_path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode())
    print(json.dumps({'status': 'PASS', 'certificates': len(certificates),
                      'interval_terms': sum(len(c['terms']) for c in certificates)}))


if __name__ == '__main__':
    main()
