#!/usr/bin/env python3
"""60: all constant affine shuffles, arbitrary initial books/cuts, fixed cribs."""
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
DEFAULT = 'results/tier1_all_affine_tablets_20261016'
LIMIT = datetime(2026, 10, 16, 11, 30, tzinfo=timezone.utc)
LIB = 'scripts/tier1_unshuffled_deck_cribs.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
PREFIX = 'results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json'
OLD = 'results/tier1_arbitrary_letter_cuts_20261013/generated/TRIALS.jsonl.gz'
PRE59 = 'results/tier1_long_additive_tablets_20261016/PREPARE.json'
TR59 = 'results/tier1_long_additive_tablets_20261016/TRIALS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: '2aef22c4657f9e29c2a7dd59fb4d390c817d52751e9d0d92c39480b11f02ae54',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        PREFIX: '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
        OLD: 'b90514860db919863e19ecea40f1131afcde87746c139198290c14851cfc4b3b',
        PRE59: 'dfa361741e0f216813bd7af1e8d905e117d2d11279bddcc110c025bbd538b295',
        TR59: '088b3a9f7079e1ff7af50a65a9afe065990b533c0a188b901a7a07371a9beccd',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')


def save(p, x, compact=False):
    assert not p.exists(), str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(x, ensure_ascii=False, indent=None if compact else 2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': PINS[path]})
    return raw


def library(inputs):
    load(LIB, inputs)
    spec = importlib.util.spec_from_file_location('immutable13_for60', ROOT / LIB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def coordinates(text, used, a):
    positions = {ch: i for i, ch in enumerate(used)}
    counts, power, result = [0] * len(used), 1, []
    for ch in text:
        i = positions[ch]
        counts[i] = (counts[i] + power) % 83
        result.append(tuple(counts))
        power = power * a % 83
    return result


def analyze(m, a, inventory, parts):
    m.coordinates = lambda text, used: coordinates(text, used, a)
    return m.analyze(inventory, parts)


def literal(D, cuts, text, a, d=0):
    deck, wire, states = list(D), [], []
    for ch in text:
        states.append(deck)
        f = cuts[ch]
        wire.append(deck[f])
        deck = [deck[(f + a * x + d) % 83] for x in range(83)]
    states.append(deck)
    return wire, states


def decode(m, model, wire, a):
    previous = (0,) * model['observed_dimension']
    bycut = {form: ch for ch, form in model['cut_forms'].items()}
    cards, inv, power, chars = model['card_forms'], pow(a, -1, 83), 1, []
    for C in wire:
        current = cards.get(C)
        if current is None or previous is None:
            chars.append(None)
        else:
            form = m.scale(m.add(current, previous, -1), power)
            chars.append(bycut.get(form))
        previous, power = current, power * inv % 83
    return chars


def spans(chars, mask):
    answer, start = [], None
    for i in range(mask, len(chars) + 1):
        ch = chars[i] if i < len(chars) else None
        if ch is not None and start is None:
            start = i
        if ch is None and start is not None:
            answer.append({'start_c': start + 1, 'end_c': i, 'text': ''.join(chars[start:i])})
            start = None
    return answer


def prepare(out):
    inputs = []
    models = json.loads(load(PACK, inputs))
    previous = json.loads(load(PRE59, inputs))
    trials59 = json.loads(load(TR59, inputs))
    closed1 = {r['source'] for r in trials59 if r['status'].startswith('IMPOSSIBLE_')}
    closed1.update(r['id'] for r in previous['transferred_sources'])
    assert closed1 == {r['id'] for r in models} and len(closed1) == 24
    hypotheses = json.loads(load(PREFIX, inputs))['hypotheses']
    failures = {}
    for line in gzip.decompress(load(OLD, inputs)).splitlines():
        trial = json.loads(line)
        if trial['kind'] == 'single' and trial['status'].startswith('IMPOSSIBLE_'):
            failures[(trial['inventory'], trial['crib'])] = trial
    cases, transfers = [], []
    for a in range(1, 83):
        for row in models:
            assert len(row['text']) == 98
            if a == 1:
                transfers.append({'a': a, 'source': row['id'], 'from': '59',
                                  'status': 'INHERITED_SOURCE_CLOSED'})
                continue
            old = []
            if a == 3:
                for hyp in hypotheses:
                    if hyp['group'] != 'G24' or not row['text'].startswith(hyp['text']):
                        continue
                    for aid in row['membership_aliases']:
                        hit = failures.get((aid, hyp['id']))
                        if hit:
                            old.append({'inventory': aid, 'crib': hyp['id'],
                                        'status': hit['status'], 'certificate': hit['certificate']})
            covered = {r['inventory'] for r in old}
            if covered:
                assert covered == set(row['membership_aliases'])
                transfers.append({'a': a, 'source': row['id'], 'from': '12', 'prefix_failures': old})
            else:
                cases.append({'a': a, 'source': row['id']})
    save(out / 'generated/MODELS.json', models)
    save(out / 'generated/CASES.json', cases, True)
    save(out / 'TRANSFERS.json', transfers)
    result = {'nominal_multiplier_source_cases': 82 * 24, 'new_cases': len(cases),
              'inherited_cases': len(transfers), 'transfers_by_a': dict(Counter(r['a'] for r in transfers)),
              'canonical_payload_accesses': 0, 'inputs': inputs}
    save(out / 'PREPARE.json', result)
    print(json.dumps(result), flush=True)


def controls(out):
    inputs = []
    m = library(inputs)
    old_coordinates = m.coordinates
    sources = json.loads(load(PACK, inputs))[:4]
    fixtures, state_checks, offset_checks = [], 0, 0
    for i, ((aid, alphabet), a) in enumerate(zip(m.INVENTORIES.items(), (2, 3, 41, 82))):
        rng = random.Random(60300 + i)
        D = list(range(83)); rng.shuffle(D)
        cuts = dict(zip(alphabet, rng.sample(range(1, 83), len(alphabet))))
        text = sources[i]['text']
        assert coordinates(text, alphabet, 1) == old_coordinates(text, alphabet)
        tail = ' '.join(['THESE ARE THE SECRETS'] * 16)
        if sources[i]['origins'][0]['format'] == 'L':
            tail = tail.replace(' ', '')
        assert set(tail) <= set(text)
        cipher, _ = literal(D, cuts, text, a)
        model = analyze(m, a, alphabet, [{'text': text, 'cipher': cipher}])
        assert not model['status'].startswith('IMPOSSIBLE_')
        target = text[:24] + tail
        wire, states = literal(D, cuts, target, a)
        forms = coordinates(target, alphabet, a)
        values = [sum(x * cuts[ch] for x, ch in zip(form, alphabet)) % 83 for form in forms]
        assert wire == [D[x] for x in values]
        for t, deck in enumerate(states):
            beta = 0 if t == 0 else values[t - 1]
            assert deck == [D[(pow(a, t, 83) * x + beta) % 83] for x in range(83)]
            state_checks += 1
        chars = decode(m, model, wire, a)
        assert chars[:24] == list(text[:24])
        assert all(ch is None or ch == truth for ch, truth in zip(chars, target))
        if model['observed_dimension'] == 1:
            factor = pow(cuts[model['normalization_anchor']], -1, 83)
            assert model['numeric_cuts'] == {ch: cuts[ch] * factor % 83 for ch in model['used_letters']}
            assert model['numeric_cards'] == {C: D.index(C) * factor % 83 for C in set(cipher)}
        for d in range(83):
            h = -d * pow(a, -1, 83) % 83
            original_D = [D[(x - h) % 83] for x in range(83)]
            original_f = {ch: (b + h) % 83 for ch, b in cuts.items()}
            offset_wire, _ = literal(original_D, original_f, target, a, d)
            assert offset_wire == wire
            offset_checks += 1
        ss = spans(chars, 24)
        novel, longest = sum(len(r['text']) for r in ss), max([len(r['text']) for r in ss] or [0])
        order = next(k for k in range(1, 83) if pow(a, k, 83) == 1)
        fixtures.append({'seed': 60300 + i, 'inventory': aid, 'a': a, 'order': order,
                         'observed_dimension': model['observed_dimension'],
                         'observed_cards': len(model['card_forms']), 'novel_correct': novel,
                         'longest_span': longest, 'recoveries_after_gap': sum(x is None and y is not None
                             for x, y in zip(chars[24:], chars[25:])),
                         'usefulness_pass': novel >= 24 and longest >= 8})
    passes = sum(f['usefulness_pass'] for f in fixtures)
    result = {'status': 'PASS' if passes >= 3 else 'UTILITY_FAIL_NO_ACTUAL',
              'fixtures': fixtures, 'usefulness_passes': passes, 'required': 3,
              'literal_card_state_checks': state_checks, 'all_offset_alias_checks': offset_checks,
              'a1_matches_immutable13_coordinates': True, 'blind_recovery_gate_credit': 0,
              'canonical_payload_accesses': 0, 'inputs': inputs}
    save(out / 'CONTROLS.json', result)
    print(json.dumps(result), flush=True)


def actual(out):
    assert json.loads((out / 'CONTROLS.json').read_text())['status'] == 'PASS'
    inputs = []
    m = library(inputs)
    packet = json.loads(load(WIRE, inputs))['messages']
    wires = {n: packet[n]['values'][1:] for n in NAMES}
    assert tuple(len(wires[n]) for n in NAMES) == (98, 102, 117, 101, 136, 123, 118, 119, 113)
    models = {r['id']: r for r in json.loads((out / 'generated/MODELS.json').read_text(encoding='utf-8'))}
    cases = json.loads((out / 'generated/CASES.json').read_text())
    save(out / 'ACTUAL_STARTED.json', {'time': datetime.now(timezone.utc).isoformat(),
                                      'cap_seconds': 300, 'all_nine_exposed': True})
    started = time.monotonic()
    trials, survivors, traces, reading, unvisited = [], [], [], [], []
    for case in cases:
        if time.monotonic() - started >= 300 or datetime.now(timezone.utc) >= LIMIT:
            unvisited.append(case); continue
        a, row = case['a'], models[case['source']]
        text = row['text']
        model = analyze(m, a, m.INVENTORIES['EN27'], [{'text': text, 'cipher': wires['east1']}])
        trials.append(dict(case, status=model['status'], rank=model['rank'],
                           observed_dimension=model['observed_dimension'], certificate=model['certificate']))
        if model['status'].startswith('IMPOSSIBLE_'):
            continue
        survivors.append(dict(case, model=model))
        for name in ('west1', 'east2'):
            assert wires[name][:24] == wires['east1'][:24]
        for name in NAMES:
            chars = decode(m, model, wires[name], a)
            common = next((j for j, (x, y) in enumerate(zip(wires[name], wires['east1'])) if x != y),
                          min(98, len(wires[name])))
            assert chars[:common] == list(text[:common])
            traces.append(dict(case, message=name, chars=chars, source_shared_mask=common))
            for span in spans(chars, common):
                reading.append(dict(case, message=name, **span))
    save(out / 'TRIALS.json', trials, True)
    save(out / 'generated/SURVIVORS.json', survivors, True)
    save(out / 'generated/TRACES.json', traces, True)
    save(out / 'READING_PACKET.json', reading, True)
    result = {'status': 'CAPPED_UNDETERMINED' if unvisited else 'COMPLETE',
              'elapsed_seconds': time.monotonic() - started, 'actual_cases': len(trials),
              'statuses': dict(Counter(r['status'] for r in trials)), 'unvisited': unvisited,
              'membership_alias_opportunities': len(trials) * 4, 'partial_survivors': len(survivors),
              'reading_items': len(reading), 'uncribbed_characters': sum(len(r['text']) for r in reading),
              'free_entries_filled': 0, 'ordinary_full_reencryptions': 0, 'blind_recovery_gate_credit': 0,
              'inputs': inputs}
    save(out / 'RESULT.json', result)
    print(json.dumps(result), flush=True)


def manifest(out):
    def pin(p):
        raw = p.read_bytes()
        return {'path': p.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': hashlib.sha256(raw).hexdigest()}
    files = ['PREPARE.json', 'CONTROLS.json', 'TRANSFERS.json', 'ACTUAL_STARTED.json', 'TRIALS.json',
             'READING_PACKET.json', 'RESULT.json', 'generated/MODELS.json', 'generated/CASES.json',
             'generated/SURVIVORS.json', 'generated/TRACES.json']
    save(out / 'MANIFEST.json', {'source': pin(Path(__file__)),
        'artifacts': [pin(out / f) for f in files if (out / f).exists()],
        'dependencies': 'Python3.12 standard library; immutable13 arithmetic, pinned54 sources and12/59 statuses',
        'regeneration': 'python scripts/tier1_all_affine_tablets.py MODE --out FRESH_OWNED_PATH; prepare,controls,actual (gate PASS only),manifest. Original deadlines retained.'})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('prepare', 'controls', 'actual', 'manifest'))
    ap.add_argument('--out', default=DEFAULT)
    args = ap.parse_args()
    assert datetime.now(timezone.utc) < LIMIT, 'deadline not extended'
    out = (ROOT / args.out).resolve()
    assert out.is_relative_to((ROOT / 'results').resolve())
    out.mkdir(exist_ok=True, parents=True)
    globals()[args.mode](out)
