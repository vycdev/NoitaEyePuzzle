"""Bounded body inspection of existing full-forward deck cases, carrying headers.

No new key/cipher cases, score changes, null, fitted key or exclusion claim.
Only named AST definitions execute; old module mains and imports never execute.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_deck_header_state_body_20261010'
PACKET = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
LANGUAGES = ('FI', 'EN')
ALPHABET = ' abcdefghijklmnopqrstuvwxyzåäö'
V = len(ALPHABET)
INVENTORY = ' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789' + 'ÅÄÖåäö' + '.,:;!?\'-"()/='
CANONICAL = ''.join(sorted(INVENTORY))
UNKNOWN = '\uFFFD'
FAMILIES = {
    'endpoint': ('tier1_printable_keyword_deck', 16, 8),
    'rank_mask': ('tier1_keyword_rank_deck', 32, 16),
}
CORPORA = {
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt', 658382, '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt', 870311, 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
}
DEFINITION_PINS = {
    'normalized_keyword': '4c685321360c988820c819bbad5be35eb3a24670f892c2b17ff0447641538092',
    'initial_deck': 'be62d5888e36f859eb39d762e31158189ca1ea75e38b77c2e0c2d6f307b3e1d7',
    'plaintext_order': 'de8dc1ea2418cc934cb4865804bdf2d9c5a1bf77693e024b627dae2e3d2d2c90',
}
REGENERATE = f'python scripts/tier1_deck_header_state_body.py --run --keys "{PACKET}"'
METHOD = {
    'hypothesis': 'The 16 leading labels advance a supplied keyword deck; only the decoded suffix is readable text.',
    'cases': 'Reuse only original FULL canonical forward cases: endpoint 1176x8=9408 and rank-mask 1176x16=18816. No body16-reset cases or new family/key pairs.',
    'state': 'Reset once at each original message, decode all labels with unchanged endpoint updates, then retain decoded plaintext[16:]. UNKNOWN header events also advance state. Rank-mask keyword phase and progressive clock retain absolute t; suffix starts t=16.',
    'score': 'Unchanged source-fixed FI/EN Kalevala conditional add-one character bigram/trigram score, equal weights 1/2, UNKNOWN/nonletter floor penalties and virtual space boundaries. Each fixed language uses equal mean over nine retained suffixes; no message-specific language choice.',
    'selection': 'Top6 FI and top6 EN per family, ties lower original case ID; union at most24 sets. Add first8 packet lore keys at numericmix/canonical/depth0/full (rank-mask progressive0), at most16 further sets. Exact family/case dedup, no backfill/tuning.',
    'success': 'Manual substantive coherent Finnish/English under one supplied shared rule and exact re-encryption. Printable validity, scores and isolated words cannot be SIGNAL.',
    'scope': 'New bounded plaintext inspection of already computed cases; not fresh trials, validation, key recovery, statistical inference or exclusion of unread keys.',
}


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def ast_functions(path, names, namespace, pins=None):
    text = path.read_text(encoding='utf-8')
    nodes = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    for node in nodes:
        assert not node.decorator_list
        assert not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for child in ast.walk(node))
    definitions = {node.name: hashlib.sha256(ast.get_source_segment(text, node).replace('\r\n', '\n').encode('utf-8')).hexdigest() for node in nodes}
    for name, expected in (pins or {}).items():
        assert definitions[name] == expected, (path, name, definitions[name])
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
    return {'file': receipt(path), 'named_definition_sha256': definitions}


def load_helpers():
    shared = {'unicodedata': unicodedata, 'itertools': itertools, 'CANONICAL': CANONICAL, 'UNKNOWN': UNKNOWN}
    pins = {}
    pins['keyword'] = ast_functions(ROOT / 'scripts/tier1_keyword_deck.py', ('normalized_keyword', 'initial_deck'), shared,
                                    {key: DEFINITION_PINS[key] for key in ('normalized_keyword', 'initial_deck')})
    endpoint = dict(shared)
    pins['endpoint'] = ast_functions(ROOT / 'scripts/tier1_printable_keyword_deck.py',
                                    ('plaintext_order', 'encrypt', 'decrypt', 'settings', 'setting_name'), endpoint,
                                    {'plaintext_order': DEFINITION_PINS['plaintext_order']})
    rank = dict(endpoint)
    pins['rank_mask'] = ast_functions(ROOT / 'scripts/tier1_keyword_rank_deck.py',
                                     ('key_masks', 'distance_for', 'encrypt', 'decrypt', 'settings', 'setting_name'), rank)
    language = {'Counter': Counter, 'unicodedata': unicodedata, 're': re, 'math': math,
                'hashlib': hashlib, 'json': json, 'ALPHABET': ALPHABET, 'V': V}
    pins['language'] = ast_functions(ROOT / 'scripts/tier1_game_autokey_language_inspection.py',
                                     ('corpus_body', 'train', 'score_codes', 'codes_from_text', 'literal_oracle'), language)
    return {'endpoint': endpoint, 'rank_mask': rank}, language, pins


def advance(cards, deck, depth):
    current = deck[:]
    ranks = []
    for card in cards:
        rank = current.index(card)
        ranks.append(rank)
        current.insert(depth, current.pop(rank))
    return current, ranks


def numeric_reencrypt(ranks, deck, depth):
    current = deck[:]
    cards = []
    for rank in ranks:
        card = current.pop(rank)
        cards.append(card)
        current.insert(depth, card)
    return cards


def parameters(h, entry, setting):
    deck = h['initial_deck'](entry['normalized'], setting['deck'])
    order = h['plaintext_order'](entry['normalized'], setting['order'])
    args = [deck, order, setting['depth']]
    if 'progressive' in setting:
        args.extend([h['key_masks'](entry['normalized'], order), setting['progressive']])
    return args


def carry_suffix(h, cards, args):
    full = h['decrypt'](cards, *args)
    carried, ranks = advance(cards, args[0], args[2])
    assert numeric_reencrypt(ranks, args[0], args[2]) == cards
    header_state, _ = advance(cards[:16], args[0], args[2])
    suffix_args = [header_state] + args[1:]
    if len(args) == 5:
        suffix = h['decrypt'](cards[16:], *suffix_args, start_t=16)
    else:
        suffix = h['decrypt'](cards[16:], *suffix_args)
    assert suffix['plaintext'] == full['plaintext'][16:]
    assert suffix['events'] == max(0, len(cards) - 16)
    if suffix['all_valid']:
        assert suffix['exact_reencryption']
    return full, suffix


def fixtures(hs, language, models, first):
    checks = reset_differences = clock_differences = 0
    text = 'HEADER STATE 1234' + 'The body continues. ÅÄÖ åäö / abc 123!'
    assert len(text[:16]) == 16
    for family, h in hs.items():
        for setting in h['settings']():
            if setting['frame'] != 'full':
                continue
            args = parameters(h, first, setting)
            cipher = h['encrypt'](text, *args)
            full, suffix = carry_suffix(h, cipher, args)
            assert full['plaintext'] == text and suffix['plaintext'] == text[16:]
            reset_differences += h['decrypt'](cipher[16:], *args)['plaintext'] != text[16:]
            if family == 'rank_mask':
                state, _ = advance(cipher[:16], args[0], args[2])
                clock_differences += h['decrypt'](cipher[16:], state, *args[1:], start_t=0)['plaintext'] != text[16:]
            # An unscored hold event must still occupy a slot and advance the clock.
            unknown_cipher = [args[0][args[2]]] + cipher
            full_unknown, suffix_unknown = carry_suffix(h, unknown_cipher, args)
            assert full_unknown['plaintext'][0] == UNKNOWN and full_unknown['invalid_events'] >= 1
            assert len(suffix_unknown['plaintext']) == len(unknown_cipher) - 16
            checks += 1
    assert reset_differences and clock_differences
    score_checks = 0
    for text in ('', 'abc', 'ABC ÅÄÖ', 'a,?1\uFFFD ö', 'ab\uFFFDcd', '   '):
        scores, bad = language['score_codes'](language['codes_from_text'](text), models)
        for score, model in zip(scores, models):
            assert abs(score - language['literal_oracle'](text, model)) < 1e-12
            score_checks += 1
    return {'status': 'PASS', 'carried_state_full_suffix_plain_and_numeric_reencryption_checks': checks,
            'cold_reset_differing_fixture_cases': reset_differences, 'wrong_absolute_clock_differing_fixture_cases': clock_differences,
            'UNKNOWN_header_updates_clock_and_suffix_lengths': True, 'literal_score_oracle_checks': score_checks,
            'performed_before_this_run_Eye_plaintext_decoding': True,
            'prior_schema_and_public_message_exposure_not_blinding': True}


def duplicate_check():
    matches = {}
    terms = ('header-state', 'header state', 'printable_keyword_deck', 'keyword_rank_deck', 'rank-mask', 'rank mask')
    for relative in ('notes/IDEAS.md', 'data/research-map.json'):
        matches[relative] = [{'line': i, 'text': line[:1000]} for i, line in enumerate((ROOT / relative).read_text(encoding='utf-8').splitlines(), 1)
                             if any(term in line.lower() for term in terms)]
    return {'matches': matches, 'conclusion': 'Existing body16 deck trials explicitly reset; this is only header-warmed suffix inspection of their original FULL cases, not a new decoder or family/key count.'}


def old_inputs():
    old = {}
    for family, (name, _, _) in FAMILIES.items():
        directory = ROOT / 'results' / (name + '_20261010')
        result = json.loads((directory / 'RESULT.json').read_text(encoding='utf-8'))
        inputs = json.loads((directory / 'INPUTS.json').read_text(encoding='utf-8'))
        manifests = []
        for item in result['generated_manifest']:
            # Integrated root files, never the old cross-worktree paths in receipts.
            path = directory / 'generated' / Path(item['path']).name
            actual = receipt(path)
            assert actual['sha256'] == item['sha256'] and actual['bytes'] == item['bytes']
            manifests.append(actual)
        old[family] = {'directory': str(directory), 'INPUTS': receipt(directory / 'INPUTS.json'),
                       'RESULT': receipt(directory / 'RESULT.json'), 'KEY_TRIAL_ROWS': receipt(directory / 'KEY_TRIAL_ROWS.md'),
                       'generated_integrated_pins': manifests, 'original_counts': {key: result[key] for key in ('total_framed_cases', 'events', 'UNKNOWN_events')},
                       'prior_body16_resets': True}
        for key in ('normalized_keyword', 'initial_deck'):
            source = inputs.get('guarded_function_definitions', inputs.get('guarded_template_definitions', {}))
            stored_pin = source[key]
            if isinstance(stored_pin, dict):
                stored_pin = stored_pin['normalized_definition_sha256']
            assert stored_pin == DEFINITION_PINS[key]
    return old


def top_keep(top, rec, language):
    top.append(rec)
    top.sort(key=lambda item: (-item['scores'][language], item['original_case_id']))
    del top[6:]


def manifest(paths):
    return [dict(receipt(path), regenerate=REGENERATE) for path in paths]


def row_table(packet, result):
    manual = result.get('manual_inspection', {})
    inspected = {family: set(manual.get('key_ids_by_family', {}).get(family, [])) for family in FAMILIES}
    lines = ['# Header-carried deck suffix inspection rows\n\n',
             'These rows reuse original FULL-forward cases only; zero new family/key trials. NOTHING means at least one selected nine-message suffix set for that literal key was read. UNCLEAR means computed but unselected for suffix inspection; no unread key is excluded. Old trial receipts remain unchanged.\n\n']
    for family, (_, _, count) in FAMILIES.items():
        lines.append(f'{family}: {len(inspected[family])} inspected and {1176-len(inspected[family])} uninspected distinct literal keys of1176; {count} existing full cases/key.\n\n')
    lines += ['| FAMILY | literal KEY (ID) | reused full cases | selected suffix sets | result |\n', '|---|---|---:|---:|---|\n']
    selected = Counter((rec['family'], rec['key_id']) for rec in result['selected_sets'])
    for family, (_, _, count) in FAMILIES.items():
        for entry in packet['keys']:
            literal = entry['literal'].replace('|', '\\|').replace('\n', ' ')
            status = 'NOTHING: bounded suffix inspection' if entry['id'] in inspected[family] else 'UNCLEAR: computed, not selected for suffix inspection'
            lines.append(f"| {family} | {literal} ({entry['id']}) | {count} | {selected[family, entry['id']]} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    began = time.monotonic()
    OUT.mkdir(parents=True, exist_ok=True)
    generated = OUT / 'generated'
    generated.mkdir(exist_ok=True)
    dupe = duplicate_check()
    keys_receipt = receipt(keys_path)
    assert keys_receipt['bytes'] == 765762 and keys_receipt['sha256'] == PACKET_SHA
    packet = json.loads(keys_path.read_text(encoding='utf-8'))
    assert len(packet['keys']) == 1176
    hs, language, definitions = load_helpers()
    for entry in packet['keys']:
        assert hs['endpoint']['normalized_keyword'](entry['literal']) == entry['normalized']
    corpus_receipts = {}; models = []
    for lang in LANGUAGES:
        relative, size, expected = CORPORA[lang]
        path = ROOT / relative
        corpus_receipts[lang] = receipt(path)
        assert corpus_receipts[lang]['bytes'] == size and corpus_receipts[lang]['sha256'] == expected
        models.append(language['train'](language['corpus_body'](path.read_text(encoding='utf-8'))))
    model_summaries = dict(zip(LANGUAGES, [model['summary'] for model in models]))
    prior_language_dir = ROOT / 'results/tier1_game_autokey_language_inspection_20261010'
    assert model_summaries == json.loads((prior_language_dir / 'RESULT.json').read_text(encoding='utf-8'))['model_summaries']
    checks = fixtures(hs, language, models, packet['keys'][0])
    original = old_inputs()
    input_receipt = {'date': '2026-10-10', 'screen': 'header-carried deck body plaintext inspection',
                     'owned_paths': ['scripts/tier1_deck_header_state_body.py', 'results/tier1_deck_header_state_body_20261010/**'],
                     'read_allowlist': ['root AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md, data/research-map.json, data/derived/messages.json',
                                        'root scripts/tier1_keyword_deck.py: only normalized_keyword and initial_deck AST definitions',
                                        'root scripts/tier1_printable_keyword_deck.py and tier1_keyword_rank_deck.py named AST definitions',
                                        'root exact original deck INPUTS/RESULT/KEY_TRIAL_ROWS and their manifest-named generated KEYS/case_counts/selected_transcripts',
                                        'root unchanged original KEYS packet', 'root language-inspection script/INPUTS/RESULT and pinned Kalevala FI/EN/manifest'],
                     'method_declared_before_Eyes': METHOD, 'duplicate_preflight': dupe, 'keyword_packet': keys_receipt,
                     'guarded_definitions': definitions, 'prior_deck_inputs': original, 'corpora': corpus_receipts,
                     'root_context_pins': [receipt(ROOT / relative) for relative in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json', 'data/reference_texts/kalevala_manifest.json')],
                     'language_INPUTS': receipt(prior_language_dir / 'INPUTS.json'), 'language_RESULT': receipt(prior_language_dir / 'RESULT.json'),
                     'model_summaries': model_summaries, 'pre_Eye_fixtures': checks, 'regenerate': REGENERATE, 'dependencies': 'Python3 standard library only; exact pinned root inputs', 'random_seeds': []}
    write(OUT / 'INPUTS.json', input_receipt)
    # This run starts actual plaintext decoding only after state/scorer fixtures.
    # Schema was checked during implementation; all nine messages were public.
    message_path = ROOT / 'data/derived/messages.json'
    messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']
    input_receipt['Eye_receipt'] = receipt(message_path)
    write(OUT / 'INPUTS.json', input_receipt)
    streams = [(name, message['values']) for name, message in messages.items()]
    assert len(streams) == 9 and sum(len(cards) for _, cards in streams) == 1036
    tops = {family: {lang: [] for lang in LANGUAGES} for family in FAMILIES}
    defaults = {}; counts = {}; paths = []
    for family, (name, cases_per_key, full_per_key) in FAMILIES.items():
        h = hs[family]
        all_settings = h['settings']()
        assert len(all_settings) == cases_per_key
        stat = Counter(); score_path = generated / (family + '_suffix_scores.jsonl.gz')
        paths.append(score_path)
        old_path = ROOT / 'results' / (name + '_20261010') / 'generated/case_counts.jsonl.gz'
        with gzip.open(old_path, 'rt', encoding='utf-8') as source, score_path.open('wb') as raw:
            with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as dest:
                for original_case_id, line in enumerate(source):
                    old = json.loads(line)
                    key_index, setting_index = divmod(original_case_id, cases_per_key)
                    entry = packet['keys'][key_index]
                    setting = all_settings[setting_index]
                    assert old['key_id'] == entry['id'] and old['setting'] == setting
                    if setting['frame'] != 'full':
                        continue
                    args = parameters(h, entry, setting)
                    records = []; score_sums = [0.0, 0.0]
                    for (msg_name, cards), old_message in zip(streams, old['messages']):
                        full, suffix = carry_suffix(h, cards, args)
                        assert full['events'] == old_message['events'] and full['invalid_events'] == old_message['invalid_events']
                        scores, bad = language['score_codes'](language['codes_from_text'](suffix['plaintext']), models)
                        for index, score in enumerate(scores):
                            score_sums[index] += score / 9
                        stat['suffix_slots'] += suffix['events']; stat['suffix_UNKNOWN'] += suffix['invalid_events']
                        stat['original_full_UNKNOWN'] += full['invalid_events']
                        stat['language_floor_slots'] += bad
                        stat['suffix_valid_messages'] += suffix['all_valid']
                        stat['numeric_full_reencryptions'] += 1
                        stat['suffix_plaintext_reencryptions'] += suffix['all_valid']
                        records.append({'name': msg_name, 'slots': suffix['events'], 'UNKNOWN': suffix['invalid_events'],
                                        'language_floor_slots': bad, 'scores': dict(zip(LANGUAGES, scores)),
                                        'suffix_exact_reencryption': suffix['exact_reencryption'], 'original_full_exact_plaintext_reencryption': full['exact_reencryption'],
                                        'original_full_UNKNOWN': full['invalid_events']})
                    rec = {'family': family, 'original_case_id': original_case_id, 'key_id': entry['id'], 'setting': setting,
                           'scores': dict(zip(LANGUAGES, score_sums)), 'messages': records}
                    dest.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                    for lang in LANGUAGES:
                        top_keep(tops[family][lang], rec, lang)
                    if key_index < 8 and setting_index == 0:
                        defaults[family, original_case_id] = rec
                    stat['reused_full_cases'] += 1
                assert original_case_id + 1 == 1176 * cases_per_key
        assert stat['reused_full_cases'] == 1176 * full_per_key
        counts[family] = dict(stat)
        print(json.dumps({'family_complete': family, 'counts': counts[family]}, ensure_ascii=False), flush=True)
    selected = dict(defaults)
    reasons = {pair: ['first8 fixed default'] for pair in defaults}
    for family in FAMILIES:
        for lang in LANGUAGES:
            for rank, rec in enumerate(tops[family][lang], 1):
                pair = family, rec['original_case_id']
                selected[pair] = rec
                reasons.setdefault(pair, []).append(f'{lang} top6 rank{rank}')
    transcripts = []
    for pair, rec in sorted(selected.items()):
        entry = packet['keys'][int(rec['key_id'][1:]) - 1]
        h = hs[rec['family']]; args = parameters(h, entry, rec['setting'])
        readout = dict(rec, literal=entry['literal'], normalized=entry['normalized'], selected_for=reasons[pair])
        readout['messages'] = []
        for name, cards in streams:
            full, suffix = carry_suffix(h, cards, args)
            readout['messages'].append({'name': name, 'suffix_plaintext_UNKNOWN_UFFFD': suffix['plaintext'],
                                        'suffix_events': suffix['events'], 'suffix_UNKNOWN': suffix['invalid_events'],
                                        'suffix_exact_plaintext_reencryption': suffix['exact_reencryption'],
                                        'original_full_UNKNOWN_positions': full['invalid_positions_and_ranks'],
                                        'original_full_exact_plaintext_reencryption': full['exact_reencryption'],
                                        'full_numeric_rank_trace_reencryption': True, 'clock_at_suffix': 16 if rec['family'] == 'rank_mask' else None})
        transcripts.append(readout)
    transcript_path = generated / 'TRANSCRIPTS.json'; paths.append(transcript_path)
    write(transcript_path, {'method': METHOD, 'cases': transcripts})
    result = {'date': '2026-10-10', 'screen': input_receipt['screen'], 'status': 'UNCLEAR: awaiting bounded manual inspection',
              'zero_new_cipher_or_family_key_trials': True, 'counts': counts, 'model_summaries_unchanged': model_summaries,
              'top6_by_family_and_language': {family: {lang: [{'original_case_id': rec['original_case_id'], 'key_id': rec['key_id'], 'score': rec['scores'][lang]} for rec in tops[family][lang]] for lang in LANGUAGES} for family in FAMILIES},
              'selected_sets': [{'family': rec['family'], 'original_case_id': rec['original_case_id'], 'key_id': rec['key_id'], 'selected_for': rec['selected_for']} for rec in transcripts],
              'selected_transcript_sets': len(transcripts), 'selected_suffix_messages': 9 * len(transcripts),
              'pre_Eye_fixtures': checks, 'original_execution_script': receipt(Path(__file__)),
              'artifacts': manifest(paths), 'regenerate': REGENERATE, 'elapsed_seconds': time.monotonic() - began,
              'p_value': None, 'nulls': 0, 'limits': ['All-valid suffixes are imposed by endpoint/no-adjacent-update structure, not evidence.', 'At most40 selected sets; whole bank is not manually read.', 'Fixed source scores are selection aids, not evidence of a solution.', 'Unselected keys remain UNCLEAR; only literal supplied keys/settings were computed.', 'Prior original trial receipts and counts remain unchanged.']}
    write(OUT / 'RESULT.json', result)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text(row_table(packet, result), encoding='utf-8', newline='\n')
    print(json.dumps({'selected_sets': len(transcripts), 'selected_messages': 9 * len(transcripts), 'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=False), flush=True)


def finalize(keys_path):
    """Record completed human reading; never reruns candidates or changes scores."""
    result_path = OUT / 'RESULT.json'
    result = json.loads(result_path.read_text(encoding='utf-8'))
    packet = json.loads(keys_path.read_text(encoding='utf-8'))
    assert receipt(keys_path)['sha256'] == PACKET_SHA
    transcript_path = OUT / 'generated/TRANSCRIPTS.json'
    pin = next(item for item in result['artifacts'] if Path(item['path']).name == 'TRANSCRIPTS.json')
    assert receipt(transcript_path)['sha256'] == pin['sha256']
    transcripts = json.loads(transcript_path.read_text(encoding='utf-8'))['cases']
    assert len(transcripts) == result['selected_transcript_sets']
    coverage = {family: sorted({rec['key_id'] for rec in transcripts if rec['family'] == family}) for family in FAMILIES}
    manual = {'assessment': 'All selected complete nine-message suffix sets were read. No substantive coherent English/Finnish; scattered short words/letters amidst punctuation/digits and incoherent strings are not leads.',
              'all_selected_suffixes_read_with_invalid_positions_retained': True, 'sets': len(transcripts), 'message_outputs': len(transcripts) * 9,
              'key_ids_by_family': coverage, 'inspected_distinct_keys_by_family': {family: len(ids) for family, ids in coverage.items()},
              'uninspected_distinct_keys_by_family': {family: 1176 - len(ids) for family, ids in coverage.items()},
              'transcript_sha256': receipt(transcript_path)['sha256'], 'original_execution_script_sha256': result['original_execution_script']['sha256'],
              'manual_receipt_script': receipt(Path(__file__)), 'no_new_cases_or_score_changes': True, 'no_unread_key_exclusion': True}
    result['manual_inspection'] = manual
    result['status'] = 'NOTHING: bounded header-carried suffix inspection'
    result['numeric_line'] = f"0 new trials; 28224 existing FULL cases rescored; {len(transcripts)} selected sets/{len(transcripts)*9} suffix outputs read; endpoint {len(coverage['endpoint'])}/1176 and rank-mask {len(coverage['rank_mask'])}/1176 literal keys inspected; no coherent text."
    result['key_rows_status_counts'] = {family: {'NOTHING_bounded_inspection': len(ids), 'UNCLEAR_computed_unread': 1176 - len(ids)} for family, ids in coverage.items()}
    write(result_path, result)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text(row_table(packet, result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--keys', type=Path, default=PACKET)
    options = parser.parse_args()
    assert options.run != options.finalize_inspection, 'Choose one action; finalize only after reading all selected transcripts.'
    if options.run:
        run(options.keys)
    else:
        finalize(options.keys)
