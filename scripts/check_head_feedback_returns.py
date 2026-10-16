#!/usr/bin/env python3
"""Independent per-card occurrence-list census for69; no cipher/key search."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_head_feedback_returns_20261016'
raw = (ROOT / 'data/derived/messages.json').read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
payload = json.loads(raw)['messages']
stored = json.loads((OUT / 'WITNESSES.json').read_bytes())
result = json.loads((OUT / 'RESULT.json').read_bytes())
compiled = []
for name in ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5'):
    wire = payload[name]['values'][1:]
    for card in range(83):
        occurrences = [t for t, c in enumerate(wire) if c == card]
        for s, u in zip(occurrences, occurrences[1:]):
            assert u > s + 1 and all(c != card for c in wire[s + 1:u])
            before = wire[u - 1]; signed = (card - before) % 82
            compiled.append({'start_c': s + 1, 'first_after_c': s + 2,
                             'pre_return_c': u, 'end_c': u + 1, 'return_gap': u - s,
                             'start_label': card, 'pre_return_label': before,
                             'distance82': min(signed, 82 - signed), 'ABA': u - s == 2,
                             'wholly_body': s >= 15, 'message': name})
key = lambda r: (r['message'], r['end_c'])
assert sorted(compiled, key=key) == sorted(stored, key=key)
for row in result['inventory_rows']:
    bad = [w for w in compiled if w['distance82'] >= row['N']]
    body = [w for w in bad if w['wholly_body']]
    assert len(bad) == row['full_violating'] and len(body) == row['body_violating']
    assert row['certificate'] in body
    assert len(compiled) == row['full_returns']
    assert sum(w['wholly_body'] for w in compiled) == row['body_returns']
for name, first, expected in [('east3', 27, [13, 60, 13]), ('west3', 76, [37, 0, 37])]:
    assert payload[name]['values'][first:first + 3] == expected
    assert min((expected[0] - expected[1]) % 82, (expected[1] - expected[0]) % 82) > 33
receipt = {'status': 'PASS', 'independent_method': 'Per-card complete occurrence lists; adjacent pairs, not producer last-occurrence loop',
           'all_return_witnesses_checked': len(compiled),
           'body_return_witnesses_checked': sum(w['wholly_body'] for w in compiled),
           'ABA_witnesses_checked': sum(w['ABA'] for w in compiled),
           'explicit_max_inventory_ABA_certificates': 2,
           'source_SHA256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'no_keys_or_plaintext_fitted': True}
path = OUT / 'ROOT_CHECK.json'; assert not path.exists()
path.write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
print(json.dumps(receipt, indent=2))
