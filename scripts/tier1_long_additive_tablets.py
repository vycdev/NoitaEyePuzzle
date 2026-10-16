#!/usr/bin/env python3
"""59: long fixed tablet cribs under13's arbitrary-book additive wheel."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT_DEFAULT = 'results/tier1_long_additive_tablets_20261016'
OLD = 'results/tier1_unshuffled_deck_cribs_20261013/generated/TRIALS.jsonl.gz'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
PREFIX = 'results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json'
LIB = 'scripts/tier1_unshuffled_deck_cribs.py'
WIRE = 'data/derived/messages.json'
PINS = {LIB: '2aef22c4657f9e29c2a7dd59fb4d390c817d52751e9d0d92c39480b11f02ae54',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        PREFIX: '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
        OLD: '2d2c364f2d35c7be278bec0330b7975cc47613483f21d6820e29ad34d2a0bc6c',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
LIMIT = datetime(2026, 10, 16, 11, 20, tzinfo=timezone.utc)
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    assert not p.exists(), str(p)
    p.write_bytes((json.dumps(x, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    b = (ROOT / path).read_bytes()
    assert sha(b) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(b), 'SHA256': sha(b)})
    return b


def library(inputs):
    load(LIB, inputs)
    spec = importlib.util.spec_from_file_location('immutable13_for59', ROOT / LIB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def spans(chars, mask=0):
    result, start = [], None
    for i in range(mask, len(chars) + 1):
        ch = chars[i] if i < len(chars) else None
        if ch is not None and start is None:
            start = i
        if ch is None and start is not None:
            result.append({'start_c': start + 1, 'end_c': i, 'text': ''.join(chars[start:i])})
            start = None
    return result


def prepare(out):
    inputs = []
    rows = json.loads(load(PACK, inputs))
    prefixes = json.loads(load(PREFIX, inputs))['hypotheses']
    singles = [json.loads(line) for line in gzip.decompress(load(OLD, inputs)).splitlines()
               if line]
    failures = {(r['inventory'], r['crib']): r for r in singles
                if r['kind'] == 'single' and r['status'].startswith('IMPOSSIBLE_')}
    ready, transfer = [], []
    for row in rows:
        text = row['text']
        assert len(text) == 98 and sha(text.encode()) == row['UTF8_SHA256']
        old = []
        for hyp in prefixes:
            if hyp['group'] != 'G24' or not text.startswith(hyp['text']):
                continue
            for aid in row['membership_aliases']:
                prior = failures.get((aid, hyp['id']))
                if prior:
                    old.append({'inventory': aid, 'crib': hyp['id'],
                                'status': prior['status'], 'certificate': prior['certificate']})
        covered = {r['inventory'] for r in old}
        row = dict(row, transferred13=old)
        if covered == set(row['membership_aliases']):
            transfer.append(row)
        else:
            # All current source text uses only EN27; other memberships differ
            # only in unused actions. No partial membership transfer is silently expanded.
            assert not covered
            ready.append(row)
    save(out / 'generated/MODELS.json', ready)
    save(out / 'PREPARE.json', {'source_rows': len(rows), 'new_sources': len(ready),
                               'transferred_sources': [{k: v for k, v in r.items() if k != 'text'}
                                                       for r in transfer],
                               'canonical_payload_accesses': 0, 'inputs': inputs})
    print(json.dumps({'ready': len(ready), 'transferred': len(transfer)}), flush=True)


def controls(out):
    inputs = []
    m = library(inputs)
    sources = json.loads(load(PACK, inputs))[:4]
    fixtures, all_states, checks = [], 0, 0
    for i, (aid, alphabet) in enumerate(m.INVENTORIES.items()):
        rng = random.Random(59300 + i)
        D = list(range(83)); rng.shuffle(D)
        cuts = dict(zip(alphabet, rng.sample(range(1, 83), len(alphabet))))
        text = sources[i]['text']
        tail = ' '.join(['THESE ARE THE SECRETS'] * 16)
        if sources[i]['origins'][0]['format'] == 'L':
            tail = tail.replace(' ', '')
        assert set(tail) <= set(text)
        crib, states = m.literal(D, cuts, text)
        for index, state in enumerate(states[:-1]):
            coordinate = sum(cuts[ch] for ch in text[:index]) % 83
            assert state == D[coordinate:] + D[:coordinate]
            all_states += 1
        model = m.analyze(alphabet, [{'text': text, 'cipher': crib}])
        assert not model['status'].startswith('IMPOSSIBLE_')
        target = text[:24] + tail
        wire, target_states = m.literal(D, cuts, target)
        assert wire[:24] == crib[:24]
        for index, state in enumerate(target_states[:-1]):
            coordinate = sum(cuts[ch] for ch in target[:index]) % 83
            assert state == D[coordinate:] + D[:coordinate]
            all_states += 1
        decoded = m.decode(model, wire)
        chars = [row['letter'] for row in decoded['events']]
        assert all(ch is None or ch == truth for ch, truth in zip(chars, target))
        assert chars[:24] == list(text[:24])
        if model['observed_dimension'] == 1:
            anchor = model['normalization_anchor']
            factor = pow(cuts[anchor], -1, 83)
            assert model['numeric_cuts'] == {ch: cuts[ch] * factor % 83 for ch in model['used_letters']}
            assert model['numeric_cards'] == {c: D.index(c) * factor % 83 for c in set(crib)}
        recovered_after_gap = sum(a is None and b is not None for a, b in zip(chars[24:], chars[25:]))
        tail_spans = spans(chars, 24)
        novel = sum(len(row['text']) for row in tail_spans)
        longest = max([len(row['text']) for row in tail_spans] or [0])
        assert set(model['unused_letters']) == set(alphabet) - set(text)
        checks += 6
        fixtures.append({'seed': 59300 + i, 'inventory': aid, 'source': sources[i]['id'],
                         'status': model['status'], 'observed_dimension': model['observed_dimension'],
                         'observed_cards': len(model['card_forms']), 'novel_correct': novel,
                         'longest_correct_span': longest, 'recoveries_after_gap': recovered_after_gap,
                         'usefulness_pass': novel >= 24 and longest >= 8})
    passed = sum(f['usefulness_pass'] for f in fixtures)
    result = {'status': 'PASS' if passed >= 3 else 'UTILITY_FAIL_NO_ACTUAL',
              'usefulness_passes': passed, 'required': 3, 'fixtures': fixtures,
              'literal_card_state_checks': all_states, 'other_assertions': checks,
              'canonical_payload_accesses': 0, 'blind_recovery_gate_credit': 0,
              'inputs': inputs, 'tail_rule': 'Fixed phrase16 repetitions, same source L/S format'}
    save(out / 'CONTROLS.json', result)
    print(json.dumps(result), flush=True)


def actual(out):
    assert json.loads((out / 'CONTROLS.json').read_text())['status'] == 'PASS'
    inputs = []
    m = library(inputs)
    packet = json.loads(load(WIRE, inputs))['messages']
    wire = {n: packet[n]['values'][1:] for n in NAMES}
    assert tuple(len(wire[n]) for n in NAMES) == (98, 102, 117, 101, 136, 123, 118, 119, 113)
    sources = json.loads((out / 'generated/MODELS.json').read_text(encoding='utf-8'))
    save(out / 'ACTUAL_STARTED.json', {'time': datetime.now(timezone.utc).isoformat(),
                                      'cap_seconds': 300, 'all_nine_exposed': True})
    started = time.monotonic()
    trials, models, traces, reading, unvisited = [], [], [], [], []
    for row in sources:
        if time.monotonic() - started >= 300 or datetime.now(timezone.utc) >= LIMIT:
            unvisited.append(row['id']); continue
        text = row['text']
        for name in ('west1', 'east2'):
            assert wire[name][:24] == wire['east1'][:24]
        model = m.analyze(m.INVENTORIES['EN27'], [{'text': text, 'cipher': wire['east1']}])
        trials.append({'source': row['id'], 'inventory_aliases': row['membership_aliases'],
                       'status': model['status'], 'observed_dimension': model['observed_dimension'],
                       'rank': model['rank'], 'active_letters': model['used_letters'],
                       'observed_cards': len(model['card_forms']), 'certificate': model['certificate']})
        models.append({'source': row['id'], 'model': model})
        if model['status'].startswith('IMPOSSIBLE_'):
            continue
        for name in NAMES:
            trace = m.decode(model, wire[name], name)
            chars = [event['letter'] for event in trace['events']]
            common = next((i for i, (a, b) in enumerate(zip(wire['east1'], wire[name])) if a != b),
                          min(98, len(wire[name])))
            mask = min(98, common)
            assert all(chars[i] == text[i] for i in range(mask))
            trace.update(source=row['id'], source_shared_mask=mask)
            traces.append(trace)
            for span in spans(chars, mask):
                reading.append(dict(span, source=row['id'], message=name))
    save(out / 'TRIALS.json', trials)
    save(out / 'generated/MODELS_ACTUAL.json', models)
    save(out / 'generated/TRACES.json', traces)
    save(out / 'READING_PACKET.json', reading)
    result = {'status': 'CAPPED_UNDETERMINED' if unvisited else 'COMPLETE',
              'elapsed_seconds': time.monotonic() - started, 'actual_cases': len(trials),
              'statuses': dict(Counter(r['status'] for r in trials)), 'unvisited': unvisited,
              'conditional_traces': len(traces), 'reading_items': len(reading),
              'uncribbed_characters': sum(len(s['text']) for s in reading),
              'free_coordinates_or_cuts_filled': 0, 'ordinary_full_reencryptions': 0,
              'blind_recovery_gate_credit': 0, 'inputs': inputs}
    save(out / 'RESULT.json', result)
    print(json.dumps(result), flush=True)


def manifest(out):
    names = ['PREPARE.json', 'CONTROLS.json', 'ACTUAL_STARTED.json', 'TRIALS.json',
             'READING_PACKET.json', 'RESULT.json', 'generated/MODELS.json',
             'generated/MODELS_ACTUAL.json', 'generated/TRACES.json']
    def pin(p):
        b = p.read_bytes()
        return {'path': p.relative_to(ROOT).as_posix(), 'bytes': len(b), 'SHA256': sha(b)}
    save(out / 'MANIFEST.json', {'source': pin(Path(__file__)),
        'artifacts': [pin(out / n) for n in names if (out / n).exists()],
        'dependencies': 'Python3.12 standard library; pinned13 pure functions,54 source pack and old13 single statuses',
        'regeneration': 'python scripts/tier1_long_additive_tablets.py MODE --out FRESH_OWNED_PATH; modes prepare, controls, actual (only if gate PASS), manifest. Original screen/window guards retained.'})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('prepare', 'controls', 'actual', 'manifest'))
    ap.add_argument('--out', default=OUT_DEFAULT)
    args = ap.parse_args()
    assert datetime.now(timezone.utc) < LIMIT, 'deadline not extended'
    out = (ROOT / args.out).resolve()
    assert out.is_relative_to((ROOT / 'results').resolve())
    out.mkdir(exist_ok=True, parents=True)
    globals()[args.mode](out)
