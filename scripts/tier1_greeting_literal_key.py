#!/usr/bin/env python3
"""52: one external literal key, exact41 small-alphabet reserved Chaocipher.

No cipher/update/framing variants. Period retained. Prepare is source metadata
and public implementation controls only; actual opens canonical data afterward.
"""
import argparse
import collections
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_greeting_literal_key_20261016'
LIB = 'scripts/tier1_small_chaocipher.py'
LIB_PIN = 'f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63'
REGISTRY = 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
REGISTRY_PIN = 'cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe'
SOURCE = 'results/archive_greeting_source_20261016/SOURCE_RECEIPT.json'
SOURCE_PIN = 'ce85d6eec043ce6b712fff88b34809a1b1bbfc7ff11f05e6f8e7c4a9db815b57'
CANONICAL = 'data/derived/messages.json'
CANONICAL_PIN = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
GLOBAL_END = datetime(2026, 10, 17, 5, 46, 59, tzinfo=timezone.utc)
LOCAL_END = datetime(2026, 10, 16, 10, 10, tzinfo=timezone.utc)
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def clock_guard():
    assert datetime.now(timezone.utc) < min(GLOBAL_END, LOCAL_END), 'Authorized screen window expired.'


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def pin(path, expected, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == expected, path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': expected})
    return raw


def load_library(inputs):
    pin(LIB, LIB_PIN, inputs)
    spec = importlib.util.spec_from_file_location('immutable41_for52', ROOT / LIB)
    lib = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    pin(lib.BASE, lib.BASE_PIN, inputs)
    return lib, lib.helper()


def anchor(left):
    at = left.index(0)
    return tuple(left[at:] + left[:at])


def metadata(lib, base, inputs):
    receipt = json.loads(pin(SOURCE, SOURCE_PIN, inputs))
    literal = receipt['candidate_localpart']
    assert literal == 'feeble.eyeknower' and len(literal.encode('ascii')) == 16
    word = unicodedata.normalize('NFC', literal).upper()
    assert word == 'FEEBLE.EYEKNOWER' and '.' in word
    records = [json.loads(line) for line in pin(REGISTRY, REGISTRY_PIN, inputs).splitlines()]
    assert len(records) == 1176
    models, unsupported, comparisons = [], [], []
    for aid, alphabet in base.ALPHABETS.items():
        missing = sorted(set(word) - set(alphabet))
        if missing:
            unsupported.append({'inventory': aid, 'alphabet': alphabet, 'missing': missing, 'nominal_rotations': 83})
            continue
        left, right = lib.books(word, alphabet)
        pair = anchor(left), tuple(right)
        aliases, eligible = [], 0
        for record in records:
            old = unicodedata.normalize('NFC', record['seed_spelling'].upper())
            if not set(old) <= set(alphabet):
                continue
            eligible += 1
            old_left, old_right = lib.books(old, alphabet)
            if (anchor(old_left), tuple(old_right)) == pair:
                aliases.append(record['id'])
        comparisons.append({'inventory': aid, 'eligible_prior_keyword_origins': eligible,
                            'cyclic_left_and_exact_right_aliases': aliases})
        models.append({'id': 'PUBLIC_LOCALPART:' + aid, 'inventory': aid, 'alphabet': alphabet,
                       'size': len(alphabet), 'word': word, 'left_base': left, 'right_base': right,
                       'left_bytes_SHA256': sha(bytes(left)), 'right_bytes_SHA256': sha(bytes(right)),
                       'old_aliases': aliases})
    literal_matches = [r['id'] for r in records
                       if literal.casefold() in (r['word'].casefold(), r['seed_spelling'].casefold())]
    assert not literal_matches
    assert [r['inventory'] for r in unsupported] == ['EN27', 'FI30']
    assert [r['inventory'] for r in models] == ['EN31', 'FI34']
    report = {'status': 'SOURCE_METADATA_ONLY', 'canonical_accesses': 0, 'literal': literal,
              'normalization': 'NFC-uppercase, period retained', 'word': word,
              'old_keyword_origins': len(records), 'literal_casefold_matches': literal_matches,
              'book_pair_comparisons': comparisons, 'supported_models': 2,
              'supported_nominal_rotations': 166, 'derived_complete_keys': 65,
              'first_card_invalid_rotations': 101, 'unsupported_models': unsupported,
              'unsupported_nominal_rotations_NOT_tests': 166}
    return models, report


def evaluate(lib, model, rho, wire, names):
    """Stop before state update at the first out-of-inventory identity."""
    texts, events, failure, valid_messages = {}, 0, None, []
    for mi, name in enumerate(names):
        left = lib.rotate(model['left_base'], rho)
        right = list(model['right_base'])
        ids = []
        for t, cipher in enumerate(wire[name]):
            right = lib.pin_right(right)
            j = left.index(cipher)
            identity = right[j]
            events += 1
            if identity >= model['size']:
                failure = {'message': name, 'canonical_index': t + 1, 'text_index': t,
                           'observed_cipher': cipher, 'decoded_unused_card': identity,
                           'selected_position': j, 'state_update_at_invalid': False,
                           'message_slots_not_evaluated_after_invalid': len(wire[name]) - t - 1,
                           'later_messages_not_evaluated': list(names[mi + 1:])}
                break
            ids.append(identity)
            left, right = lib.standard_update(left, right, j)
        text = ''.join(model['alphabet'][p] for p in ids)
        assert lib.encrypt_ids(ids, lib.rotate(model['left_base'], rho), model['right_base'])[0] == wire[name][:len(ids)]
        texts[name] = text
        if failure:
            failure['valid_prefix'] = text
            break
        valid_messages.append(name)
    return failure, texts, events, valid_messages


def controls(lib, base, models, inputs):
    independent = lib.oracle(base, inputs)
    ref = json.loads(pin(lib.CONTROL, lib.CONTROL_PIN, inputs))['control26']
    left, right = list(ref['left']), list(ref['right'])
    out, states = [], []
    for ch in ref['plaintext']:
        j = right.index(ch)
        out.append(left[j])
        assert lib.standard_update(left, right, j, 13) == independent(left, right, j, 13)
        left, right = independent(left, right, j, 13)
        states.append((left, right))
    assert ''.join(out) == ref['ciphertext']
    assert ''.join(states[0][0]) == ref['after_first_W_left']
    assert ''.join(states[0][1]) == ref['after_first_W_right']
    fixtures = []
    for seed, model in zip(range(52300, 52304), models * 2, strict=True):
        rng = random.Random(seed)
        alphabet = model['alphabet']
        rho = rng.randrange(83)
        text = alphabet + alphabet[0] * 3 + ''.join(rng.choice(alphabet) for _ in range(224 - len(alphabet) - 3))
        ids = [alphabet.index(ch) for ch in text]
        initial_left = lib.rotate(model['left_base'], rho)
        cipher, all_states = lib.encrypt_ids(ids, initial_left, model['right_base'])
        assert (cipher, all_states) == lib.encrypt_ids(ids, initial_left, model['right_base'], independent)
        assert lib.decode_ids(cipher, initial_left, model['right_base']) == (ids, all_states)
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        assert lib.derive(model['left_base'], model['right_base'], ids[0], cipher[0]) == rho
        first = [lib.decode_ids(cipher[:1], lib.rotate(model['left_base'], r), model['right_base'])[0][0]
                 for r in range(83)]
        assert set(first) == set(range(83))
        derived = {lib.derive(model['left_base'], model['right_base'], p, cipher[0]) for p in range(model['size'])}
        assert derived == {r for r, p in enumerate(first) if p < model['size']}
        assert len(derived) == model['size']
        body, body_states = lib.decode_ids(cipher[15:], *all_states[14])
        assert body == ids[15:] and body_states == all_states[15:]
        failure, texts, count, complete = evaluate(lib, model, rho, {'public': cipher}, ('public',))
        assert failure is None and texts == {'public': text} and complete == ['public'] and count == 224
        injected = ids[:17] + [model['size']] + ids[17:]
        invalid, _ = lib.encrypt_ids(injected, initial_left, model['right_base'])
        bad, prefix, used, complete = evaluate(lib, model, rho, {'public': invalid}, ('public',))
        assert bad['canonical_index'] == 18 and bad['decoded_unused_card'] == model['size']
        assert prefix == {'public': text[:17]} and used == 18 and not complete
        for j in range(1, 83):
            assert lib.standard_update(initial_left, lib.pin_right(model['right_base']), j) == independent(
                initial_left, lib.pin_right(model['right_base'], True), j, 41)
        fixtures.append({'public_seed': seed, 'inventory': model['inventory'], 'word': model['word'], 'rho': rho,
                         'text_characters': 224, 'text_UTF8_SHA256': sha(text.encode('utf-8')),
                         'cipher_bytes_SHA256': sha(bytes(cipher)), 'independent_full_state_events': 224,
                         'header_carry_first_rotation_exhaustion_no_repeats_reencryption': True,
                         'injected_invalid_stop_before_update': True})
    return {'status': 'PASS', 'published26_control': True, 'public_given_key_cases': fixtures,
            'independent_full_state_events': 896, 'all_nonzero_position_move_checks': 328,
            'fitted_unknown_key_or_blind_gate_credit': 0, 'canonical_accesses': 0}


def artifacts(out):
    return [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
            for p in sorted(out.rglob('*')) if p.is_file() and p.name != 'MANIFEST.json']


def manifest(out):
    source = Path(__file__).read_bytes()
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
                                          'bytes': len(source), 'SHA256': sha(source)},
        'artifacts': artifacts(out), 'dependencies': 'Python3.12 standard library; pinned41/37 pure functions and oracle',
        'regeneration': ['python scripts/tier1_greeting_literal_key.py prepare --out FRESH_OUTPUT',
                         'python scripts/tier1_greeting_literal_key.py actual --out FRESH_OUTPUT'],
        'limits': 'Use a new owned output path inside the repo. Original clock caps enforced. No historical folder deletion.'})


def prepare(out):
    clock_guard()
    assert not out.exists(), 'Fresh output directory required.'
    inputs = []
    lib, base = load_library(inputs)
    models, overlap = metadata(lib, base, inputs)
    assert all(not r['old_aliases'] for r in models), 'Transfer old key coverage; do not rerun it.'
    checks = controls(lib, base, models, inputs)
    out.mkdir(parents=True)
    (out / 'generated').mkdir()
    (out / 'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    save(out / 'OVERLAP.json', overlap)
    save(out / 'MODELS.json', models)
    save(out / 'CONTROLS.json', checks)
    save(out / 'INPUTS_PREPARE.json', inputs)
    save(out / 'PREPARE.json', {'status': 'PASS_BEFORE_CANONICAL', 'time': now(),
        'source_SHA256': sha(Path(__file__).read_bytes()), 'canonical_accesses': 0,
        'pre_actual_artifacts': artifacts(out)})
    manifest(out)
    print(json.dumps({'status': 'PASS_BEFORE_CANONICAL', 'old_key_aliases': 0, 'new_complete_keys': 65,
                      'unsupported_models': 2, 'control_cases': 4, 'canonical_accesses': 0}, indent=2))


def actual(out):
    clock_guard()
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Do not repeat an actual run in this output.'
    prepared = json.loads((out / 'PREPARE.json').read_text(encoding='ascii'))
    assert prepared['status'] == 'PASS_BEFORE_CANONICAL'
    assert sha(Path(__file__).read_bytes()) == prepared['source_SHA256']
    for row in prepared['pre_actual_artifacts']:
        assert sha((out / row['path']).read_bytes()) == row['SHA256']
    inputs = json.loads((out / 'INPUTS_PREPARE.json').read_text(encoding='ascii'))
    for row in inputs:
        assert sha((ROOT / row['path']).read_bytes()) == row['SHA256']
    lib, base = load_library(inputs)
    models = json.loads((out / 'MODELS.json').read_text(encoding='ascii'))
    assert json.loads((out / 'CONTROLS.json').read_text(encoding='ascii'))['status'] == 'PASS'
    began = time.monotonic()
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': prepared['source_SHA256'],
                                      'cap_seconds': LIMIT, 'complete_keys': 65})
    canonical = json.loads(pin(CANONICAL, CANONICAL_PIN, inputs))['messages']
    names = tuple(base.NAMES)
    wire = {name: canonical[name]['values'][1:] for name in names}
    counts, conflicts, trials, coverage, valid, origins = collections.Counter(), collections.Counter(), [], [], [], collections.defaultdict(list)
    capped = False
    for model in models:
        rotations = [lib.derive(model['left_base'], model['right_base'], p, wire['east1'][0])
                     for p in range(model['size'])]
        assert len(set(rotations)) == model['size']
        coverage.append({'model': model['id'], 'valid_first_rotations': rotations,
                         'first_card_invalid_rotations': sorted(set(range(83)) - set(rotations))})
        for first_id, rho in enumerate(rotations):
            if time.monotonic() - began > LIMIT:
                capped = True
                break
            clock_guard()
            failure, texts, events, complete = evaluate(lib, model, rho, wire, names)
            assert texts['east1'] and texts['east1'][0] == model['alphabet'][first_id]
            counts['complete_keys_checked'] += 1
            counts['numeric_events_examined_including_terminal_invalid'] += events
            counts['ordinary_valid_prefix_reencryptions'] += sum(bool(text) for text in texts.values())
            counts['complete_valid_message_checks'] += len(complete)
            status = 'INVALID_COMPLETE_KEY' if failure else 'FULLY_VALID_NINE_NEEDS_READING'
            counts[status] += 1
            case = model['id'] + ':rho' + str(rho)
            trials.append({'case': case, 'rho': rho, 'first_plaintext_id': first_id,
                           'first_character_crib': model['alphabet'][first_id], 'status': status,
                           'failure': failure, 'fully_valid_messages': complete, 'free_key_entries': 0})
            if failure:
                conflicts[str(failure['canonical_index'])] += 1
            else:
                for group, k in ((('east1', 'west1', 'east2'), 24), (('east4', 'west4', 'east5'), 20)):
                    assert len({texts[name][:k] for name in group}) == 1
                valid.append({'case': case, 'texts': texts})
            for name, text in texts.items():
                # Only the first character is a crib; source keyword is not plaintext.
                tail = text[1:]
                if tail:
                    origins[tail].append({'case': case, 'message': name, 'canonical_start': 2,
                                          'known_invalid_key': failure is not None})
        if capped:
            break
    packet = [{'id': i, 'text': text, 'characters': len(text), 'origins': refs,
               'all_origins_known_invalid': all(r['known_invalid_key'] for r in refs)}
              for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    save(out / 'TRIALS.json', trials)
    save(out / 'FIRST_CHAR_COVERAGE.json', coverage)
    save(out / 'VALID_KEYS.json', valid)
    save(out / 'READING_PACKET.json', packet)
    save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet or valid else 'NOTHING',
              'is_SIGNAL': False, 'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'cap_seconds': LIMIT, 'counts': dict(counts), 'complete_keys_total': 65,
              'complete_keys_unvisited': 65 - counts['complete_keys_checked'],
              'first_card_invalid_rotation_preclusions': 101,
              'unsupported_nominal_rotations_NOT_tests': 166,
              'first_failure_canonical_indices': dict(sorted(conflicts.items(), key=lambda r: int(r[0]))),
              'fully_valid_nine_message_keys': len(valid), 'unique_reading_items': len(packet),
              'unique_reading_characters': sum(len(row['text']) for row in packet),
              'ordinary_full_message_reencryptions': counts['complete_valid_message_checks'],
              'free_key_entries_filled': 0,
              'frame': 'exact41 c0metadata/c1text/header15carry/commonreset; all first letters derive rho',
              'scope': 'ONE public literal source key, period retained; EN31/FI34 exact41 card constructors/mutations only. '
                       'EN27/FI30 unsupported. First invalid identity stops before update. Later messages not tested after E1 failure. '
                       'Invalid prefixes cannot validate a rejected complete key. No all-family/AES claim.'}
    save(out / 'RESULT.json', result)
    manifest(out)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    target = args.out.resolve()
    assert target.is_relative_to(ROOT / 'results'), 'Output must stay within the repository results directory.'
    (prepare if args.mode == 'prepare' else actual)(target)
