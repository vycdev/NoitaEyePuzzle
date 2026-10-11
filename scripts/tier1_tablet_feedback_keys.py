"""Literal full-tablet plaintext-feedback autokey coverage; no key fitting/scorer.

Prepare-only runs all known-key fixtures without opening messages.json. Run writes
unjudged transcripts. Finalize records a manual verdict only for an exact pinned
transcript; it never reads or decodes Eye inputs again. Python standard library.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import itertools
import json
from pathlib import Path
import unicodedata

RESULT_DIR = 'results/tier1_tablet_feedback_keys_20261010'
KEY_PATH = 'results/tier1_tablet_phrase_keys_20261010/generated/KEYS.json'
KEY_SHA = '3a9ff8acb2abc3c4df13e42c363235b440adc5bb7d97aec41a3932c7b7919a29'
FEEDBACK_PATH = 'scripts/tier1_plaintext_feedback_autokey.py'
FEEDBACK_SHA = 'db31bab4a539599c7b09e41881b977ff2425b76aa37bfd1592eac3d5780b6606'
KEYWORD_PATH = 'scripts/tier1_keyword_autokey.py'
KEYWORD_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYE_PATH = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
INVENTORY = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz'
                          + '0123456789' + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/='))
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
CONTEXT = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
           'results/tier1_tablet_phrase_keys_20261010/INPUTS.json',
           'results/tier1_tablet_phrase_keys_20261010/RESULT.json',
           'results/tier1_plaintext_feedback_autokey_20261010/INPUTS.json',
           'results/tier1_plaintext_feedback_autokey_20261010/RESULT.json']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path, relative=None):
    data = path.read_bytes()
    return {'path': relative or str(path), 'bytes': len(data), 'sha256': sha(data)}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')


def guarded(path, expected_sha, names, namespace):
    raw = path.read_bytes()
    assert sha(raw) == expected_sha, (path, sha(raw))
    source = raw.decode('utf-8')
    tree = ast.parse(source)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in selected} == set(names)
    assert all(not node.decorator_list for node in selected)
    for node in selected:
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(node))
        forbidden = {'open', 'exec', 'eval', 'compile', '__import__', 'run', 'read_text', 'read_bytes'}
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                assert not (isinstance(n.func, ast.Name) and n.func.id in forbidden)
                assert not (isinstance(n.func, ast.Attribute) and n.func.attr in forbidden)
    module = ast.Module(body=selected, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), str(path) + ':guarded-pure-definitions', 'exec'), namespace)
    return {
        'source': pin(path), 'loaded_functions_only': list(names),
        'function_ast_sha256': {n.name: sha(ast.dump(n, include_attributes=False).encode()) for n in selected},
        'module_imports_main_context_cli_and_input_readers_executed': False,
    }


def load_helpers(root):
    assert len(INVENTORY) == len(set(INVENTORY)) == 82 and INVENTORY == ''.join(sorted(INVENTORY))
    env = {'unicodedata': unicodedata, 'INVENTORY': INVENTORY}
    key_guard = guarded(root / KEYWORD_PATH, KEYWORD_SHA, ['normalize', 'alphabet', 'invert'], env)
    functions = ['decode', 'encode', 'encode_carried_body', 'oracle_encode', 'oracle_decode', 'render']
    feedback_guard = guarded(root / FEEDBACK_PATH, FEEDBACK_SHA, functions, env)
    original_tree = ast.parse((root / FEEDBACK_PATH).read_text(encoding='utf-8'))
    assignment = next(n for n in original_tree.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'INVENTORY' for t in n.targets))
    # This one pinned literal-concatenation/sorted/join expression is evaluated;
    # no other top-level expression, import, function call or CLI executes.
    allowed_calls = [n for n in ast.walk(assignment.value) if isinstance(n, ast.Call)]
    assert len(allowed_calls) == 2
    assert any(isinstance(n.func, ast.Name) and n.func.id == 'sorted' for n in allowed_calls)
    assert any(isinstance(n.func, ast.Attribute) and n.func.attr == 'join' for n in allowed_calls)
    source_inventory = eval(compile(ast.Expression(assignment.value), '<pinned literal inventory>', 'eval'),
                            {'__builtins__': {'sorted': sorted}})
    assert source_inventory == INVENTORY
    return env, {'keyword': key_guard, 'feedback': feedback_guard,
                 'original_inventory_expression_sha256': sha(ast.dump(assignment.value).encode()),
                 'inventory_source_equality': True}


def independent_wire(values, sigma, primer, seed):
    # Queue oracle supplied here independently of the imported recurrence.
    rank = {card: i for i, card in enumerate(sigma)}
    queue = list(primer)
    result = [seed]
    for value in values:
        mask, queue = queue[0], queue[1:] + [value]
        increment = 1 + ((value + mask) % (len(sigma) - 1))
        result.append(sigma[(rank[result[-1]] + increment) % len(sigma)])
    return result


def independent_plain(cipher, sigma, primer):
    rank = {card: i for i, card in enumerate(sigma)}
    queue = list(primer)
    values = []
    for before, after in zip(cipher, cipher[1:]):
        step = (rank[after] - rank[before]) % len(sigma)
        mask = queue[0]
        value = None if step == 0 or mask is None else (step - 1 - mask) % (len(sigma) - 1)
        queue = queue[1:] + [value]
        values.append(value)
    return values


def fixture_case(env, values, sigma, primer, seed):
    rank = [0] * len(sigma)
    for i, card in enumerate(sigma):
        rank[card] = i
    wire = independent_wire(values, sigma, primer, seed)
    assert env['encode'](values, sigma, primer, seed) == wire
    assert env['oracle_encode'](values, sigma, primer, seed) == wire
    decoded, _ = env['decode'](wire, rank, primer)
    assert decoded == values == independent_plain(wire, sigma, primer) == env['oracle_decode'](wire, sigma, primer)
    assert all(a != b for a, b in zip(wire, wire[1:]))
    if len(values) >= 15:
        assert env['encode_carried_body'](values[15:], sigma, primer, values[:15], wire[15]) == wire[16:]
    return wire


def fixtures(env, constructions):
    tiny_count = 0
    for m in [2, 3, 5]:
        for sigma in [list(range(m + 1)), list(reversed(range(m + 1)))]:
            for primer in [[0], [m - 1, 0]]:
                for length in range(5):
                    for values in itertools.product(range(m), repeat=length):
                        for seed in sigma:
                            fixture_case(env, list(values), sigma, primer, seed)
                            tiny_count += 1
    real_count = 0
    long_feedback = []
    source_text = 'Known supplied key roundtrip. NOITA SAMPO. TAMA ON TESTI. A B A! '
    for item in constructions:
        L = len(item['primer'])
        lengths = sorted(set([0, 1, 15, L - 1, L, L + 1, L + 19]))
        for length in lengths:
            values = [(t * 17 + 3) % 82 for t in range(length)]
            for seed in [item['sigma'][0], item['sigma'][82]]:
                fixture_case(env, values, item['sigma'], item['primer'], seed)
                real_count += 1
        text = (source_text * ((L + 50) // len(source_text) + 1))[:L + 31]
        values = [INVENTORY.index(ch) for ch in text]
        for seed in [item['sigma'][0], item['sigma'][82]]:
            wire = fixture_case(env, values, item['sigma'], item['primer'], seed)
            assert env['render'](env['decode'](wire, env['invert'](item['sigma']), item['primer'])[0]) == text
            real_count += 1
        # Unsupported distance zero and lag-L UNKNOWN propagation: no repair.
        wire = [0, 0] + [(i % 83) for i in range(1, 2 * L + 3)]
        decoded, events = env['decode'](wire, list(range(83)), [0] * L)
        assert decoded == independent_plain(wire, list(range(83)), [0] * L)
        assert [i for i, p in enumerate(decoded) if p is None] == [0, L, 2 * L]
        assert events[0]['unsupported_q0'] and events[L]['unknown_feedback'] and events[2 * L]['unknown_feedback']
        assert env['render'](decoded).count('[UNKNOWN]') == 3
        try:
            env['encode'](decoded, list(range(83)), [0] * L, wire[0])
        except AssertionError:
            pass
        else:
            raise AssertionError('UNKNOWN was silently repaired')
        long_feedback.append({'id': item['id'], 'L': L, 'known_plaintext_length': L + 31,
                              'feedback_slots_exercised': 31, 'unsupported_unknown_positions': [0, L, 2 * L]})
    decoded, _ = env['decode']([10, 10, 11, 12, 13, 14, 15], list(range(83)), [0, 0])
    assert decoded == [None, 0, None, 0, None, 0]
    return {'passed_before_first_Eye_read': True, 'tiny_exhaustive_roundtrips': tiny_count,
            'tiny_plain_alphabet_sizes': [2, 3, 5], 'tiny_lengths': [0, 1, 2, 3, 4],
            'fresh_real83_known_supplied_key_cases': real_count, 'full_and_carried_body_roundtrip': True,
            'imported_source_queue_oracles_and_independent_local_oracles_equal': True,
            'empty_singleton_long_primer_and_feedback_after_L_checked': True,
            'all_no_adjacent_repeats': True, 'UNKNOWN_never_repaired': True,
            'unsupported_distance_zero_is_d0_not_legal_q0': True,
            'explicit_small_UNKNOWN_fixture': [None, 0, None, 0, None, 0],
            'long_primer_controls': long_feedback}


def construction(row, env):
    key = row['normalized']
    assert env['normalize'](row['literal']) == key and key
    assert sha(key.encode('utf-8')) == row['normalization_sha256']
    assert not set(key) - set(INVENTORY)
    sigma = env['alphabet'](key, 'numeric_mixed')
    return {'id': row['id'], 'sigma': sigma, 'rank': env['invert'](sigma),
            'primer': [INVENTORY.index(c) for c in key]}


def prepare(root, keys_path, out):
    env, guards = load_helpers(root)
    packet_raw = keys_path.read_bytes()
    assert len(packet_raw) == 115657 and sha(packet_raw) == KEY_SHA
    packet = json.loads(packet_raw)
    rows = packet['keys']
    assert len(rows) == 12 and len({x['id'] for x in rows}) == 12
    assert all(len(x['origins']) == 1 and x['origins'][0]['kind'] == 'October_tablet_whole_quotation' for x in rows)
    constructions = [construction(row, env) for row in rows]
    old_inputs = json.loads((root / 'results/tier1_plaintext_feedback_autokey_20261010/INPUTS.json').read_text(encoding='utf-8'))
    starters = old_inputs['keyword_subset']
    assert len(starters) == 8 and all(x['origins'][0]['kind'] == 'explicit_user_starter' for x in starters)
    old_tuples = {}
    for row in starters:
        c = construction(row, env)
        old_tuples[(INVENTORY, tuple(c['sigma']), tuple(c['primer']))] = row['id']
    aliases = []
    seen = {}
    metadata = []
    for row, c in zip(rows, constructions):
        derived = (INVENTORY, tuple(c['sigma']), tuple(c['primer']))
        alias = old_tuples.get(derived)
        assert alias is None
        duplicate = seen.get(derived)
        seen[derived] = row['id']
        origin = row['origins'][0]
        info = {'id': row['id'], 'orb': origin['orb'], 'variant': origin['variant'],
                'raw_length': len(row['literal']), 'normalized_length': len(row['normalized']),
                'normalized_sha256': row['normalization_sha256'], 'unsupported_character_count': 0,
                'source_member': origin['member'], 'source_member_sha256': origin['member_sha256'],
                'draft_not_final_localization': origin['draft_not_final_localization'],
                'alias_to_previous_starter': alias, 'same_construction_as_phrase': duplicate,
                'derived_tuple_sha256': sha(json.dumps([INVENTORY, c['sigma'], c['primer']], ensure_ascii=True).encode())}
        metadata.append(info)
    fixture = fixtures(env, constructions)
    generated = out / 'generated'
    generated.mkdir(parents=True, exist_ok=True)
    save(generated / 'FIXTURES.json', fixture)
    save(generated / 'KEY_CONSTRUCTIONS.json', {'inventory': INVENTORY, 'keys': constructions})
    # Retain immutable actual script pin separately from subsequent manual verdict.
    executed = Path(__file__).read_bytes()
    (generated / 'EXECUTED_SCRIPT.py').write_bytes(executed)
    context = [pin(root / relative, relative) for relative in CONTEXT]
    ledger = (root / 'notes/IDEAS.md').read_text(encoding='utf-8')
    relevant = [(i + 1, line[:800]) for i, line in enumerate(ledger.splitlines())
                if 'plaintext' in line.lower() and 'feedback' in line.lower()]
    inputs = {'date': '2026-10-10', 'status': 'PREPARED; fixtures passed; no Eye numerical input opened',
              'owned_paths': ['scripts/tier1_tablet_feedback_keys.py', RESULT_DIR + '/'],
              'exact_read_allowlist': CONTEXT + [KEY_PATH, FEEDBACK_PATH, KEYWORD_PATH,
                                               EYE_PATH + ' only after known-key fixtures'],
              'context_pins': context, 'keyword_packet': pin(keys_path, KEY_PATH),
              'guarded_definitions': guards,
              'original_execution_source': pin(Path(__file__), 'scripts/tier1_tablet_feedback_keys.py'),
              'method': {
                  'family': 'unchanged plaintext-feedback ciphertext-rank channel',
                  'inventory': INVENTORY, 'inventory_count': 82, 'P_order': 'increasing Unicode code point, fixed',
                  'R_order': 'keyword numeric_mixed83 only', 'primer': 'P.index(each normalized complete phrase character)',
                  'normalization': 'unchanged NFC-uppercase-NFC then whitespace collapse; no spelling correction',
                  'L': 'full normalized phrase length including spaces and punctuation',
                  'decoder': 'c0 is seed metadata; t=0 belongs c1; d=(R(c[t+1])-R(c[t]))%83; q=d-1; k=primer[t] if t<L else p[t-L]; p=(q-k)%82',
                  'unsupported': 'd=0 or unknown feedback => None/UNKNOWN; never silently repaired; state still follows ciphertext',
                  'forward': 'c[t+1]=sigma[(R(c[t])+1+(p[t]+k[t])%82)%83]',
                  'frame': 'original full canonical forward only; same reset/primer across all nine',
                  'render': 'FULL p includes 15 decoded header units; BODY p[15:] corresponds c16 onward; no reset',
                  'menu': '12 literal phrases x 1 rule x 1 full stream; no alternate settings',
                  'signal': 'substantive coherent English/Finnish under one fixed literal key plus exact numeric reencryption; isolated words/validity are not SIGNAL',
                  'inspection': 'read every one of 108 FULL plaintexts and its carried BODY suffix; no scoring or selection',
                  'isomorphism_limit': 'requires matching primer/feedback context and lag phase; no claim all Eye isomorphs, flatness or mod101 explained'},
              'duplicate_preflight': {'ledger_and_exact_map_read': True, 'exact_previous_trial': '8 starter keys only',
                                      'ledger_relevant_lines': relevant, 'starter_ids': [x['id'] for x in starters],
                                      'derived_tuple_aliases_to_starters': aliases, 'distinct_phrase_constructions': len(seen)},
              'source_key_rows': metadata, 'source_key_count': 12, 'total_normalized_source_characters': sum(x['normalized_length'] for x in metadata),
              'fixture_summary': fixture, 'dependencies': 'Python 3 standard library', 'seeds': None,
              'all_nine_public_inputs_not_blind': True,
              'regenerate': 'python scripts/tier1_tablet_feedback_keys.py --root . --keys ' + KEY_PATH + ' --out ' + RESULT_DIR + ' --run'}
    save(out / 'INPUTS.json', inputs)
    return env, rows, constructions, inputs


def manifest(out):
    names = ['FIXTURES.json', 'KEY_CONSTRUCTIONS.json', 'EXECUTED_SCRIPT.py', 'CASE_COUNTS.json',
             'TRANSCRIPTS.json', 'TRANSCRIPTS.txt', 'INSPECTION.json']
    return [pin(out / 'generated' / name, 'generated/' + name) for name in names if (out / 'generated' / name).exists()]


def trial_rows(out, result):
    lines = ['# Complete-tablet plaintext-feedback keys', '',
             'One supplied complete phrase per row; unchanged rule and source normalization. Draft quotation provenance remains qualified.', '',
             '| Phrase ID | Orb/variant | L | Full frames | Feedback-active frames/slots | UNKNOWN | Exact full/body | Readability | Normalized SHA-256 |',
             '|---|---|---:|---:|---:|---:|---:|---|---|']
    for row in result['per_key']:
        inspected = 'NOTHING - no coherent passage' if result['status'] == 'NOTHING' else 'UNCLEAR - uninspected'
        if result['status'] == 'SIGNAL':
            inspected = 'See pinned inspection'
        lines.append('| {id} | {orb}/{variant} | {normalized_length} | 9 | {feedback_active_frames}/{feedback_slots} | {unknown_slots} | {exact_full_reencryptions}/{exact_body_reencryptions} | '.format(**row)
                     + inspected + ' | ' + row['normalized_sha256'] + ' |')
    lines += ['', 'Expected observation: substantive Finnish/English across the full messages. Test: literal unchanged complete-phrase primer; read full and carried-body outputs; exact numerical reencryption.',
              '', 'Validity is expected. The feedback law first activates at plaintext slot L, so long-primer inactive frames test only the initial fixed primer.',
              '', 'Generated full transcripts, construction vectors and fixture details are ignored and pinned in RESULT.json. No statistical null or p-value was used.']
    (out / 'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def run(root, keys_path, out):
    env, source_rows, constructions, inputs = prepare(root, keys_path, out)
    # First numerical Eye access occurs strictly after all fixtures and INPUTS save.
    eye_file = root / EYE_PATH
    raw = eye_file.read_bytes()
    assert sha(raw) == EYE_SHA
    payload = json.loads(raw)
    messages = payload['messages']
    assert set(messages) == set(NAMES)
    observed = [v for name in NAMES for v in messages[name]['values']]
    assert all(type(v) is int for v in observed) and set(observed) == set(range(83))
    assert [len(messages[n]['values']) for n in NAMES] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    assert all(all(a != b for a, b in zip(messages[n]['values'], messages[n]['values'][1:])) for n in NAMES)
    inputs['status'] = 'EXECUTED after fixtures; manual readability inspection pending'
    inputs['Eye_receipt'] = pin(eye_file, EYE_PATH)
    inputs['Eye_literal_values'] = {'min': 0, 'max': 82, 'distinct': 83, 'recoding': False,
                                   'lengths': [len(messages[n]['values']) for n in NAMES]}
    save(out / 'INPUTS.json', inputs)
    records = []
    counts = []
    key_summaries = []
    text = ['ALL literal full-stream decodes. c0 is seed metadata; header p[:15], body p[15:].',
            'No score/selection; keep exact case, punctuation, spaces and UNKNOWN slots.']
    for source, item, meta in zip(source_rows, constructions, inputs['source_key_rows']):
        key_records = []
        for name in NAMES:
            cipher = messages[name]['values']
            plain, events = env['decode'](cipher, item['rank'], item['primer'])
            assert plain == env['oracle_decode'](cipher, item['sigma'], item['primer'])
            assert plain == independent_plain(cipher, item['sigma'], item['primer'])
            unknown = sum(p is None for p in plain)
            exact_full = exact_body = False
            if not unknown:
                assert env['encode'](plain, item['sigma'], item['primer'], cipher[0]) == cipher
                exact_full = True
                assert env['encode_carried_body'](plain[15:], item['sigma'], item['primer'], plain[:15], cipher[15]) == cipher[16:]
                exact_body = True
            full_text, body_text = env['render'](plain), env['render'](plain[15:])
            header_text = env['render'](plain[:15])
            assert len(plain) == len(cipher) - 1 and len(plain[15:]) == len(cipher) - 16
            L = len(item['primer'])
            record = {'id': source['id'], 'message': name, 'seed_c0': cipher[0], 'full_values': plain,
                      'full_text': full_text, 'decoded_header_text': header_text, 'body_text': body_text,
                      'full_slot_count': len(plain), 'body_slot_count': len(plain[15:]), 'unknown_slots': unknown,
                      'feedback_slots': max(0, len(plain) - L), 'exact_full_reencryption': exact_full,
                      'exact_carried_body_reencryption': exact_body}
            records.append(record)
            key_records.append(record)
            counts.append({k: v for k, v in record.items() if k not in ['full_values', 'full_text', 'decoded_header_text', 'body_text']})
            text += ['', '=== ' + source['id'] + ' orb' + str(meta['orb']) + '/' + meta['variant'] + ' L=' + str(L) + ' ' + name + ' ===',
                     'FULL: ' + full_text, 'HEADER15: ' + header_text, 'BODY: ' + body_text]
        key_summaries.append({**meta, 'frames': 9, 'feedback_active_frames': sum(x['feedback_slots'] > 0 for x in key_records),
                              'feedback_slots': sum(x['feedback_slots'] for x in key_records),
                              'full_slots': sum(x['full_slot_count'] for x in key_records),
                              'body_slots': sum(x['body_slot_count'] for x in key_records),
                              'unknown_slots': sum(x['unknown_slots'] for x in key_records),
                              'exact_full_reencryptions': sum(x['exact_full_reencryption'] for x in key_records),
                              'exact_body_reencryptions': sum(x['exact_carried_body_reencryption'] for x in key_records)})
    generated = out / 'generated'
    save(generated / 'TRANSCRIPTS.json', {'inventory': INVENTORY, 'records': records})
    save(generated / 'CASE_COUNTS.json', {'records': counts})
    (generated / 'TRANSCRIPTS.txt').write_text('\n'.join(text) + '\n', encoding='utf-8')
    result = {'date': '2026-10-10', 'status': 'UNCLEAR', 'reason': 'All numerical checks passed; full readability inspection pending',
              'family': 'unchanged literal plaintext-feedback autokey with full tablet quotation primers',
              'keys': 12, 'distinct_constructions': inputs['duplicate_preflight']['distinct_phrase_constructions'],
              'alias_to_previous_starter_count': len(inputs['duplicate_preflight']['derived_tuple_aliases_to_starters']),
              'settings_per_key': 1, 'executed_cases': 12, 'executed_message_frames': len(records),
              'full_plaintext_slots': sum(x['full_slot_count'] for x in records),
              'carried_body_slots': sum(x['body_slot_count'] for x in records),
              'UNKNOWN_slots': sum(x['unknown_slots'] for x in records),
              'all_valid_frames': sum(x['unknown_slots'] == 0 for x in records),
              'feedback_active_frames': sum(x['feedback_slots'] > 0 for x in records),
              'feedback_inactive_frames': sum(x['feedback_slots'] == 0 for x in records),
              'feedback_slots': sum(x['feedback_slots'] for x in records),
              'keys_never_activating_feedback_in_actual_messages': [x['id'] for x in key_summaries if x['feedback_active_frames'] == 0],
              'exact_full_reencryptions': sum(x['exact_full_reencryption'] for x in records),
              'exact_carried_body_reencryptions': sum(x['exact_carried_body_reencryption'] for x in records),
              'per_key': key_summaries, 'numerical_line': '',
              'fixture_gate': {'passed_before_Eye_read': True, 'detail': 'generated/FIXTURES.json'},
              'inspection': {'complete': False, 'full_frames_inspected': 0, 'body_suffixes_inspected': 0},
              'limitations': ['These draft quotation keys do not verify final localization or a Noita-authored cipher.',
                              'Nine primers exceed every message; only 19 frames exercise any actual plaintext feedback.',
                              'Complete82 valid characters and numerical re-encryption are expected and are not readability evidence.',
                              'This is a finite literal-key test, not a plaintext-feedback family exclusion or unknown-key recovery.',
                              'No p-value, null, scoring, fitting, alternative phrase selection or cipher settings were used.',
                              'All nine public messages were already known; no blind-test claim.',
                              'Conditional isomorphism requires matching primer/feedback context and lag phase.'],
              'original_execution_source': inputs['original_execution_source'],
              'input_pins': {'keywords': inputs['keyword_packet'], 'Eye': inputs['Eye_receipt'],
                             'feedback_source': inputs['guarded_definitions']['feedback']['source'],
                             'keyword_helper': inputs['guarded_definitions']['keyword']['source']},
              'dependencies': 'Python 3 standard library', 'seeds': None,
              'regenerate': inputs['regenerate'], 'generated_manifest': manifest(out)}
    result['numerical_line'] = ('12 keys/12 distinct; 108 frames; 12324 full/10704 body slots; '
                                '0 UNKNOWN; 19 active/89 inactive feedback frames, 865 feedback slots; '
                                '108 full + 108 carried-body exact reencryptions; readability pending')
    save(out / 'RESULT.json', result)
    trial_rows(out, result)
    print(json.dumps({k: result[k] for k in ['status', 'keys', 'distinct_constructions', 'executed_message_frames',
                                          'UNKNOWN_slots', 'feedback_active_frames', 'feedback_slots',
                                          'exact_full_reencryptions', 'exact_carried_body_reencryptions']}, indent=2))
    print('TRANSCRIPTS_SHA256=' + sha((generated / 'TRANSCRIPTS.txt').read_bytes()))


def finalize(out, expected, verdict):
    assert verdict in ['NOTHING', 'SIGNAL']
    transcript = out / 'generated/TRANSCRIPTS.txt'
    assert sha(transcript.read_bytes()) == expected
    result = json.loads((out / 'RESULT.json').read_text(encoding='utf-8'))
    assert result['executed_message_frames'] == 108 and result['UNKNOWN_slots'] == 0
    counts = json.loads((out / 'generated/CASE_COUNTS.json').read_text(encoding='utf-8'))['records']
    inspection = {'complete': True, 'method': 'Manual reading of all FULL plaintexts and carried BODY suffixes; no scoring/selection',
                  'transcript': pin(transcript, 'generated/TRANSCRIPTS.txt'), 'full_frames_inspected': 108,
                  'decoded_headers_inspected': 108, 'body_suffixes_inspected': 108,
                  'coherent_substantive_passages': 0 if verdict == 'NOTHING' else 'see immediate notification',
                  'tiny_fragments_not_SIGNAL': True, 'per_key': []}
    for key in result['per_key']:
        cases = [x for x in counts if x['id'] == key['id']]
        assert len(cases) == 9
        inspection['per_key'].append({'id': key['id'], 'messages': [x['message'] for x in cases],
                                      'full_frames_read': 9, 'body_suffixes_read': 9,
                                      'verdict': verdict, 'observation': 'No coherent English/Finnish passage; apparent tiny fragments insufficient' if verdict == 'NOTHING' else 'See immediate notification'})
    save(out / 'generated/INSPECTION.json', inspection)
    result['status'] = verdict
    result['reason'] = 'All full/header/body outputs inspected; no substantive coherent English/Finnish under any of the 12 literal keys' if verdict == 'NOTHING' else 'Coherent passage reported; stop for follow-up'
    result['inspection'] = inspection
    result['numerical_line'] = result['numerical_line'].replace('readability pending', '108 full + 108 body read; 0 coherent passages' if verdict == 'NOTHING' else 'possible coherent passage reported')
    result['historical_inspection_reproduction'] = ('python scripts/tier1_tablet_feedback_keys.py --root . --out ' + RESULT_DIR
                                                   + ' --finalize-inspection --expected-transcript-sha ' + expected + ' --readability-result ' + verdict)
    result['generated_manifest'] = manifest(out)
    save(out / 'RESULT.json', result)
    trial_rows(out, result)
    print(result['status'] + ': ' + result['numerical_line'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--keys', type=Path, default=Path(KEY_PATH))
    parser.add_argument('--out', type=Path, default=Path(RESULT_DIR))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare-only', action='store_true')
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--expected-transcript-sha')
    parser.add_argument('--readability-result', choices=['NOTHING', 'SIGNAL'])
    args = parser.parse_args()
    root = args.root.resolve()
    keys = args.keys if args.keys.is_absolute() else root / args.keys
    out = args.out if args.out.is_absolute() else root / args.out
    if args.finalize_inspection:
        assert args.expected_transcript_sha and args.readability_result
        finalize(out, args.expected_transcript_sha, args.readability_result)
    elif args.prepare_only:
        _, rows, _, inputs = prepare(root, keys, out)
        print(json.dumps({'prepared_keys': len(rows), 'distinct_constructions': inputs['duplicate_preflight']['distinct_phrase_constructions'],
                          'starter_aliases': len(inputs['duplicate_preflight']['derived_tuple_aliases_to_starters']),
                          'fixtures': inputs['fixture_summary'], 'Eye_opened': False}, indent=2))
    else:
        run(root, keys, out)


if __name__ == '__main__':
    main()
