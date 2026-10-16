#!/usr/bin/env python3
"""Root check58: multiply saved gap certificates, without log tables/solver."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_keyword_book_affine_20261016'


def main():
    models = {r['id']: r for r in json.loads((OUT / 'generated/MODELS.json').read_text(encoding='utf-8'))}
    books = {r['word']: r['book'] for r in json.loads((OUT / 'BOOKS.json').read_text(encoding='utf-8'))}
    trials = json.loads((OUT / 'TRIALS.json').read_text(encoding='utf-8'))
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    wire = json.loads(raw)['messages']['east1']['values'][1:]
    unique, primes, conflicts, terms_checked = set(), Counter(), [], 0
    for trial in trials:
        key = (trial['word'], trial['model'])
        assert key not in unique
        unique.add(key)
        assert trial['status'] == 'LINEAR_CONTRADICTION'
        source = models[trial['model']]['text']
        B = books[trial['word']]
        reverse = {label: i for i, label in enumerate(B)}
        cert = trial['certificate']
        p = cert['prime']
        assert p in (2, 41)
        coeff, product = Counter(), 1
        for term in cert['terms']:
            j, w = term['equation'], term['weight']
            assert 0 <= j < 97 and 0 < w < p and term['event_c'] == j + 2
            assert term['wire_pair'] == wire[j:j + 2]
            gap = (reverse[wire[j + 1]] - reverse[wire[j]]) % 83
            assert gap != 0 and gap == term['latent_gap']
            for ch in source[:j + 1]:
                coeff[('a', ch)] += w
            coeff[('b', source[j + 1])] += w
            product = product * pow(gap, (82 // p) * w, 83) % 83
            terms_checked += 1
        assert all(value % p == 0 for value in coeff.values())
        assert product == cert['observed_gap_product'] and product != cert['required_gap_product'] == 1
        assert max(t['event_c'] for t in cert['terms']) == cert['first_conflict_c']
        primes[p] += 1
        conflicts.append(cert['first_conflict_c'])
    assert len(trials) == len(books) * len(models) == 160
    assert json.loads((OUT / 'generated/OUTPUTS.json').read_text()) == []
    assert json.loads((OUT / 'READING_PACKET.json').read_text()) == []
    result = {'time': datetime.now(timezone.utc).isoformat(), 'status': 'PASS',
              'root_check_not_independent_Tier2_review': True,
              'certificates': len(trials), 'certificate_terms': terms_checked,
              'fields': dict(primes), 'first_conflict_c_min_max': [min(conflicts), max(conflicts)],
              'verified_with': 'Direct source counts, pinned wire pairs, inverse keyword books and gap-product multiplication; no log table or linear solver',
              'new_candidate_trials': 0, 'outputs_and_reading_empty': True}
    target = OUT / 'ROOT_CHECK.json'
    assert not target.exists()
    target.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result))


if __name__ == '__main__':
    main()
