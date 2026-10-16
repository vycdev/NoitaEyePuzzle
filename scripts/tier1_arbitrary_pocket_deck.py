#!/usr/bin/env python3
"""72: exact all-initial-deck/all-offset pocket crib compatibility, no search."""
import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_pocket_deck_20261016'
LIB = 'scripts/tier1_three_card_pockets.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: '8cc7b22432b29b0e874308e5e4ebd269a0ce086fbe0cc8cc44fcd0363bb88bde',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MASKS = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 13, 40, tzinfo=timezone.utc)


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
    tree = ast.parse(load(LIB, inputs).decode()); names = {'slots', 'encrypt'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    env = {}; exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), LIB + ':pure72', 'exec'), env)
    return env


def token_trace(text, alphabet):
    tokens = list(range(83)); emitted = []
    for ch in text:
        p = alphabet.index(ch); j = 1 + 3 * p % 82; k = 1 + (3 * p + 1) % 82; l = 1 + (3 * p + 2) % 82
        emitted.append(tokens[j])
        tokens[0], tokens[j], tokens[k], tokens[l] = tokens[j], tokens[k], tokens[l], tokens[0]
    return emitted, tokens


def bind(tokens, wire):
    slot_card, card_slot = [None] * 83, [None] * 83
    slot_at, card_at = {}, {}
    for t, (slot, card) in enumerate(zip(tokens, wire, strict=True)):
        if slot_card[slot] is not None and slot_card[slot] != card:
            return {'status': 'SLOT_TWO_CARDS', 'at_c': t + 1, 'earlier_c': slot_at[slot] + 1,
                    'slot': slot, 'old_card': slot_card[slot], 'card': card}
        if card_slot[card] is not None and card_slot[card] != slot:
            return {'status': 'CARD_TWO_SLOTS', 'at_c': t + 1, 'earlier_c': card_at[card] + 1,
                    'card': card, 'old_slot': card_slot[card], 'slot': slot}
        slot_card[slot], card_slot[card] = card, slot
        slot_at.setdefault(slot, t); card_at.setdefault(card, t)
    return {'status': 'PARTIAL_BIJECTION', 'known_slots': sum(c is not None for c in slot_card),
            'slot_card': slot_card, 'card_slot': card_slot}


def partial_read(wire, mapping, alphabet):
    tokens = list(range(83)); text = []
    for t, card in enumerate(wire):
        slot = mapping['card_slot'][card]
        if slot is None:
            return {'status': 'UNKNOWN_CARD_STOP', 'stopped_at_c': t + 1, 'text': ''.join(text)}
        j = tokens.index(slot)
        p = 55 * (j - 1) % 82
        if j == 0 or p >= len(alphabet):
            return {'status': 'INVALID_SELECTOR', 'stopped_at_c': t + 1, 'text': ''.join(text)}
        k = 1 + j % 82; l = 1 + (j + 1) % 82
        tokens[0], tokens[j], tokens[k], tokens[l] = tokens[j], tokens[k], tokens[l], tokens[0]
        text.append(alphabet[p])
    return {'status': 'IDENTIFIED_PREFIX_COMPLETE', 'text': ''.join(text)}


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, gauge_events = [], 0
    for seed, (aid, alphabet), source in zip(range(72300, 72304), ALPHABETS.items(), models[:4], strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D); chosen_v = rng.randrange(82)
        crib = source['text']; text = crib + 'THESE ARE THE SECRETS' * 2
        for v in range(82):
            phi = [0] + [1 + (i - 1 + v) % 82 for i in range(1, 83)]
            canonical = [D[i] for i in phi]
            wire, states = lib['encrypt'](crib, D, alphabet, v)
            same_wire, canonical_states = lib['encrypt'](crib, canonical, alphabet, 0)
            assert wire == same_wire
            assert all(tuple(state[i] for i in phi) == target for state, target in zip(states, canonical_states, strict=True))
            gauge_events += len(crib)
        phi = [0] + [1 + (i - 1 + chosen_v) % 82 for i in range(1, 83)]
        canonical = [D[i] for i in phi]
        wire, _ = lib['encrypt'](text, D, alphabet, chosen_v)
        emitted, _ = token_trace(crib, alphabet); mapping = bind(emitted, wire[:98])
        assert mapping['status'] == 'PARTIAL_BIJECTION'
        assert all(c is None or canonical[s] == c for s, c in enumerate(mapping['slot_card']))
        assert mapping['known_slots'] == len(set(emitted))
        decoded = partial_read(wire, mapping, alphabet)
        assert decoded['status'] != 'INVALID_SELECTOR' and len(decoded['text']) >= 98
        assert text.startswith(decoded['text'])
        records.append({'seed': seed, 'inventory': aid, 'source': source['id'], 'v': chosen_v,
                        'gauge_cases': 82, 'known_initial_slots': mapping['known_slots'],
                        'source_characters_replayed': 98, 'uncribbed_prefix_characters': len(decoded['text']) - 98,
                        'partial_read_status': decoded['status'], 'status': 'PASS', 'full_or_blind_fitted_gate_credit': 0})
    toy, _ = token_trace('AAAAA', ALPHABETS['EN27']); valid = list(toy); valid[-1] = (valid[0] + 1) % 83
    assert bind(toy, valid)['status'] == 'SLOT_TWO_CARDS'
    assert bind(toy[:2], [1, 1])['status'] == 'CARD_TWO_SLOTS'
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs, 'controls': records,
                              'gauge_cases': 328, 'gauge_state_events': gauge_events, 'bijection_negative_cases': 2,
                              'fitted_solver_runs': 0, 'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'PASS', 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'logical_source_inventory_rows': 72, 'EN27_precluded': 24,
                              'offsets_covered_by_gauge': 82, 'actual_cap_seconds': 60})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    inputs = []; models = json.loads(load(PACK, inputs)); payload = json.loads(load(WIRE, inputs))['messages']
    wires = {n: payload[n]['values'][1:] for n in NAMES}; assert tuple(map(len, wires.values())) == LENGTHS
    start = time.monotonic(); traces, systems, trials, readings, strings = {}, [], [], [], set()
    for source in models:
        for aid, alphabet in ALPHABETS.items():
            if aid == 'EN27':
                continue
            emitted, _ = token_trace(source['text'], alphabet); trace_key = tuple(emitted)
            if trace_key not in traces:
                sid = f'P{len(traces) + 1:03d}'; mapping = bind(emitted, wires['east1'])
                traces[trace_key] = (sid, mapping)
                systems.append({'id': sid, 'source_representative': source['id'], 'inventory_representative': aid,
                                'token_trace': emitted, 'binding': mapping})
            sid, mapping = traces[trace_key]
            row = {'source': source['id'], 'inventory': aid, 'system': sid, 'status': mapping['status']}
            if mapping['status'] == 'PARTIAL_BIJECTION':
                invalid = False
                for i, name in enumerate(NAMES):
                    decoded = partial_read(wires[name], mapping, alphabet)
                    novel = decoded['text'][MASKS[i]:]
                    if novel:
                        strings.add(novel)
                    readings.append({'source': source['id'], 'inventory': aid, 'system': sid, 'message': name,
                                     'mask': MASKS[i], 'novel_prefix': novel, **decoded})
                    invalid = invalid or decoded['status'] == 'INVALID_SELECTOR'
                row['joint_prefix_status'] = 'IDENTIFIED_INVALID_SELECTOR' if invalid else 'PARTIAL_COMPATIBILITY_ONLY'
            trials.append(row)
    assert time.monotonic() - start < 60
    save(OUT / 'SYSTEMS.json', systems); save(OUT / 'TRIALS.json', trials); save(OUT / 'READING_SPANS.json', sorted(strings))
    bulk = OUT / 'generated/PREFIX_READINGS.json.gz'
    bulk.write_bytes(gzip.compress(json.dumps(readings, ensure_ascii=False).encode(), mtime=0))
    save(OUT / 'RESULT.json', {'status': 'READING_PENDING' if readings else 'NO_COMPATIBLE_SOURCE_TRACE',
                             'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'logical_source_inventory_rows': len(trials), 'EN27_precluded': 24,
                             'physical_token_traces': len(systems), 'all_initial_permutations_quantified': True,
                             'all_offsets_by_gauge': 82, 'physical_binding_statuses': dict(__import__('collections').Counter(s['binding']['status'] for s in systems)),
                             'compatible_logical_rows': sum(r['status'] == 'PARTIAL_BIJECTION' for r in trials),
                             'prefix_reading_arrays': len(readings), 'distinct_novel_strings': len(strings),
                             'plaintext_full_key_or_ordinary_reencryption_credit': 0,
                             'fitted_solver_runs': 0, 'full_or_blind_fitted_gate_credit': 0, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
