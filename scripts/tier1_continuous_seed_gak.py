#!/usr/bin/env python3
"""70: one literal continuous RNG expansion, complete D/Q and forced cut meanings."""
import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_continuous_seed_gak_20261016'
CRC_LIB = 'scripts/tier1_seeded_dictionary_deck.py'
BOOK_LIB = 'scripts/tier1_lore_prefix_cuts.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {CRC_LIB: '24e52b13e83c0b9f5b5dc792459e1e702e0b640e12a2ea3473c4b7793b24b1f6',
        BOOK_LIB: 'fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MASKS = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 13, 20, tzinfo=timezone.utc)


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


def library(inputs):
    env = {'math': math}
    for path, names in ((CRC_LIB, {'crc_bzip2', 'crc_oracle', 'removal_oracle'}),
                        (BOOK_LIB, {'seeded_book'})):
        tree = ast.parse(load(path, inputs).decode('utf-8-sig'))
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        assert {n.name for n in nodes} == names
        exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), path + ':pure70', 'exec'), env)
    return env


def removal(pool, state):
    pool = list(pool); values, trace = [], []
    while pool:
        state = 16807 * state % 2147483647
        index = -int(float(len(pool)) * (float(state) * -4.656612875e-10))
        assert 0 <= index < len(pool)
        label = pool.pop(index); values.append(label)
        trace.append({'size': len(pool) + 1, 'state': state, 'index': index, 'label': label})
    return values, state, trace


def key(lib):
    raw = b'lumikki'; crc = lib['crc_bzip2'](raw); assert crc == lib['crc_oracle'](raw)
    assert lib['crc_bzip2'](b'123456789') == lib['crc_oracle'](b'123456789') == 0xFC891918
    seed = 1 + crc % 2147483646
    D, mid, first = removal(range(83), seed)
    tail, end, second = removal(range(1, 83), mid); Q = [0] + tail
    old, old_mid = lib['seeded_book'](seed); assert D == old and mid == old_mid
    oracle_D, oracle_mid, oracle_first = lib['removal_oracle'](list(range(83)), seed)
    oracle_T, oracle_end, oracle_second = lib['removal_oracle'](list(range(1, 83)), oracle_mid)
    assert D == list(oracle_D) and Q == [0] + list(oracle_T) and end == oracle_end
    assert first == oracle_first and second == oracle_second
    assert len(first) + len(second) == 165 and first[-1]['size'] == second[-1]['size'] == 1
    assert sorted(D) == sorted(Q) == list(range(83)) and Q[0] == 0
    assert Q != [0] + [c for c in D if c != 0] and D != list(range(83))
    return {'literal': raw.decode(), 'UTF8_hex': raw.hex(), 'CRC32_BZIP2': crc, 'seed': seed,
            'after_D_state': mid, 'after_Q_state': end, 'draws': 165, 'D0': D, 'Q': Q,
            'D0_bytes_SHA256': sha(bytes(D)), 'Q_bytes_SHA256': sha(bytes(Q)),
            'first_draws': first, 'second_draws': second}


def trace(wire, initial, Q):
    D = list(initial); cuts, states = [], []
    for c in wire:
        j = D.index(c); cuts.append(j)
        D[0], D[j] = D[j], D[0]; D = [D[q] for q in Q]
        assert D[0] == c
        states.append(tuple(D))
    return cuts, states


def encode(cuts, initial, Q):
    inverse = [0] * 83
    for new, old in enumerate(Q):
        inverse[old] = new
    D = list(initial); wire, states = [], []
    for j in cuts:
        wire.append(D[j]); nxt = [None] * 83
        for old, card in enumerate(D):
            after_swap = j if old == 0 else 0 if old == j else old
            nxt[inverse[after_swap]] = card
        D = nxt; states.append(tuple(D))
    return wire, states


def learn(text, cuts):
    mapping, reverse = {}, {}
    for t, (ch, j) in enumerate(zip(text, cuts)):
        if j in mapping and mapping[j] != ch:
            return None, {'at_c': t + 1, 'reason': 'CUT_TWO_LETTERS', 'cut': j}
        if ch in reverse and reverse[ch] != j:
            return None, {'at_c': t + 1, 'reason': 'LETTER_TWO_CUTS', 'character': ch}
        mapping[j], reverse[ch] = ch, j
    return mapping, None


def spans(chars, start):
    result, began, text = [], None, []
    for t in range(start, len(chars) + 1):
        ch = chars[t] if t < len(chars) else None
        if ch is None:
            if text:
                result.append({'start_c': began + 1, 'text': ''.join(text)})
            began, text = None, []
        else:
            if began is None:
                began = t
            text.append(ch)
    return result


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, events = [], 0
    for seed, (aid, alphabet), source in zip(range(70300, 70304), ALPHABETS.items(), models[:4], strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D)
        qtail = list(range(1, 83)); rng.shuffle(qtail); Q = [0] + qtail
        chosen = rng.sample(range(1, 83), len(alphabet)); rankbook = dict(zip(alphabet, chosen, strict=True))
        known = alphabet + source['text']; tail = 'THESE ARE THE SECRETS' * 2; text = known + tail
        wanted = [rankbook[ch] for ch in text]
        wire, states = encode(wanted, D, Q); cuts, actual_states = trace(wire, D, Q)
        assert cuts == wanted and states == actual_states
        assert all(a != b for a, b in zip(wire, wire[1:]))
        mapping, bad = learn(known, cuts); assert bad is None and len(mapping) == len(alphabet)
        decoded = [mapping.get(j) for j in cuts]; assert ''.join(decoded) == text
        assert ''.join(decoded[len(known):]) == tail
        del mapping[chosen[0]]; nullable = [mapping.get(j) for j in cuts]
        assert any(ch is None for ch in nullable)
        assert any(nullable[t] is None and nullable[t + 1] is not None for t in range(len(nullable) - 1))
        assert all(ch is None or ch == expected for ch, expected in zip(nullable, text, strict=True))
        events += len(text)
        records.append({'seed': seed, 'inventory': aid, 'known_characters': len(known),
                        'uncribbed_tail_characters': len(tail), 'unknown_gap_then_known': True,
                        'scatter_gather_state_checks': len(text), 'status': 'PASS'})
    assert learn('AB', [7, 7])[0] is None and learn('AA', [7, 8])[0] is None
    zero, _ = encode([0, 1, 82], list(range(83)), [0] + list(range(2, 83)) + [1])
    assert trace(zero, list(range(83)), [0] + list(range(2, 83)) + [1])[0] == [0, 1, 82]
    candidate = key(lib)
    save(OUT / 'KEY.json', candidate)
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs, 'controls': records,
                              'scatter_gather_state_checks': events, 'key_expansion_draw_checks': 165,
                              'CRC_oracle_checks': 2, 'zero_cut_and_conflict_negatives': 3,
                              'matched_98_character_or_blind_recovery_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'PASS', 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'literal_keys': 1, 'actual_cap_seconds': 60,
                              'framing': 'c0metadata/c1text/header15carry/commonreset'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    candidate = json.loads((OUT / 'KEY.json').read_bytes()); D, Q = candidate['D0'], candidate['Q']
    inputs = []; payload = json.loads(load(WIRE, inputs))['messages']
    wires = {n: payload[n]['values'][1:] for n in NAMES}; assert tuple(map(len, wires.values())) == LENGTHS
    start = time.monotonic(); cuts, states = trace(wires['east1'], D, Q)
    replay, replay_states = encode(cuts, D, Q); assert replay == wires['east1'] and replay_states == states
    traces = {'east1': cuts}; support = set(cuts); e1_support = len(support)
    status = 'ZERO_CUT_OBSTRUCTION' if 0 in support else 'E1_SUPPORT_OBSTRUCTION' if e1_support > 34 else 'E1_PASS'
    if status == 'E1_PASS':
        for name in NAMES[1:]:
            traced, literal_states = trace(wires[name], D, Q); traces[name] = traced; support.update(traced)
            assert encode(traced, D, Q) == (wires[name], literal_states)
        status = 'ZERO_CUT_OBSTRUCTION' if 0 in support else 'UNION_SUPPORT_OBSTRUCTION' if len(support) > 34 else 'SUPPORT_PASS_ONLY'
    readings, trials = [], []
    eligible = [] if 0 in support else [aid for aid, alphabet in ALPHABETS.items() if len(alphabet) >= len(support)]
    if status == 'SUPPORT_PASS_ONLY':
        models = json.loads(load(PACK, inputs))
        for model in models:
            mapping, bad = learn(model['text'], cuts)
            row = {'source': model['id'], 'eligible_inventories': eligible, 'status': 'CRIB_CONFLICT' if bad else 'PARTIAL_ACTION_MAP', 'conflict': bad}
            trials.append(row)
            if bad:
                continue
            for i, name in enumerate(NAMES):
                chars = [mapping.get(j) for j in traces[name]]
                readings.append({'source': model['id'], 'message': name, 'nullable_characters': chars,
                                 'spans': spans(chars, MASKS[i]), 'cut_to_letter': sorted(mapping.items())})
    save(OUT / 'CUT_TRACES.json', traces)
    save(OUT / 'TRIALS.json', trials)
    strings = sorted({s['text'] for r in readings for s in r['spans']})
    save(OUT / 'READING_SPANS.json', strings)
    bulk = OUT / 'generated/READINGS.json.gz'; bulk.write_bytes(gzip.compress(json.dumps(readings, ensure_ascii=False).encode(), mtime=0))
    assert time.monotonic() - start < 60
    save(OUT / 'RESULT.json', {'status': status, 'timestamp': now(), 'elapsed_seconds': time.monotonic() - start,
                             'inputs': inputs, 'literal_keys': 1, 'E1_cut_support': e1_support,
                             'pooled_support': len(support) if len(traces) == 9 else None,
                             'zero_cut_present': 0 in support, 'message_trajectories': len(traces),
                             'cut_replay_and_state_events': sum(map(len, traces.values())),
                             'eligible_inventories': eligible, 'source_trials': len(trials),
                             'reading_arrays': len(readings), 'distinct_spans': len(strings),
                             'key_or_blind_fitted_gate_credit': 0, 'ordinary_plaintext_reencryptions': 0,
                             'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
