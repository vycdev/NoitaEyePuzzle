#!/usr/bin/env python3
"""54: full tablet-source crib, exact27 affine actions; prior transfers first."""
import argparse
import collections
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_tablet_affine_20261016'
LIB = 'scripts/tier1_letter_affine_logs.py'
LIB_PIN = '134e74e76230e0e9f9de02fcbd85a59f5c94c3e5bf47bd757b8d263dbfa4e4cd'
FIELDS = 'results/tier1_final_tablet_keys_20261011/generated/CURRENT_EN_FIELDS.json'
ESCAPES = 'results/tier1_final_tablet_keys_20261011/generated/ESCAPE_AUDIT.json'
OLD_SOURCE = 'results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json'
OLD_TRIALS = 'results/tier1_letter_affine_logs_20261015/generated/TRIALS.jsonl.gz'
CANONICAL = 'data/derived/messages.json'
PINS = {LIB: LIB_PIN,
    FIELDS: '7ad3a4c81d6cc7934702479dcf70cf3ee6ae11e6601befd4aaa881a70293fe80',
    ESCAPES: 'f0d576a333eca4d43c3ceabf02353c600befc218ac50193941b442a41644e8dd',
    OLD_SOURCE: '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
    OLD_TRIALS: '81e83460d19bd93d8000de8bf1c4033f8b1fa39b6158e2597cc78f6dcf5e9440',
    CANONICAL: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
END = datetime(2026, 10, 16, 10, 30, tzinfo=timezone.utc)
GLOBAL_END = datetime(2026, 10, 17, 5, 46, 59, tzinfo=timezone.utc)
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def guard():
    assert datetime.now(timezone.utc) < min(END, GLOBAL_END), 'Original research window expired.'


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def pinned(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def library(inputs):
    pinned(LIB, inputs)
    spec = importlib.util.spec_from_file_location('immutable27_for54', ROOT / LIB)
    lib = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    assert len(lib.LOG) == 82 and set(lib.LOG) == set(range(1, 83))
    return lib


def normalize(text, fmt):
    text = unicodedata.normalize('NFC', text.replace('\\n', ' ').upper())
    allowed = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6')
    if fmt == 'L':
        return ''.join(ch for ch in text if ch in allowed)
    assert fmt == 'S'
    return ' '.join(''.join(ch for ch in text if ch in allowed or ch.isspace()).split())


def coefficient_rows(text, letters):
    u = len(letters)
    where = {ch: i for i, ch in enumerate(letters)}
    counts = [0] * u
    counts[where[text[0]]] = 1
    rows = []
    for ch in text[1:]:
        row = counts[:] + [0] * u
        row[u + where[ch]] = 1
        rows.append(row)
        counts[where[ch]] += 1
    return rows


def old_singles(inputs):
    source = json.loads(pinned(OLD_SOURCE, inputs))['hypotheses']
    assert len(source) == 312
    wanted = {r['id'] for r in source}
    single = {}
    for line in gzip.decompress(pinned(OLD_TRIALS, inputs)).splitlines():
        row = json.loads(line)
        if row['id'] in wanted:
            assert row['id'] not in single
            single[row['id']] = row
        if len(single) == len(source):
            break
    assert set(single) == wanted
    return [(r, single[r['id']]) for r in source if r['group'] == 'G24']


def source_models(lib, inputs):
    packet = json.loads(pinned(FIELDS, inputs))
    audit = json.loads(pinned(ESCAPES, inputs))
    assert len(packet['rows']) == 28 and audit['field_count_with_backslash'] == 13
    assert not packet['Finnish_column_present']
    prior = old_singles(inputs)
    assert normalize(' A\\nB, 2c! ', 'L') == 'ABC'
    assert normalize(' A\\nB, 2c! ', 'S') == 'A B C'
    sources, models, dedup = [], [], {}
    for field in packet['rows']:
        raw_text = field['literal']
        assert sha(raw_text.encode('utf-8')) == field['literal_UTF8_sha256']
        for fmt in ('L', 'S'):
            full = normalize(raw_text, fmt)
            origin = {'localization_key': field['localization_key'], 'format': fmt,
                      'raw_field_UTF8_SHA256': field['literal_UTF8_sha256'], 'normalized_characters': len(full)}
            if len(full) < 98:
                sources.append({**origin, 'status': 'TOO_SHORT_NOT_TESTED'})
                continue
            text = full[:98]
            if text in dedup:
                model = dedup[text]
                model['origins'].append(origin)
                sources.append({**origin, 'status': 'EXACT_SOURCE_ALIAS', 'model': model['id']})
                continue
            aid = [key for key, alphabet in lib.ALPHABETS.items() if set(text) <= set(alphabet)]
            assert aid
            model = {'id': f'T{len(models) + 1:03d}', 'text': text, 'UTF8_SHA256': sha(text.encode('utf-8')),
                     'origins': [origin], 'membership_aliases': aid, 'active_letters': ''.join(sorted(set(text)))}
            matches = []
            for old, trial in prior:
                if text.startswith(old['text']) and trial['status'] in ('LINEAR_CONTRADICTION', 'FORCED_B_COLLISION'):
                    matches.append({'old_crib': old['id'], 'prefix_characters': len(old['text']), 'status': trial['status']})
            model['transferred_prior_contradictions'] = matches
            if matches:
                model['status'] = 'PRIOR_PREFIX_CLOSED'
            else:
                rows = coefficient_rows(text, model['active_letters'])
                n = len(model['active_letters']) * 2
                spaces = [lib.Space([(row, 0) for row in rows], n, p) for p in (2, 41)]
                ranks = [len(s.rows) for s in spaces]
                model['source_ranks'] = ranks
                model['source_variables'] = n
                model['source_nullities'] = [n - rank for rank in ranks]
                model['status'] = 'READY_NEW_FULL_RANK' if ranks == [n, n] else 'RANK_DEFICIENT_UNCLEAR'
            sources.append({**origin, 'status': model['status'], 'model': model['id']})
            models.append(model)
            dedup[text] = model
    return sources, models


def public_controls(lib, models):
    ready = [r for r in models if r['status'] == 'READY_NEW_FULL_RANK']
    if not ready:
        return {'status': 'NOT_LAUNCHED_NO_NEW_IDENTIFIABLE_SOURCE', 'canonical_accesses': 0,
                'blind_recovery_credit': 0}
    fixtures = []
    for i, seed in enumerate(range(54300, 54304)):
        model = ready[i % len(ready)]
        alphabet_id = model['membership_aliases'][i % len(model['membership_aliases'])]
        alphabet = lib.ALPHABETS[alphabet_id]
        rng = random.Random(seed)
        intercepts = rng.sample(range(1, 83), len(alphabet))
        actions = {ch: [rng.randrange(1, 83), b] for ch, b in zip(alphabet, intercepts, strict=True)}
        active = model['active_letters']
        rho = rng.randrange(83)
        tail = ''.join(rng.choice(active) for _ in range(64))
        full = model['text'] + tail
        cipher = lib.literal_encrypt(full, actions, rho)
        assert cipher == lib.scalar_encrypt(full, actions, rho)
        result, spaces = lib.system([(model['text'], cipher)])
        expected = {ch: actions[ch] for ch in active}
        assert result['status'] == 'IDENTIFIED_ACTIVE_ACTIONS' and result['identified_actions'] == expected
        decoded, stop, got_rho = lib.forced_decode(cipher, active, spaces, full[0], cipher[0])
        assert decoded == full and stop == 'COMPLETE_CONDITIONAL' and got_rho == rho
        assert lib.literal_encrypt(decoded, expected, rho) == cipher
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        unused = next((ch for ch in alphabet if ch not in active), None)
        if unused is not None:
            probe = model['text'] + tail[:20] + unused + tail[20:]
            probe_cipher = lib.literal_encrypt(probe, actions, rho)
            prefix, stopped, recovered = lib.forced_decode(probe_cipher, active, spaces, full[0], cipher[0])
            assert prefix == probe[:118] and stopped == 'UNFORCED' and recovered == rho
        # Deck at header boundary: scalar state and literal composition agree.
        deck = [(j + rho) % 83 for j in range(83)]
        alpha, beta = 1, rho
        for t, ch in enumerate(full):
            a, b = actions[ch]
            deck = [deck[(a * j + b) % 83] for j in range(83)]
            alpha, beta = alpha * a % 83, (beta + alpha * b) % 83
            assert deck == [(alpha * j + beta) % 83 for j in range(83)] and deck[0] == cipher[t]
        fixtures.append({'public_seed': seed, 'source_model': model['id'], 'alphabet': alphabet_id,
                         'active_letters': len(active), 'rho': rho, 'tail_characters': 64,
                         'literal_scalar_full_state_events': len(full), 'unused_action_stop_checked': unused is not None,
                         'source_rank': result['ranks'], 'exact_active_actions_rho_tail_and_reencryption': True})
    return {'status': 'PASS', 'public_given_key_controls': fixtures, 'blind_recovery_credit': 0,
            'canonical_accesses': 0, 'uncribbed_control_characters': 256,
            'limits': 'Public supplied actions, exact full-rank linear identification; no unknown-key search or blind calibration.'}


def artifact_rows(out):
    return [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
            for p in sorted(out.rglob('*')) if p.is_file() and p.name != 'MANIFEST.json']


def manifest(out):
    source = Path(__file__).read_bytes()
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
        'bytes': len(source), 'SHA256': sha(source)}, 'artifacts': artifact_rows(out),
        'dependencies': 'Python3.12 standard library; pinned27 arithmetic/model, cached source fields/old single statuses',
        'regeneration': ['python scripts/tier1_tablet_affine_crib.py prepare --out FRESH_OWNED_RESULTS_PATH',
                         'python scripts/tier1_tablet_affine_crib.py actual --out FRESH_OWNED_RESULTS_PATH'],
        'limits': 'Fresh path under repository results; original window guards retained. No historical result deletion.'})


def prepare(out):
    guard()
    assert not out.exists(), 'Fresh output required.'
    inputs = []
    lib = library(inputs)
    sources, models = source_models(lib, inputs)
    controls = public_controls(lib, models)
    counts = collections.Counter(r['status'] for r in models)
    result = {'status': 'READY_NEW_FULL_RANK' if counts['READY_NEW_FULL_RANK'] else 'PREPARATION_STOPPED',
              'time': now(), 'fields': 28, 'source_format_instances': len(sources),
              'too_short_instances': sum(r['status'] == 'TOO_SHORT_NOT_TESTED' for r in sources),
              'long_instances': sum(r['status'] != 'TOO_SHORT_NOT_TESTED' for r in sources),
              'distinct_long_sources': len(models), 'source_statuses': dict(counts),
              'membership_alias_cases': sum(len(r['membership_aliases']) for r in models),
              'canonical_accesses': 0, 'actual_cipher_trials': 0, 'is_SIGNAL': False,
              'source_limit': 'Current English values with October reference provenance; not authenticated October wording.',
              'normalization': 'Expand literal backslash+n to SPACE, NFC-uppercase; L letters A-Z/ÅÄÖ only; S same letters/whitespace collapsed; first98 only.'}
    out.mkdir(parents=True)
    (out / 'generated').mkdir()
    (out / 'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    save(out / 'generated/MODELS.json', models)
    save(out / 'SOURCE_ROWS.json', sources)
    save(out / 'MODEL_METADATA.json', [{k: v for k, v in m.items() if k != 'text'} for m in models])
    save(out / 'CONTROLS.json', controls)
    save(out / 'INPUTS_PREPARE.json', inputs)
    save(out / 'PREPARE.json', {**result, 'source_SHA256': sha(Path(__file__).read_bytes()),
                               'pre_actual_artifacts': artifact_rows(out)})
    manifest(out)
    print(json.dumps(result, indent=2))


def contradiction_certificate(equations, n, prime):
    basis = {}
    m = len(equations)
    for i, (coeff, value) in enumerate(equations):
        row = [x % prime for x in coeff]
        rhs = value % prime
        weights = [0] * m
        weights[i] = 1
        for pivot in sorted(basis):
            factor = row[pivot]
            if factor:
                old, old_rhs, old_weights = basis[pivot]
                row = [(x - factor * y) % prime for x, y in zip(row, old, strict=True)]
                rhs = (rhs - factor * old_rhs) % prime
                weights = [(x - factor * y) % prime for x, y in zip(weights, old_weights, strict=True)]
        pivot = next((j for j, x in enumerate(row) if x), None)
        if pivot is None:
            if rhs:
                assert all(sum(w * c[j] for w, (c, _) in zip(weights, equations, strict=True)) % prime == 0 for j in range(n))
                assert sum(w * v for w, (_, v) in zip(weights, equations, strict=True)) % prime == rhs
                return {'prime': prime, 'weights': weights, 'nonzero_residual': rhs,
                        'first_bad_equation': i, 'canonical_index': i + 2}
        else:
            inv = pow(row[pivot], -1, prime)
            basis[pivot] = ([x * inv % prime for x in row], rhs * inv % prime,
                            [x * inv % prime for x in weights])
    return None


def actual(out):
    guard()
    prepared = json.loads((out / 'PREPARE.json').read_text(encoding='ascii'))
    assert prepared['status'] == 'READY_NEW_FULL_RANK', 'No new identifiable source: actual access prohibited.'
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Actual already started; do not repeat.'
    assert prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    for row in prepared['pre_actual_artifacts']:
        assert sha((out / row['path']).read_bytes()) == row['SHA256']
    inputs = json.loads((out / 'INPUTS_PREPARE.json').read_text(encoding='ascii'))
    for row in inputs:
        assert sha((ROOT / row['path']).read_bytes()) == row['SHA256']
    lib = library(inputs)
    assert json.loads((out / 'CONTROLS.json').read_text(encoding='ascii'))['status'] == 'PASS'
    models = json.loads((out / 'generated/MODELS.json').read_text(encoding='ascii'))
    ready = [r for r in models if r['status'] == 'READY_NEW_FULL_RANK']
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': prepared['source_SHA256'],
                                      'new_source_cases': len(ready), 'cap_seconds': LIMIT})
    canonical = json.loads(pinned(CANONICAL, inputs))['messages']
    wire = {name: canonical[name]['values'][1:] for name in lib.NAMES}
    assert len(wire['east1']) == 98
    began = time.monotonic()
    counts, trials, outputs, origin_map = collections.Counter(), [], [], collections.defaultdict(list)
    capped = False
    for model in ready:
        if time.monotonic() - began > LIMIT:
            capped = True
            break
        guard()
        spec, spaces = lib.system([(model['text'], wire['east1'])])
        counts[spec['status']] += 1
        counts['new_source_cases_checked'] += 1
        row = {'source_model': model['id'], 'membership_aliases': model['membership_aliases'],
               'status': spec['status'], 'actual_prefix_ranks': spec['ranks'], 'source_full_ranks': model['source_ranks'],
               'active_letters': spec['letters']}
        equations = lib.equations_for(model['text'], wire['east1'], spec['letters'])
        if spec['status'] == 'LINEAR_CONTRADICTION':
            witness = next((contradiction_certificate(equations, len(spec['letters']) * 2, p)
                            for p, s in zip((2, 41), spaces, strict=True) if not s.consistent), None)
            assert witness is not None
            row['contradiction_certificate'] = witness
        elif spec['status'] == 'FORCED_B_COLLISION':
            row['collision'] = spec['collision']
        else:
            assert spec['status'] == 'IDENTIFIED_ACTIVE_ACTIONS'
            actions = spec['identified_actions']
            assert len(set(b for a, b in actions.values())) == len(actions)
            rho = (wire['east1'][0] - actions[model['text'][0]][1]) % 83
            assert lib.literal_encrypt(model['text'], actions, rho) == wire['east1']
            row['identified_active_actions'] = actions
            row['rho'] = rho
            row['inactive_actions_unassigned'] = {aid: len(lib.ALPHABETS[aid]) - len(actions) for aid in model['membership_aliases']}
            for name in lib.NAMES:
                text, stop, decoded_rho = lib.forced_decode(wire[name], spec['letters'], spaces,
                                                          model['text'][0], wire['east1'][0])
                assert decoded_rho == rho
                known = min(98, lib.lcp(wire[name], wire['east1']))
                assert text[:known] == model['text'][:known]
                assert lib.scalar_encrypt(text, actions, rho) == wire[name][:len(text)]
                assert lib.literal_encrypt(text, actions, rho) == wire[name][:len(text)]
                counts['identified_prefix_reencryptions'] += 1
                counts['complete_message_reencryptions'] += int(len(text) == len(wire[name]))
                output = {'source_model': model['id'], 'message': name, 'text': text,
                          'known_source_mask': known, 'stop': stop, 'ordinary_reencryption': True,
                          'uncribbed': text[known:], 'unused_actions_not_filled': True}
                outputs.append(output)
                if output['uncribbed']:
                    origin_map[output['uncribbed']].append({'source_model': model['id'], 'message': name,
                                                          'canonical_start': known + 1})
        trials.append(row)
    packet = [{'id': i, 'text': text, 'origins': refs} for i, (text, refs) in enumerate(sorted(origin_map.items()), 1)]
    save(out / 'TRIALS.json', trials)
    save(out / 'generated/OUTPUTS.json', outputs)
    save(out / 'READING_PACKET.json', packet)
    save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING',
              'time': now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT,
              'is_SIGNAL': False, 'counts': dict(counts), 'new_source_cases_total': len(ready),
              'new_source_cases_unvisited': len(ready) - len(trials),
              'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
              'free_action_entries_filled': 0, 'blind_recovery_gate_credit': 0,
              'limits': 'Exact source fields/preprocessing/E1 prefix98 and exact27 affine actions/frame only. '
                        'No rerun of transferred old contradictions or rank-deficient sources. Unknown inactive actions stay unassigned.'}
    save(out / 'RESULT.json', result)
    manifest(out)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    target = args.out.resolve()
    assert target.is_relative_to(ROOT / 'results'), 'Output must stay within repository results.'
    (prepare if args.mode == 'prepare' else actual)(target)
