#!/usr/bin/env python3
"""68: complete keyword-book/head-label feedback transposition, no key fitting."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_head_feedback_swap_20261016'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
WORDS = ('LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DEADLINE = datetime(2026, 10, 16, 13, 0, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, obj):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def book(word):
    word = unicodedata.normalize('NFC', word).upper()
    return list(dict.fromkeys([ord(ch) % 83 for ch in word] + list(range(83))))


def encrypt(text, initial, alphabet):
    D = list(initial); wire = []; states = []
    for ch in text:
        p = alphabet.index(ch); h = D[0]; j = 1 + (h + p) % 82
        D[0], D[j] = D[j], D[0]
        wire.append(D[0]); states.append((j, tuple(D)))
    return wire, states


def decrypt(wire, initial, alphabet, keep_states=False):
    D = list(initial); positions = [0] * 83
    for j, c in enumerate(D):
        positions[c] = j
    text, states = [], []
    for t, c in enumerate(wire):
        h = D[0]; j = positions[c]
        if j == 0:
            return {'status': 'HEAD_REPEAT', 'invalid_at_c': t + 1, 'text': ''.join(text), 'states': states}
        p = (j - 1 - h) % 82
        if p >= len(alphabet):
            return {'status': 'OUTSIDE_ALPHABET', 'invalid_at_c': t + 1, 'index': p,
                    'text': ''.join(text), 'states': states}
        text.append(alphabet[p])
        # Independent position-map update and explicit cards, no encoder call.
        D[j] = h; D[0] = c; positions[h] = j; positions[c] = 0
        if keep_states:
            states.append((j, tuple(D)))
    return {'status': 'COMPLETE', 'text': ''.join(text), 'states': states}


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records = []; checked_events = 0; all_pass = True
    for seed, (aid, alphabet), source in zip(range(68300, 68304), ALPHABETS.items(), models[:4], strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D)
        if seed in (68300, 68301):
            head = 0 if seed == 68300 else 82; at = D.index(head)
            D[0], D[at] = D[at], D[0]
        crib = source['text']; assert len(crib) == 98
        tail = 'THESE ARE THE SECRETS' * 2
        if ' ' not in crib:
            tail = tail.replace(' ', '')
        samples = (crib + tail, crib[:24] + tail,
                   ''.join(rng.choice(alphabet) for _ in range(20000)))
        totals, longest, coverage, correct, emitted = 0, 0, 0, True, []
        for i, text in enumerate(samples):
            wire, states = encrypt(text, D, alphabet)
            decoded = decrypt(wire, D, alphabet, True)
            same = decoded['status'] == 'COMPLETE' and decoded['text'] == text and decoded['states'] == states
            same = same and all(a != b for a, b in zip(wire, wire[1:]))
            correct = correct and same; checked_events += len(text)
            emitted.append(wire)
            if i < 2:
                novel = decoded['text'][98 if i == 0 else 24:]
                totals += len(novel); longest = max(longest, len(novel))
                assert novel == tail
            else:
                coverage = len(set(wire))
        assert emitted[0][:24] == emitted[1][:24]
        useful = totals >= 24 and longest >= 12
        passed = correct and coverage == 83 and useful
        all_pass = all_pass and passed
        records.append({'seed': seed, 'inventory': aid, 'source': source['id'], 'initial_head': D[0],
                        'known_key_correctness': 'PASS' if correct else 'FAIL',
                        'random_text_characters': 20000, 'coverage': coverage,
                        'no_adjacent_repeats': correct, 'uncribbed_characters': totals,
                        'longest_uncribbed_span': longest, 'usefulness_pass': useful,
                        'all_checks_pass': passed, 'full_or_blind_fitted_gate_credit': 0})
    status = 'PASS' if all_pass else 'FAIL_DO_NOT_RUN_EYE'
    save(OUT / 'CONTROL.json', {'status': status, 'timestamp': now(), 'inputs': inputs, 'controls': records,
                              'independent_state_events': checked_events,
                              'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': status, 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'source_models': [m['id'] for m in models], 'nominal_complete_keys': 8 * 83 * 4,
                              'actual_cap_seconds': 300, 'framing': 'c0metadata/c1text/header15carry/commonreset'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    inputs = []; models = json.loads(load(PACK, inputs))
    payload = json.loads(load(WIRE, inputs))['messages']; wires = {n: payload[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS
    books = {}; aliases = []
    for word in WORDS:
        B = book(word); assert sorted(B) == list(range(83))
        for rho in range(83):
            D = tuple(B[rho:] + B[:rho])
            if D in books:
                aliases.append({'word': word, 'rho': rho, 'same_as': books[D]})
            else:
                books[D] = {'word': word, 'rho': rho}
    rows, bulk, full, spans = [], [], [], set(); start = time.monotonic(); capped = False
    for D, key in books.items():
        if time.monotonic() - start >= 300 or datetime.now(timezone.utc) >= DEADLINE:
            capped = True; break
        for aid, alphabet in ALPHABETS.items():
            first = decrypt(wires['east1'], D, alphabet)
            row = {**key, 'inventory': aid, 'E1_status': first['status'],
                   'valid_E1_characters': len(first['text']), 'invalid_at_c': first.get('invalid_at_c')}
            if first['text']:
                spans.add(first['text'])
            bulk.append({**key, 'inventory': aid, 'message': 'east1', **first})
            if first['status'] == 'COMPLETE':
                matches = [m['id'] for m in models if first['text'] == m['text']]
                row['source_matches'] = matches; decoded_all = {'east1': first['text']}
                all_complete = True
                for name in NAMES[1:]:
                    decoded = decrypt(wires[name], D, alphabet)
                    bulk.append({**key, 'inventory': aid, 'message': name, **decoded})
                    all_complete = all_complete and decoded['status'] == 'COMPLETE'
                    if decoded['text']:
                        spans.add(decoded['text'])
                    if decoded['status'] == 'COMPLETE':
                        decoded_all[name] = decoded['text']
                if all_complete:
                    for name, text in decoded_all.items():
                        replay, _ = encrypt(text, D, alphabet); assert replay == wires[name]
                    full.append({**key, 'inventory': aid, 'plaintexts': decoded_all,
                                 'ordinary_full_reencryptions': 9})
            rows.append(row)
    save(OUT / 'TRIALS.json', rows)
    save(OUT / 'DIAGNOSTIC_PREFIXES.json', sorted(spans))
    bulk_path = OUT / 'generated/ALL_DIAGNOSTICS.json.gz'
    bulk_path.write_bytes(gzip.compress(json.dumps(bulk, ensure_ascii=False).encode(), mtime=0))
    histogram = Counter(r['invalid_at_c'] for r in rows if r['invalid_at_c'] is not None)
    save(OUT / 'RESULT.json', {'status': 'CAPPED_INCOMPLETE' if capped else 'READING_PENDING',
                             'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'nominal_complete_keys': 2656, 'distinct_initial_books': len(books), 'aliases': aliases,
                             'tested_complete_keys': len(rows), 'E1_complete': sum(r['E1_status'] == 'COMPLETE' for r in rows),
                             'allnine_complete': full, 'failure_at_c': dict(sorted(histogram.items())),
                             'distinct_diagnostic_strings': len(spans), 'diagnostic_characters': sum(map(len, spans)),
                             'longest_diagnostic': max(map(len, spans), default=0),
                             'full_or_blind_fitted_gate_credit': 0, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
