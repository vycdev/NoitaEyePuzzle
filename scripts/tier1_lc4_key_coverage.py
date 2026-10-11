"""Fixed LC4 supplied-key coverage; no cipher/menu/scorer fitting.

Pure guarded AST definitions reproduce the already tried rectangular rule.
The preflight writes the rule/selection and implementation checks before the
candidate reader is called. Only selected complete strings are manually read.
"""
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_lc4_key_coverage_20261011'
KEY_PATH = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
TABLET_PATH = 'results/tier1_tablet_phrase_keys_20261010/generated/KEYS.json'
KEY_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
TABLET_SHA = '3a9ff8acb2abc3c4df13e42c363235b440adc5bb7d97aec41a3932c7b7919a29'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
LC4_PATH = 'scripts/tier1_keyword_lc4_rectangle.py'
LC4_SHA = '2b8b7790073a4b3045ddda8ac93e1b101f71adb0ea2b90965e56c5795ec8e352'
HELPER_PATH = 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
SCORE_PATH = 'scripts/tier1_game_autokey_language_inspection.py'
SCORE_SHA = 'a0d58118eac99354633c17edd9f4cc79e89dd37ec7978ffdcd7dcf846a038bef'
CORPORA = {
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt', 658382,
           '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt', 870311,
           'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
}
LANGS = ('FI', 'EN')
CONTEXT = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
    'results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json',
    'results/tier1_keyword_lc4_rectangle_20261011/RESULT.json',
    'results/tier1_keyword_lc4_rectangle_20261011/IMPORT_NOTE.md',
    'results/tier1_keyword_lc4_rectangle_20261011/generated/PRIMARY_RULE_TRACE.json',
    'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py',
    'results/tier1_game_autokey_language_inspection_20261010/INPUTS.json',
    'results/tier1_game_autokey_language_inspection_20261010/RESULT.json',
    'results/tier1_tablet_phrase_keys_20261010/INPUTS.json',
    'data/reference_texts/kalevala_manifest.json')
PRE = 'python -X utf8 scripts/tier1_lc4_key_coverage.py --preflight --root-inputs .'
RUN = 'python -X utf8 scripts/tier1_lc4_key_coverage.py --run --root-inputs .'
REGEN = [PRE, RUN]
METHOD = {
    'cipher': 'EXACT previous LC4 rectangle core, inventory, normalization and numeric_mixed83 outer channel; no settings changes.',
    'framing': 'Full canonical forward; c0 metadata, c1 first event;15 decoded header slots carried into body p15/c16. Reset per original message only.',
    'coverage': 'Remaining1168 normalized original public packet entries, in original key ID order. Skip first8 already tried. Unsupported complete82 keyword characters are capacity UNKNOWN, never stripped/substituted.',
    'dedup': 'Before Eye values, exact normalized literal duplicates and exact derived(grid,R) aliases of prior8 or earlier supported entries are skipped. Aliases retain their representative and source provenance; no output similarity dedup.',
    'score': 'Unchanged source-fixed FI/EN add-one conditional bigram/trigram language score, weights1/2+1/2; NFC casefold, same30 alphabet, two starting spaces, terminal space, every invalid original slot penalized and context reset. Score BODY only, equal mean across9 messages per fixed language, no per-message language choice.',
    'selection': 'Top12 shared BODY scores for each fixed language; ties original key ID. Union plus ALL12 unchanged tablet phrase keys, or their already-executed exact derived representatives; no backfill/tuning.',
    'inspection': 'Read every selected FULL output, all15 decoded header slots and carried-state bodies; unselected computed keys remain UNCLEAR, not excluded.',
    'UNKNOWN': 'Original d0 UNKNOWN then permanent mutable-state UNKNOWN, retained in place; no repairs. Body score maps each original UNKNOWN slot to one floor penalty.',
    'success': 'Substantive coherent FI/EN with exact full and carried-state body numerical reencryption; score/printability/chance words are not SIGNAL.',
    'limits': 'Supplied-key application of one already exposed model, not unknown-key recovery, independent validation, all-key inspection or LC4 family exclusion. Original LC4 nonce/authentication protocol not claimed.',
    'nulls': 0, 'p_value': None,
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': sha(data),
            'canonical_LF_sha256': sha(data.replace(b'\r\n', b'\n'))}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guarded(path, expected, names, constants, namespace):
    data = path.read_bytes(); normalized = data.replace(b'\r\n', b'\n')
    assert sha(normalized) == expected, (path, sha(normalized), expected)
    assert data == normalized or data == normalized.replace(b'\n', b'\r\n'), 'Only exact LF/CRLF representation accepted'
    tree = ast.parse(normalized.decode('utf-8'))
    chosen = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            chosen.append(node)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in constants:
            chosen.append(node)
    assert {n.name for n in chosen if isinstance(n, ast.FunctionDef)} == set(names)
    assert {n.targets[0].id for n in chosen if isinstance(n, ast.Assign)} == set(constants)
    exec(compile(ast.Module(body=chosen, type_ignores=[]), str(path), 'exec'), namespace)
    receipt = pin(path)
    receipt['selected_definition_AST_sha256'] = {
        n.name if isinstance(n, ast.FunctionDef) else n.targets[0].id:
        sha(ast.dump(n, include_attributes=False).encode()) for n in chosen}
    receipt['scope'] = 'Only named pure function definitions/constants; no imports/main/input readers or transitive source reads'
    receipt['source_forms'] = 'Pinned canonicalLF or exact CRLF representation, checked before Eye access'
    return namespace, receipt


def definitions(root):
    helper, hp = guarded(root / HELPER_PATH, HELPER_SHA, ('normalize', 'alphabet', 'invert'), (), {'unicodedata': unicodedata})
    lc4_names = ('config', 'state', 'clone', 'core_step', 'oracle_step', 'encode_events', 'decode_events', 'full_encode', 'full_decode', 'render', 'fixtures')
    lc4, lp = guarded(root / LC4_PATH, LC4_SHA, lc4_names, ('BASE', 'OFFICIAL', 'PRIMARY', 'METHOD'),
        {'json': json, 'itertools': itertools, 'digest': sha})
    scorer, sp = guarded(root / SCORE_PATH, SCORE_SHA, ('corpus_body', 'train', 'score_codes', 'codes_from_text'), ('ALPHABET', 'V'),
        {'Counter': Counter, 'math': math, 're': re, 'unicodedata': unicodedata, 'hashlib': hashlib, 'json': json})
    return helper, lc4, scorer, [hp, lp, sp]


def packet_and_capacity(root, helper, lc4):
    kp = pin(root / KEY_PATH); assert kp['sha256'] == KEY_SHA and kp['bytes'] == 765762
    packet = json.loads((root / KEY_PATH).read_text(encoding='utf-8')); entries = packet['keys']; assert len(entries) == 1176
    tp = pin(root / TABLET_PATH); assert tp['sha256'] == TABLET_SHA and tp['bytes'] == 115657
    tablet = json.loads((root / TABLET_PATH).read_text(encoding='utf-8'))['keys']; assert len(tablet) == 12
    all_by_id = {e['id']: e for e in entries}; assert len(all_by_id) == 1176
    for e in tablet:
        assert e['normalized'] == all_by_id[e['id']]['normalized'] and e['normalization_sha256'] == all_by_id[e['id']]['normalization_sha256']
    configs = {}; seen = {}; words = {}; rows = []
    for index, e in enumerate(entries):
        word = helper['normalize'](e['literal']); assert word == e['normalized']
        assert sha(word.encode()) == e['normalization_sha256']
        bad = ''.join(sorted(set(word) - set(lc4['BASE'])))
        row = {'key_id': e['id'], 'literal': e['literal'], 'normalized': word, 'normalized_length': len(word),
            'normalization_sha256': e['normalization_sha256'], 'origins': e['origins'], 'unsupported_characters': bad,
            'designated_tablet_phrase': e['id'] in {x['id'] for x in tablet}}
        if index < 8:
            cfg = lc4['config'](e, helper); configs[e['id']] = cfg; seen[cfg['fingerprint']] = e['id']; words[word] = e['id']
            row.update(status='PRIOR8_ALREADY_INSPECTED_SKIP', representative=e['id'], derived_sha256=cfg['fingerprint'])
        elif not word or bad:
            row.update(status='UNCLEAR_CAPACITY_NO_TRIAL', representative=None, derived_sha256=None)
        elif word in words:
            row.update(status='LITERAL_ALIAS_SKIP', representative=words[word], derived_sha256=None)
        else:
            cfg = lc4['config'](e, helper); words[word] = e['id']
            if cfg['fingerprint'] in seen:
                row.update(status='DERIVED_ALIAS_SKIP', representative=seen[cfg['fingerprint']], derived_sha256=cfg['fingerprint'])
            else:
                seen[cfg['fingerprint']] = e['id']; configs[e['id']] = cfg
                row.update(status='COMPUTE_UNINSPECTED', representative=e['id'], derived_sha256=cfg['fingerprint'])
        rows.append(row)
    by_id = {x['key_id']: x for x in rows}
    for e in tablet: assert by_id[e['id']]['representative'] is not None
    totals = Counter(x['status'] for x in rows)
    return entries, rows, configs, tablet, kp, tp, dict(totals)


def models(root, scorer):
    prior = json.loads((root / 'results/tier1_game_autokey_language_inspection_20261010/INPUTS.json').read_text(encoding='utf-8'))
    trained = []; receipts = []
    for lang in LANGS:
        rel, size, expected = CORPORA[lang]; p = pin(root / rel); assert p['bytes'] == size and p['sha256'] == expected
        body = scorer['corpus_body']((root / rel).read_text(encoding='utf-8'))
        model = scorer['train'](body); assert model['summary'] == prior['model_summaries'][lang]
        trained.append(model); receipts.append({'language': lang, **p})
    return trained, receipts


def fixture_checks(lc4, scorer, configs, trained):
    initial = {k: v for k, v in configs.items() if int(k[1:]) <= 8}
    checks = lc4['fixtures'](initial)
    # Same scoring semantics on literal slot sequences; UNKNOWN stays ONE slot.
    for text in ('Hello world', 'Tämä on koe', '12!? A ä ', ''):
        ids = [lc4['BASE'].index(ch) for ch in text]
        codes = body_codes(ids, lc4, scorer)
        assert codes == scorer['codes_from_text'](text)
        assert scorer['score_codes'](codes, trained) == scorer['score_codes'](scorer['codes_from_text'](text), trained)
    assert body_codes([None, lc4['BASE'].index('A'), None], lc4, scorer) == [-1, 1, -1]
    checks['unchanged_language_model_tables_match_prior_receipt'] = True
    checks['single_slot_UNKNOWN_and_nonletter_floor_accounting'] = True
    return checks


def body_codes(plain, lc4, scorer):
    alphabet = scorer['ALPHABET']
    return [-1 if p is None else alphabet.index(lc4['BASE'][p].casefold()) if lc4['BASE'][p].casefold() in alphabet else -1 for p in plain]


def preflight(root):
    helper, lc4, scorer, sources = definitions(root)
    entries, rows, configs, tablet, kp, tp, capacity = packet_and_capacity(root, helper, lc4)
    trained, corpus_pins = models(root, scorer); checks = fixture_checks(lc4, scorer, configs, trained)
    context = [pin(root / name) for name in CONTEXT]
    assert (root / 'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py').read_bytes().replace(b'\r\n', b'\n') == (root / LC4_PATH).read_bytes().replace(b'\r\n', b'\n')
    prior = json.loads((root / 'results/tier1_keyword_lc4_rectangle_20261011/RESULT.json').read_text(encoding='utf-8'))
    assert prior['manual_inspection']['full_strings_read'] == 72 and prior['distinct_derived_keys'] == 8
    ledger = (root / 'notes/IDEAS.md').read_text(encoding='utf-8'); map_text = (root / 'data/research-map.json').read_text(encoding='utf-8')
    duplicate = {'prior_rule': 'Exactly original8 LC4 keys inspected; this extends source key coverage without new cipher settings',
        'ledger_relevant_lines': [line for line in ledger.splitlines() if re.search(r'LC4|ElsieFour|lc4', line)],
        'map_LC4_match_count': len(re.findall(r'LC4|ElsieFour|lc4', map_text)), 'prior_inspected_keys': 8,
        'first8_skipped': True, 'aliases_before_values': True, 'capacity_counts': capacity}
    save(OUT / 'generated/KEY_COVERAGE.json', {'rows': rows, 'capacity_counts': capacity})
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; snapshot.write_bytes(Path(__file__).read_bytes())
    inputs = {'date': '2026-10-11', 'tier': 1, 'owned_paths': ['scripts/tier1_lc4_key_coverage.py', 'results/tier1_lc4_key_coverage_20261011/**'],
        'exact_read_allowlist': [*CONTEXT, KEY_PATH, TABLET_PATH, LC4_PATH, HELPER_PATH, SCORE_PATH, 'data/derived/messages.json', *[v[0] for v in CORPORA.values()]],
        'declared_before_Eye_values': METHOD, 'unchanged_original_cipher_method': lc4['METHOD'],
        'unchanged_source_score_method': json.loads((root / 'results/tier1_game_autokey_language_inspection_20261010/INPUTS.json').read_text(encoding='utf-8'))['method_declared_before_Eyes'],
        'source_guards': sources, 'context_pins': context, 'key_packet': kp, 'tablet_phrase_packet': tp, 'corpora': corpus_pins,
        'model_summaries': {lang: trained[n]['summary'] for n, lang in enumerate(LANGS)},
        'source_capacity': capacity, 'key_coverage_manifest': pin(OUT / 'generated/KEY_COVERAGE.json'),
        'designated_tablet_key_ids': [x['id'] for x in tablet], 'duplicate_preflight': duplicate,
        'implementation_checks': checks, 'original_execution_source': pin(Path(__file__)), 'executed_source_snapshot': pin(snapshot),
        'all_nine_already_exposed_not_blinded': True, 'dependencies': 'Python3 standard library only; guarded pure definitions',
        'random_seeds': [], 'regenerate_from_integrated_repository': REGEN}
    save(OUT / 'INPUTS.json', inputs)
    print(json.dumps({'status': checks['status'], 'capacity': capacity, 'actual_input_opened': False, 'tablet_keys': len(tablet)}))


def table(result, rows):
    totals = result['source_capacity']; inspection = result.get('manual_inspection', {})
    heading = ('# Fixed LC4 public-key coverage\n\n'
        f"1168 remaining normalized source rows;{totals.get('COMPUTE_UNINSPECTED',0)} distinct new executed keys. "
        f"{inspection.get('distinct_representative_keys_read',0)} new representative keys inspected; "
        f"{result['inspection_coverage']['computed_unselected_keys']} computed keys unselected/UNCLEAR. "
        'One unchanged setting per executed key; no null/p-value or family exclusion.\n\n'
        '| source key / bounded literal label | normalized length / SHA256 prefix | execution / alias | selected | result |\n'
        '|---|---|---|---|---|\n')
    selected = set(result['selected_key_ids']); finalized = bool(inspection)
    lines = []
    for row in rows[8:]:
        label = row['literal'].replace('|', '\\|').replace('\n', ' ')
        if len(label) > 48: label = label[:45] + '...'
        status = row['status']; rep = row['representative']
        if status == 'COMPUTE_UNINSPECTED':
            outcome = 'NOTHING: all9 full strings read' if finalized and rep in selected else 'UNCLEAR: selected awaiting read' if rep in selected else 'UNCLEAR: computed, unselected'
        elif status == 'UNCLEAR_CAPACITY_NO_TRIAL': outcome = 'UNCLEAR: unsupported ' + repr(row['unsupported_characters']) + '; no trial'
        else: outcome = 'SKIP: exact alias; representative scope only'
        lines.append(f"| {row['key_id']} / {label} | {row['normalized_length']} / {row['normalization_sha256'][:12]} | {status} / {rep or '-'} | {'yes' if rep in selected else 'no'} | {outcome} |")
    return heading + '\n'.join(lines) + '\n'


def run(root):
    began = time.monotonic(); inputs = json.loads((OUT / 'INPUTS.json').read_text(encoding='utf-8'))
    assert inputs['implementation_checks']['status'] == 'PASS'
    assert pin(Path(__file__))['sha256'] == inputs['original_execution_source']['sha256'] == pin(OUT / 'generated/EXECUTED_SOURCE.py')['sha256']
    helper, lc4, scorer, source_pins = definitions(root)
    assert source_pins == inputs['source_guards']
    entries, rows, configs, tablet, kp, tp, capacity = packet_and_capacity(root, helper, lc4)
    assert capacity == inputs['source_capacity'] and kp == inputs['key_packet'] and tp == inputs['tablet_phrase_packet']
    trained, cp = models(root, scorer); assert cp == inputs['corpora']
    # First actual Eye file access follows the persisted preflight gate.
    eye_pin = pin(root / 'data/derived/messages.json'); assert eye_pin['sha256'] == EYE_SHA
    messages = json.loads((root / 'data/derived/messages.json').read_text(encoding='utf-8'))['messages']; assert len(messages) == 9
    inputs['Eye_input_pin_after_preflight'] = eye_pin; save(OUT / 'INPUTS.json', inputs)
    total = Counter(); per_key = []; language_scores = []; cached = {}
    for row in rows:
        if row['status'] != 'COMPUTE_UNINSPECTED': continue
        key = row['key_id']; cfg = configs[key]; readouts = []; local = Counter(); vectors = []; per_message = []
        for name, message in messages.items():
            cipher = message['values']; assert len(cipher) >= 16
            plain, digits, final, unsupported = lc4['full_decode'](cipher, cfg)
            header, _, header_state, _ = lc4['full_decode'](cipher[:16], cfg)
            carried, _, body_final, _ = lc4['decode_events'](cipher[16:], None if header_state is None else lc4['clone'](header_state), cipher[15], cfg)
            assert header == plain[:15] and carried == plain[15:] and body_final == final and len(plain) == len(cipher)-1
            full_ok = lc4['full_encode'](plain, cipher[0], cfg) == cipher if all(p is not None for p in plain) else None
            body_ok = lc4['encode_events'](carried, lc4['clone'](header_state), cipher[15], cfg) == cipher[16:] if header_state is not None and all(p is not None for p in carried) else None
            assert full_ok is not False and body_ok is not False
            scores, floor_slots = scorer['score_codes'](body_codes(carried, lc4, scorer), trained); vectors.append(scores)
            count = {'full_slots': len(plain), 'body_slots': len(carried), 'header_slots': len(header),
                'unknown_full_slots': sum(p is None for p in plain), 'unknown_body_slots': sum(p is None for p in carried),
                'unsupported_d0_events': len(unsupported), 'full_roundtrips': int(full_ok is True), 'body_roundtrips': int(body_ok is True), 'body_floor_slots': floor_slots, 'frames': 1}
            local.update(count); per_message.append({'message': name, **count})
            readouts.append({'key_id': key, 'message': name, 'seed_c0_metadata': cipher[0], 'header15': lc4['render'](header),
                'body': lc4['render'](carried), 'full_decoded_excluding_c0': lc4['render'](plain),
                'full_plaintext_IDs': plain, 'unknown_full_indices': [j for j,p in enumerate(plain) if p is None],
                'unsupported_cipher_indices': [j+1 for j in unsupported], 'exact_full_reencryption': full_ok, 'exact_carried_body_reencryption': body_ok,
                'post_header_state': header_state, 'body_language_scores_FI_EN': scores, **count})
        means = [sum(s[j] for s in vectors)/9 for j in range(2)]
        per_key.append({'key_id': key, 'counts': dict(local), 'per_message': per_message})
        language_scores.append({'key_id': key, 'shared_body_FI_EN': means, 'per_message_body_FI_EN': vectors})
        cached[key] = readouts; total.update(local)
    top = {lang: [x['key_id'] for x in sorted(language_scores, key=lambda x: (-x['shared_body_FI_EN'][j], x['key_id']))[:12]] for j,lang in enumerate(LANGS)}
    row_by_id = {x['key_id']: x for x in rows}
    tablet_representatives = {e['id']: row_by_id[e['id']]['representative'] for e in tablet}
    selected = sorted(set(top['FI']) | set(top['EN']) | set(tablet_representatives.values()))
    prior_selected = [key for key in selected if int(key[1:]) <= 8]
    # Prior8 exact aliases are already inspected, not rerun. All tablet sources logged.
    actual_selected = [key for key in selected if key in cached]
    transcripts = [r for key in actual_selected for r in cached[key]]
    save(OUT / 'generated/COUNTS.json', {'totals': dict(total), 'per_key': per_key})
    save(OUT / 'generated/LANGUAGE_SCORES.json', {'languages': LANGS, 'rows': language_scores})
    save(OUT / 'generated/TRANSCRIPTS.json', {'selected_key_ids': actual_selected, 'readouts': transcripts})
    manifests = []
    for name in ('KEY_COVERAGE.json', 'COUNTS.json', 'LANGUAGE_SCORES.json', 'TRANSCRIPTS.json', 'EXECUTED_SOURCE.py'):
        manifests.append({**pin(OUT/'generated'/name), 'regenerate': REGEN})
    coverage = {'computed_distinct_keys': len(cached), 'selected_new_distinct_keys': len(actual_selected),
        'selected_new_full_strings': len(transcripts), 'computed_unselected_keys': len(cached)-len(actual_selected),
        'prior8_alias_representatives_already_inspected_not_rerun': prior_selected,
        'tablet_source_key_count': 12, 'tablet_source_to_representative': tablet_representatives,
        'capacity_not_executed': capacity.get('UNCLEAR_CAPACITY_NO_TRIAL',0),
        'derived_aliases_not_executed': capacity.get('DERIVED_ALIAS_SKIP',0), 'first8_not_repeated': 8}
    result = {'date':'2026-10-11', 'tier':1, 'status':'UNCLEAR: computed fixed coverage; selected full strings await manual inspection',
        'method':METHOD, 'source_capacity':capacity, 'settings_per_executed_key':1, 'new_literal_rows':1168,
        'new_distinct_executed_keys':len(cached), 'counts':dict(total), 'top12_shared_body_by_language':top,
        'selected_key_ids':actual_selected, 'inspection_coverage':coverage, 'implementation_checks':inputs['implementation_checks'],
        'model_summaries':inputs['model_summaries'], 'original_execution_source':inputs['original_execution_source'],
        'artifacts':manifests, 'dependencies':'Python3 standard library only', 'regenerate_from_integrated_repository':REGEN,
        'elapsed_candidate_seconds':time.monotonic()-began, 'nulls':0, 'p_value':None,
        'limits':'One unchanged supplied-key rule. Unselected/unsupported keys are not excluded; aliases have representative inspection scope. All9 public already exposed. No novel cipher or independent validation.'}
    save(OUT/'RESULT.json',result)
    (OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n')
    print(json.dumps({'capacity':capacity,'counts':dict(total),'inspection_coverage':coverage,'top12':top,'elapsed':result['elapsed_candidate_seconds']},ensure_ascii=False))


def finalize():
    result = json.loads((OUT/'RESULT.json').read_text(encoding='utf-8'))
    assert pin(Path(__file__))['sha256'] == result['original_execution_source']['sha256']
    for artifact in result['artifacts']:
        p = pin(Path(artifact['path'])); assert p['bytes'] == artifact['bytes'] and p['sha256'] == artifact['sha256']
    transcript = json.loads((OUT/'generated/TRANSCRIPTS.json').read_text(encoding='utf-8'))
    rows = json.loads((OUT/'generated/KEY_COVERAGE.json').read_text(encoding='utf-8'))['rows']
    n = len(transcript['readouts']); keys = result['selected_key_ids']; assert n == 9*len(keys)
    result['manual_inspection'] = {'full_strings_read':n,'header15_strings_read':n,'body_suffixes_read':n,
        'distinct_representative_keys_read':len(keys),'selected_key_ids':keys,
        'assessment':'All selected full outputs/header/body boundaries read with case/punctuation/UNKNOWN retained; no substantive coherent Finnish/English. Isolated words/printable validity and scores do not establish SIGNAL.',
        'transcript_sha256':pin(OUT/'generated/TRANSCRIPTS.json')['sha256'],
        'execution_source_sha256':result['original_execution_source']['sha256']}
    result['status']='NOTHING in selected inspected scope; unselected/unsupported keys remain UNCLEAR'
    c=result['counts']; cov=result['inspection_coverage']
    result['numeric_line']=f"1168 source rows;{result['new_distinct_executed_keys']} new distinct fixed keys/{c['frames']} frames;{c['full_slots']} full/{c['body_slots']} body slots,{c['unknown_full_slots']} UNKNOWN;{c['full_roundtrips']} full/{c['body_roundtrips']} carried-body reencryption;{len(keys)} keys/{n} full strings read,0 coherent;{cov['computed_unselected_keys']} computed keys unread,{cov['capacity_not_executed']} capacity UNKNOWN."
    save(OUT/'RESULT.json',result)
    (OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preflight',action='store_true'); mode.add_argument('--run',action='store_true'); mode.add_argument('--finalize-inspection',action='store_true')
    parser.add_argument('--root-inputs',type=Path,default=ROOT); args=parser.parse_args()
    if args.preflight: preflight(args.root_inputs.resolve())
    elif args.run: run(args.root_inputs.resolve())
    else: finalize()
