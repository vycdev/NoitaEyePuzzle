#!/usr/bin/env python3
"""69: exact consecutive-return condition for head feedback, any initial deck."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_head_feedback_returns_20261016'
WIRE = 'data/derived/messages.json'
PIN = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SIZES = (27, 30, 31, 34)
DEADLINE = datetime(2026, 10, 16, 13, 10, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, obj):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, indent=2) + '\n').encode())


def dist(a, b):
    d = (a - b) % 82
    return min(d, 82 - d)


def returns(wire):
    rows, last = [], {}
    for t, a in enumerate(wire):
        if a in last:
            s = last[a]; assert t > s + 1
            b = wire[t - 1]
            rows.append({'start_c': s + 1, 'first_after_c': s + 2,
                         'pre_return_c': t, 'end_c': t + 1, 'return_gap': t - s,
                         'start_label': a, 'pre_return_label': b,
                         'distance82': dist(a, b), 'ABA': t - s == 2,
                         'wholly_body': s >= 15})
        last[a] = t
    return rows


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, literal_checks, aba_checks, events = [], 0, 0, 0
    for seed, n, v in zip(range(69300, 69304), SIZES, (0, 27, 58, 81), strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D); initial = list(D)
        plain = [rng.randrange(n) for _ in range(20000)]
        ranks = [(p + v) % 82 for p in plain]; wire, positions = [], []
        for r in ranks:
            j = 1 + (D[0] + r) % 82; D[0], D[j] = D[j], D[0]
            wire.append(D[0]); positions.append(j)
        assert all(a != b for a, b in zip(wire, wire[1:]))
        D = list(initial); decoded = []
        for c in wire:
            h = D[0]; j = D.index(c); assert j
            p = (j - 1 - h - v) % 82; assert p < n
            decoded.append(p); D[0], D[j] = D[j], D[0]
        assert decoded == plain; events += len(wire)
        witnesses = returns(wire); assert any(w['ABA'] for w in witnesses)
        for witness in witnesses:
            s = witness['start_c'] - 1; u = witness['end_c'] - 1
            a, b = witness['start_label'], witness['pre_return_label']
            assert positions[s + 1] == positions[u]
            assert (ranks[u] - ranks[s + 1]) % 82 == (a - b) % 82
            assert witness['distance82'] <= n - 1
            literal_checks += 1
            aba_checks += witness['ABA']
        records.append({'seed': seed, 'N': n, 'offset': v, 'events': len(wire),
                        'literal_return_checks': len(witnesses),
                        'literal_ABA_checks': sum(w['ABA'] for w in witnesses), 'status': 'PASS'})
    assert dist(0, 82) == 0 and dist(0, 41) == 41
    palette = [(81 + p) % 82 for p in range(34)]
    assert max(dist(a, b) for a in palette for b in palette) == 33
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'controls': records,
                              'independent_roundtrip_events': events, 'literal_return_checks': literal_checks,
                              'literal_ABA_checks': aba_checks,
                              'boundary_checks': 3, 'input_payloads': [], 'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'PASS', 'timestamp': now(),
                              'source_SHA256': sha(Path(__file__).read_bytes()), 'actual_cap_seconds': 30})
    print((OUT / 'CONTROL.json').read_text())


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepare = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepare['status'] == 'PASS' and prepare['source_SHA256'] == sha(Path(__file__).read_bytes())
    start = time.monotonic(); raw = (ROOT / WIRE).read_bytes(); assert sha(raw) == PIN
    payload = json.loads(raw)['messages']; wires = {n: payload[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS
    witnesses = [{**row, 'message': name} for name, wire in wires.items() for row in returns(wire)]
    save(OUT / 'WITNESSES.json', witnesses)
    rows = []
    for n in SIZES:
        violating = [w for w in witnesses if w['distance82'] > n - 1]
        body_violating = [w for w in violating if w['wholly_body']]
        rows.append({'N': n, 'status': 'EXCLUDED_BY_BODY_RETURN' if body_violating else
                     'EXCLUDED_BY_FULL_TEXT_RETURN' if violating else 'NECESSARY_CONDITION_PASSES_ONLY',
                     'full_returns': len(witnesses), 'body_returns': sum(w['wholly_body'] for w in witnesses),
                     'full_ABA_windows': sum(w['ABA'] for w in witnesses),
                     'body_ABA_windows': sum(w['ABA'] and w['wholly_body'] for w in witnesses),
                     'full_ABA_violating': sum(w['ABA'] for w in violating),
                     'body_ABA_violating': sum(w['ABA'] for w in body_violating),
                     'full_violating': len(violating), 'body_violating': len(body_violating),
                     'certificate': body_violating[0] if body_violating else violating[0] if violating else None})
    assert time.monotonic() - start < 30
    save(OUT / 'RESULT.json', {'timestamp': now(), 'status': 'EXACT_NECESSARY_CONDITION_CHECK',
                             'elapsed_seconds': time.monotonic() - start,
                             'input': {'path': WIRE, 'bytes': len(raw), 'SHA256': sha(raw)},
                             'all_initial_decks_quantified': True, 'any_cyclic_offset_and_letter_order': True,
                             'inventory_rows': rows, 'plaintext_outputs': 0, 'source_or_crib_trials': 0,
                             'SIGNAL': False, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
