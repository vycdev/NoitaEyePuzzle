#!/usr/bin/env python3
"""71: complete small-alphabet fourcycle action bank, one word + derived v."""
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
OUT = ROOT / 'results/tier1_three_card_pockets_20261016'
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
MASKS = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 13, 30, tzinfo=timezone.utc)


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


def slots(p, v):
    return tuple(1 + (3 * p + v + d) % 82 for d in range(3))


def encrypt(text, initial, alphabet, v):
    D = list(initial); wire, states = [], []
    for ch in text:
        j, k, l = slots(alphabet.index(ch), v)
        wire.append(D[j]); D[0], D[j], D[k], D[l] = D[j], D[k], D[l], D[0]
        states.append(tuple(D))
    return wire, states


def decrypt(wire, initial, alphabet, v, keep_states=False):
    D = list(initial); text, states = [], []
    for t, c in enumerate(wire):
        j = D.index(c)
        if j == 0:
            return {'status': 'HEAD_REPEAT', 'invalid_at_c': t + 1, 'text': ''.join(text), 'states': states}
        p = 55 * (j - 1 - v) % 82
        if p >= len(alphabet):
            return {'status': 'OUTSIDE_ALPHABET', 'invalid_at_c': t + 1, 'index': p,
                    'text': ''.join(text), 'states': states}
        k, l = 1 + j % 82, 1 + (j + 1) % 82
        # Independent adjacent pair swaps on the four selected slots.
        D[0], D[j] = D[j], D[0]
        D[j], D[k] = D[k], D[j]
        D[k], D[l] = D[l], D[k]
        text.append(alphabet[p])
        if keep_states:
            states.append(tuple(D))
    return {'status': 'COMPLETE', 'text': ''.join(text), 'states': states}


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, events, aba_checks = [], 0, 0
    for seed, (aid, alphabet), source in zip(range(71300, 71304), ALPHABETS.items(), models[:4], strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D); v = rng.randrange(82)
        crib = source['text']; tail = 'THESE ARE THE SECRETS' * 2
        samples = (crib + tail, crib[:24] + tail, ''.join(rng.choice(alphabet) for _ in range(20000)))
        outputs = []; novel = 0; coverage = None; fixture_aba = 0
        for i, text in enumerate(samples):
            wire, states = encrypt(text, D, alphabet, v); outputs.append(wire)
            assert (D.index(wire[0]) - 1 - 3 * alphabet.index(text[0])) % 82 == v
            decoded = decrypt(wire, D, alphabet, v, True)
            assert decoded['status'] == 'COMPLETE' and decoded['text'] == text and decoded['states'] == states
            assert all(a != b for a, b in zip(wire, wire[1:]))
            events += len(text)
            if i < 2:
                assert decoded['text'][98 if i == 0 else 24:] == tail
                novel += len(tail)
            else:
                touched = {0} | {q for p in range(len(alphabet)) for q in slots(p, v)}
                assert len(touched) == 1 + min(3 * len(alphabet), 82)
                coverage = len(set(wire)); assert coverage == len(touched)
            for t in range(len(wire) - 2):
                if wire[t] == wire[t + 2]:
                    p, q = alphabet.index(text[t + 1]), alphabet.index(text[t + 2])
                    assert (q - p) % 82 == 28
                    fixture_aba += 1
            assert all(wire[t:t + 2] != wire[t + 2:t + 4] for t in range(len(wire) - 3))
        assert outputs[0][:24] == outputs[1][:24]
        aba_checks += fixture_aba
        records.append({'seed': seed, 'inventory': aid, 'v': v, 'source': source['id'],
                        'random_coverage': coverage, 'expected_coverage': 82 if aid == 'EN27' else 83,
                        'uncribbed_tail_characters': novel, 'literal_ABA_checks': fixture_aba,
                        'status': 'PASS', 'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs, 'controls': records,
                              'independent_state_events': events, 'literal_ABA_checks': aba_checks,
                              'first_symbol_scalar_checks': 12,
                              'ABAB_windows_absent': True, 'EN27_max_labels': 82,
                              'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'PASS', 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'words': list(WORDS), 'source_models': [m['id'] for m in models],
                              'actual_cap_seconds': 300, 'EN27_combinations_precluded': 8 * len(models),
                              'framing': 'c0metadata/c1text/header15carry/commonreset'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    inputs = []; models = json.loads(load(PACK, inputs))
    payload = json.loads(load(WIRE, inputs))['messages']; wires = {n: payload[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS and all(w[0] == 66 for w in wires.values())
    assert set(c for w in wires.values() for c in w) == set(range(83))
    start = time.monotonic(); rows, keys, continuations, spans = [], {}, [], set()
    for word in WORDS:
        D = book(word); first_j = D.index(66)
        assert sorted(D) == list(range(83))
        for source in models:
            for aid, alphabet in ALPHABETS.items():
                assert set(source['text']) <= set(alphabet)
                if aid == 'EN27':
                    continue
                assert time.monotonic() - start < 300 and datetime.now(timezone.utc) < DEADLINE
                if first_j == 0:
                    rows.append({'word': word, 'source': source['id'], 'inventory': aid, 'status': 'FIRST_HEAD_UNREADABLE'})
                    continue
                v = (first_j - 1 - 3 * alphabet.index(source['text'][0])) % 82
                key_id = (word, aid, v)
                if key_id not in keys:
                    decoded = decrypt(wires['east1'], D, alphabet, v)
                    keys[key_id] = {'word': word, 'inventory': aid, 'v': v, **decoded}
                    if decoded['text']:
                        spans.add(decoded['text'])
                decoded = keys[key_id]
                conflict = next((t + 1 for t, (a, b) in enumerate(zip(decoded['text'], source['text'])) if a != b), None)
                matched = conflict is None and decoded['status'] == 'COMPLETE' and decoded['text'] == source['text']
                rows.append({'word': word, 'source': source['id'], 'inventory': aid, 'v': v,
                             'status': 'SOURCE_FIT' if matched else 'CRIB_CONFLICT' if conflict else decoded['status'],
                             'source_conflict_at_c': conflict, 'invalid_at_c': decoded.get('invalid_at_c')})
                if not matched:
                    continue
                records = []
                for i, name in enumerate(NAMES):
                    later = decrypt(wires[name], D, alphabet, v)
                    body = later['text'][MASKS[i]:]
                    if body:
                        spans.add(body)
                    row = {'word': word, 'inventory': aid, 'v': v, 'source': source['id'], 'message': name,
                           'status': later['status'], 'text': later['text'], 'novel_body': body}
                    if later['status'] == 'COMPLETE':
                        replay, _ = encrypt(later['text'], D, alphabet, v); assert replay == wires[name]
                        row['ordinary_reencryptions'] = 1
                    records.append(row)
                by_name = {r['message']: r['text'] for r in records}
                assert by_name['west1'][:24] == by_name['east1'][:24] == by_name['east2'][:24]
                assert by_name['east4'][:20] == by_name['west4'][:20] == by_name['east5'][:20]
                continuations.extend(records)
    save(OUT / 'TRIALS.json', rows)
    save(OUT / 'KEY_DIAGNOSTICS.json', list(keys.values()))
    save(OUT / 'READING_SPANS.json', sorted(spans))
    bulk = OUT / 'generated/CONTINUATIONS.json.gz'; bulk.write_bytes(gzip.compress(json.dumps(continuations, ensure_ascii=False).encode(), mtime=0))
    summaries = []
    for word in WORDS:
        for aid in ALPHABETS:
            selected = [r for r in rows if r['word'] == word and r['inventory'] == aid]
            summaries.append({'word': word, 'inventory': aid, 'nominal_source_combinations': len(models),
                              'actual_source_checks': len(selected), 'status_counts': dict(Counter(r['status'] for r in selected)),
                              'precluded_by_82_label_bound': len(models) if aid == 'EN27' else 0})
    save(OUT / 'KEY_PAIRS.json', summaries)
    save(OUT / 'RESULT.json', {'status': 'READING_PENDING', 'timestamp': now(),
                             'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'nominal_combinations': 8 * 24 * 4, 'EN27_precluded': 8 * 24,
                             'actual_source_checks': len(rows), 'distinct_complete_keys_tested': len(keys),
                             'source_fits': sum(r['status'] == 'SOURCE_FIT' for r in rows),
                             'continuation_arrays': len(continuations), 'distinct_strings': len(spans),
                             'string_characters': sum(map(len, spans)), 'longest_string': max(map(len, spans), default=0),
                             'full_or_blind_fitted_gate_credit': 0, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
