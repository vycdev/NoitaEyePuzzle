#!/usr/bin/env python3
"""60 root receipts: direct weighted interval identities, no imported solver."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_all_affine_tablets_20261016'


def main():
    started = time.monotonic()
    models = {r['id']: r for r in json.loads((OUT / 'generated/MODELS.json').read_text(encoding='utf-8'))}
    trials = json.loads((OUT / 'TRIALS.json').read_text())
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    wire = json.loads(raw)['messages']['east1']['values'][1:]
    first, pairs = {}, []
    for t, C in enumerate(wire):
        if C in first:
            pairs.append((first[C] + 1, t + 1))
        else:
            first[C] = t
    unique, certs, term_count, ranks = set(), [], 0, Counter()
    for trial in trials:
        a, sid = trial['a'], trial['source']
        assert (a, sid) not in unique
        unique.add((a, sid))
        assert trial['status'] == 'IMPOSSIBLE_FORCED_ZERO_CUT'
        text = models[sid]['text']
        letters = ''.join(sorted(set(text)))
        forms, count = [], Counter()
        for t, ch in enumerate(text):
            count[ch] = (count[ch] + pow(a, t, 83)) % 83
            forms.append([count[c] for c in letters])
        rows = [[(x - y) % 83 for x, y in zip(forms[right - 1], forms[left - 1])]
                for left, right in pairs]
        basis = {}
        for j, row in enumerate(rows):
            row = list(row)
            weights = [int(j == k) for k in range(len(rows))]
            for pivot in sorted(basis):
                factor = row[pivot]
                brow, bw = basis[pivot]
                row = [(x - factor * y) % 83 for x, y in zip(row, brow)]
                weights = [(x - factor * y) % 83 for x, y in zip(weights, bw)]
            pivot = next((k for k, x in enumerate(row) if x), None)
            if pivot is not None:
                inv = pow(row[pivot], -1, 83)
                basis[pivot] = ([x * inv % 83 for x in row], [x * inv % 83 for x in weights])
        letter = trial['certificate']['letter']
        work = [int(ch == letter) for ch in letters]
        weights = [0] * len(rows)
        for pivot in sorted(basis):
            factor = work[pivot]
            row, bw = basis[pivot]
            work = [(x - factor * y) % 83 for x, y in zip(work, row)]
            weights = [(x + factor * y) % 83 for x, y in zip(weights, bw)]
        assert not any(work)
        # This final check uses literal source intervals and equal wire labels.
        summed, terms = Counter(), []
        for (left, right), w in zip(pairs, weights):
            if not w:
                continue
            assert wire[left - 1] == wire[right - 1]
            for k in range(left, right):
                summed[text[k]] += w * pow(a, k, 83)
            terms.append([left, right, w])
        assert all(summed[ch] % 83 == int(ch == letter) for ch in letters)
        term_count += len(terms)
        ranks[trial['observed_dimension']] += 1
        certs.append({'a': a, 'source': sid, 'zero': letter, 'terms': terms})
    assert len(trials) == 1944
    assert json.loads((OUT / 'READING_PACKET.json').read_text()) == []
    assert json.loads((OUT / 'generated/SURVIVORS.json').read_text()) == []
    assert json.loads((OUT / 'generated/TRACES.json').read_text()) == []
    target = OUT / 'CERTIFICATES.jsonl'
    assert not target.exists()
    target.write_bytes(('\n'.join(json.dumps(c, separators=(',', ':')) for c in certs) + '\n').encode())
    result = {'status': 'PASS', 'certificates': len(certs), 'weighted_interval_terms': term_count,
              'observed_dimensions': dict(ranks), 'proof_file_bytes': target.stat().st_size,
              'elapsed_seconds': time.monotonic() - started,
              'proof_format': 'Each term[left_c,right_c,w] uses equal wire labels; weighted source sum over zero-index k=left_c..right_c-1 of w*a^k*f_p[k] equals f_zero modulo83. Thus that nonzero action must be0.',
              'candidate_replays': 0, 'root_check_not_independent_Tier2_review': True,
              'reading_and_outputs_empty': True}
    p = OUT / 'ROOT_CHECK.json'
    assert not p.exists()
    p.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result))


if __name__ == '__main__':
    main()
