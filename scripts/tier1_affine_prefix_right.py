#!/usr/bin/env python3
"""44: two source letters derive complete affine-initial prefix-right keys."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_affine_prefix_right_20261015'
LIB = 'scripts/tier1_prefix_right_keys.py'
LIB_PIN = '4f87a44e2f06fbe9bed00e6ed29b611bbb5edeea3b2b5f91459dd8a3d6e93d45'
OLD = 'results/tier1_prefix_right_keys_20261015/'
OLD_PINS = {
 'MANIFEST.json': '8da4e2eb07b14370a6af44af3314f01c1bae0938ee8db23a89cb8312ebcc0de4',
 'MODELS.json': '58f7ef9fe216a4ff9584b44bb4667a47bbb55a530ae4893caa0ce4488c80b47f',
 'MODEL_SUMMARIES.json': '9ccf31816a3fd2643833da128dbfcd3096be04e51cd32783aba14fad9842c286',
 'RESULT.json': 'e1113e63faad5d094430aeead8ad1142b8aa403b510950846b0a6d246a1124fd',
 'COMPLETION_CHECK.json': 'db03eadb12b1f033c3f2013f6b44e3fc0727f8a27b55729a4f3851c6408d4dba'}
LIMIT = 300


def library():
    assert hashlib.sha256((ROOT / LIB).read_bytes()).hexdigest() == LIB_PIN
    spec = importlib.util.spec_from_file_location('immutable43_for44', ROOT / LIB)
    lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
    return lib, lib.helper()


def derive(pair, alphabet, v, observed):
    j0, j1 = [(alphabet.index(ch) + v) % 83 for ch in pair]
    k = (j1 - 1) % 83; x1 = j0 - k if k <= j0 else k
    assert x1 != j0 and observed[0] != observed[1]
    a = (observed[1] - observed[0]) * pow((x1 - j0) % 83, -1, 83) % 83
    assert a
    return a, (observed[0] - a * j0) % 83


def encode(ids, a, rho, v, lib):
    deck = [(a * i + rho) % 83 for i in range(83)]; output, states = [], []
    for p in ids:
        j = (p + v) % 83; output.append(deck[j]); deck = lib.update(deck, j); states.append(tuple(deck))
    return output, states


def oracle(ids, a, rho, v):
    inverse = pow(a, -1, 83); positions = [(card - rho) * inverse % 83 for card in range(83)]
    output, states = [], []
    for p in ids:
        j = (p + v) % 83; output.append(positions.index(j))
        positions = [((j - x if x <= j else x) + 1) % 83 for x in positions]
        state = [None] * 83
        for card, x in enumerate(positions):
            state[x] = card
        states.append(tuple(state))
    return output, states


def crib_check(row, alphabet, a, rho, v, wire, lib):
    checks = []
    for name in row['members']:
        deck = [(a * i + rho) % 83 for i in range(83)]; failure = None
        for t, ch in enumerate(row['text']):
            j = (alphabet.index(ch) + v) % 83; predicted = deck[j]
            if predicted != wire[name][t]:
                failure = {'text_index': t, 'canonical_index': t + 1, 'predicted_cipher': predicted,
                           'observed_cipher': wire[name][t], 'selected_rank': j}
                break
            deck = lib.update(deck, j)
        checks.append({'message': name, 'status': 'CONTRADICTION' if failure else 'WHOLE_SOURCE_FIT', 'failure': failure})
    return checks


def read_message(cipher, alphabet, a, rho, v, lib):
    deck = [(a * i + rho) % 83 for i in range(83)]; ids, failure = [], None
    for t, observed in enumerate(cipher):
        j = deck.index(observed); p = (j - v) % 83
        if p >= len(alphabet):
            failure = {'text_index': t, 'canonical_index': t + 1, 'selected_rank': j,
                       'decoded_unused_id': p, 'observed_cipher': observed, 'unevaluated_suffix': len(cipher) - t - 1}
            break
        ids.append(p); deck = lib.update(deck, j)
    assert encode(ids, a, rho, v, lib)[0] == cipher[:len(ids)]
    return ''.join(alphabet[p] for p in ids), failure


def controls(lib, base):
    fixtures = []
    for seed, (aid, alphabet) in zip(range(44300, 44304), base.ALPHABETS.items(), strict=True):
        rng = random.Random(seed); a = rng.randrange(2, 83); rho = rng.randrange(83); v = rng.choice(lib.allowed(len(alphabet)))
        known = ''.join(rng.choice(alphabet) for _ in range(2))
        tail = alphabet + alphabet[0] * 3 + ''.join(rng.choice(alphabet) for _ in range(197 - len(alphabet)))
        text = known + tail; ids = [alphabet.index(ch) for ch in text]
        cipher, states = encode(ids, a, rho, v, lib)
        assert (cipher, states) == oracle(ids, a, rho, v)
        assert derive(known, alphabet, v, cipher[:2]) == (a, rho)
        assert all(x != y for x, y in zip(cipher, cipher[1:]))
        assert read_message(cipher, alphabet, a, rho, v, lib) == (text, None)
        row = {'members': ['east1', 'west1', 'east2'], 'text': text[:24]}
        wire = {name: cipher for name in row['members']}
        assert all(r['status'] == 'WHOLE_SOURCE_FIT' for r in crib_check(row, alphabet, a, rho, v, wire, lib))
        changed = {**wire, 'west1': cipher[:]}; changed['west1'][5] = (changed['west1'][5] + 1) % 83
        checks = crib_check(row, alphabet, a, rho, v, changed, lib)
        assert checks[1]['failure']['text_index'] == 5 and checks[0]['failure'] is None and checks[2]['failure'] is None
        dummy = next(p for p in range(len(alphabet), 83) if (p + v) % 83 != 1)
        bad = encode([ids[0], ids[1], dummy, ids[-1]], a, rho, v, lib)[0]
        prefix, fail = read_message(bad, alphabet, a, rho, v, lib)
        assert prefix == known and fail['text_index'] == 2 and fail['decoded_unused_id'] == dummy and fail['unevaluated_suffix'] == 1
        carry = list(states[14]); suffix = []
        for p in ids[15:]:
            j = (p + v) % 83; suffix.append(carry[j]); carry = lib.update(carry, j)
        assert suffix == cipher[15:] and tuple(carry) == states[-1]
        fixtures.append({'public_seed': seed, 'inventory': aid, 'a': a, 'rho': rho, 'v': v,
            'known_characters': 2, 'exact_tail_characters': 200, 'exact_derivation_and_full_state_oracle': True,
            'all_three_members_checked': True, 'source_conflict_and_unused_id_receipts': True, 'header15_carry': True})
    return {'status': 'PASS', 'public_given_key_fixtures': fixtures, 'exact_tail_characters': 800,
            'blind_fitted_recovery_gate_credit': 0, 'note': 'Fresh given affine keys; no unknown-deck/action fitting.'}


def source_groups(lib, base, inputs):
    rows = base.crib_rows(inputs); grouped, coverage = {}, []
    for aid, alphabet in base.ALPHABETS.items():
        selected = [r for r in rows if set(r['text']) <= set(alphabet)]
        by_pair = collections.defaultdict(list)
        for row in selected:
            assert len(row['text']) >= 2 and len(row['text']) == row['length']
            assert base.sha(row['text'].encode('utf-8')) == row['UTF8_sha256']
            by_pair[row['text'][:2]].append(row)
        grouped[aid] = by_pair
        coverage.append({'inventory': aid, 'eligible': len(selected), 'unsupported': 518 - len(selected),
            'distinct_digraphs': len(by_pair), 'allowed_v': len(lib.allowed(len(alphabet))),
            'complete_key_proposals': len(by_pair) * len(lib.allowed(len(alphabet)))})
    assert [(r['eligible'], r['unsupported'], r['distinct_digraphs'], r['allowed_v'], r['complete_key_proposals']) for r in coverage] == [
        (170, 348, 52, 56, 2912), (266, 252, 65, 53, 3445), (263, 255, 58, 52, 3016), (388, 130, 72, 49, 3528)]
    return grouped, coverage


def old_coverage(base, inputs):
    packets = {name: json.loads(base.pinned(OLD + name, pin, inputs)) for name, pin in OLD_PINS.items()}
    manifest = packets['MANIFEST.json']; assert manifest['source']['SHA256'] == LIB_PIN
    for name in ('MODELS.json', 'MODEL_SUMMARIES.json', 'RESULT.json'):
        assert next(r for r in manifest['artifacts'] if r['path'] == name)['SHA256'] == OLD_PINS[name]
    assert packets['RESULT.json']['counts']['INVALID_COMPLETE_KEY'] == 6380 and packets['RESULT.json']['complete_keys_unvisited'] == 0
    assert packets['COMPLETION_CHECK.json']['failure_witnesses'] == 6380 and packets['COMPLETION_CHECK.json']['all_keys_visited']
    models = {r['id']: r for r in packets['MODELS.json']}
    for summary in packets['MODEL_SUMMARIES.json']:
        model = models[summary['model']]
        assert summary['status'] == 'COMPLETE' and summary['counts'] == {'INVALID_COMPLETE_KEY': model['size']}
    assert len(models) == 210
    return models


def actual(args, lib, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    control = controls(lib, base); inputs = []
    base.pinned(LIB, LIB_PIN, inputs); base.pinned(lib.BASE, lib.BASE_PIN, inputs)
    grouped, coverage = source_groups(lib, base, inputs); old = old_coverage(base, inputs)
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    base.save(out / 'CONTROLS.json', control); base.save(out / 'SOURCE_COVERAGE.json', coverage)
    began = time.monotonic(); base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': base.sha(source), 'cap_seconds': LIMIT,
        'complete_key_proposals': 12901, 'exact_old_keys_transferred_only': True})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    wire = {name: canonical[name]['values'][1:] for name in base.NAMES}
    assert len({tuple(wire[n][:2]) for n in ('east1', 'west1', 'east2', 'east4', 'west4', 'east5')}) == 1
    observed = wire['east1'][:2]; counts, by_inventory = collections.Counter(), {}; origins = collections.defaultdict(list); valid_keys = []
    capped = False; serial = 0
    with gzip.open(generated / 'KEY_ROWS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as keys, \
         gzip.open(generated / 'SOURCE_CHECKS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as checks, \
         gzip.open(generated / 'OUTPUT_ROWS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as outputs:
        for aid, alphabet in base.ALPHABETS.items():
            local = collections.Counter()
            for pair, refs in sorted(grouped[aid].items()):
                for v in lib.allowed(len(alphabet)):
                    if time.monotonic() - began > LIMIT:
                        capped = True; break
                    serial += 1; case = f'K{serial:05d}'; a, rho = derive(pair, alphabet, v, observed)
                    counts['derived_complete_keys'] += 1; local['derived_complete_keys'] += 1
                    key = {'case': case, 'inventory': aid, 'v': v, 'a': a, 'rho': rho, 'two_character_crib': pair,
                           'source_ids': [r['id'] for r in refs], 'free_entries_filled': 0}
                    if a == 1:
                        model = old[aid + f':v{v:02d}']; first = alphabet.index(pair[0])
                        assert first < model['size'] and rho == (observed[0] - first - v) % 83
                        counts['old_unit_slope_complete_key_transfers'] += 1; local['old_unit_slope_complete_key_transfers'] += 1
                        base.emit(keys, {**key, 'status': 'OLD_ALL_NINE_FAILURE_TRANSFER', 'old_model': model['id'],
                            'source_associations_not_newly_checked': len(refs)})
                        continue
                    counts['new_complete_keys_source_checked'] += 1; local['new_complete_keys_source_checked'] += 1
                    fitting = []
                    for row in refs:
                        checked = crib_check(row, alphabet, a, rho, v, wire, lib)
                        counts['new_source_rows_checked'] += 1; counts['member_crib_checks'] += len(checked)
                        matches = all(r['failure'] is None for r in checked)
                        counts['WHOLE_SOURCE_FIT' if matches else 'SOURCE_CONTRADICTION'] += 1
                        base.emit(checks, {'case': case, 'source': row['id'], 'group': row['group'], 'whole_source_fit': matches,
                            'member_checks': checked})
                        if matches:
                            fitting.append(row)
                    if not fitting:
                        base.emit(keys, {**key, 'status': 'NO_WHOLE_SOURCE_FIT'})
                        continue
                    counts['new_keys_with_whole_source_fit'] += 1; local['new_keys_with_whole_source_fit'] += 1
                    decoded, failures = {}, {}
                    for name in base.NAMES:
                        text, failure = read_message(wire[name], alphabet, a, rho, v, lib)
                        decoded[name], failures[name] = text, failure; counts['message_prefixes_reencrypted'] += 1
                        if failure is None:
                            counts['full_messages_reencrypted'] += 1
                    invalid_key = any(f is not None for f in failures.values())
                    for name, text in decoded.items():
                        known = base.known_prefix(fitting, name, wire)
                        assert text[:len(known)] == known
                        uncribbed = text[len(known):]
                        base.emit(outputs, {'case': case, 'message': name, 'text_before_invalid_or_end': text,
                            'known_prefix': len(known), 'failure': failures[name], 'key_known_invalid': invalid_key})
                        if uncribbed:
                            origins[uncribbed].append({'case': case, 'message': name, 'canonical_start': len(known) + 1,
                                'candidate_known_invalid': invalid_key, 'message_known_invalid': failures[name] is not None})
                    if not invalid_key:
                        assert len({decoded[n][:24] for n in ('east1', 'west1', 'east2')}) == 1
                        assert len({decoded[n][:20] for n in ('east4', 'west4', 'east5')}) == 1
                        valid_keys.append({**key, 'fitting_sources': [r['id'] for r in fitting], 'texts': decoded})
                    base.emit(keys, {**key, 'status': 'INVALID_COMPLETE_KEY' if invalid_key else 'FULLY_VALID_NINE_NEEDS_READING',
                        'fitting_sources': [r['id'] for r in fitting], 'message_failures': failures})
                if capped:
                    break
            by_inventory[aid] = dict(local)
            if capped:
                break
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'all_origins_known_invalid': all(r['candidate_known_invalid'] for r in refs),
               'sample_origins': refs[:3]} for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in origins[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'VALID_KEYS.json', valid_keys); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet or valid_keys else 'NOTHING', 'is_SIGNAL': False,
        'time': base.now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT, 'counts': dict(counts),
        'inventory_counts': by_inventory, 'total_complete_key_proposals': 12901, 'unvisited_complete_keys': 12901 - serial,
        'fully_valid_nine_message_keys': len(valid_keys), 'unique_reading_items': len(packet),
        'unique_reading_characters': sum(len(r['text']) for r in packet), 'free_key_entries_filled': 0,
        'frame': 'c0metadata/c1text/header15carry/commonreset',
        'limits': 'Same43 action/consecutive ranks; affine initial card numbering only.518 stored source rows unchanged. Unit-slope keys transfer prior all-nine failure, not new per-group source tests. No arbitrary book or alphabet fitting.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': base.sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': base.sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()], 'dependencies': 'Python3.12 standard library; pinned43/37 helpers and committed source/coverage receipts',
        'regeneration': 'python scripts/tier1_affine_prefix_right.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output path; all actual inputs committed/pinned, bulk ignored; gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'prepare', 'actual')); parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args(); lib, base = library()
    if args.mode == 'controls':
        print(json.dumps(controls(lib, base), indent=2))
    elif args.mode == 'prepare':
        _, coverage = source_groups(lib, base, [])
        print(json.dumps({'source_only': True, 'canonical_accesses': 0, 'coverage': coverage}, indent=2))
    else:
        actual(args, lib, base)
