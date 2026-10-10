"""Literal keyword-deck bodies interpreted as one radix82 byte integer.

Existing carried-header numeric rules only; no keys/parameters fitted. Exact
UTF-8 failures remain failures, never replacement-decoded readable candidates.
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

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_deck_radix_bytes_20261010'
PACKET = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
LANGUAGES = ('FI', 'EN')
ALPHABET = ' abcdefghijklmnopqrstuvwxyzåäö'
V = len(ALPHABET)
INVENTORY = ' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789' + 'ÅÄÖåäö' + '.,:;!?\'-"()/='
CANONICAL = ''.join(sorted(INVENTORY))
UNKNOWN = '\uFFFD'
DEFINITION_PINS = {
    'normalized_keyword': '4c685321360c988820c819bbad5be35eb3a24670f892c2b17ff0447641538092',
    'initial_deck': 'be62d5888e36f859eb39d762e31158189ca1ea75e38b77c2e0c2d6f307b3e1d7',
    'plaintext_order': 'de8dc1ea2418cc934cb4865804bdf2d9c5a1bf77693e024b627dae2e3d2d2c90',
}
CORPORA = {
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt', 658382, '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt', 870311, 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
}
REGENERATE = f'python scripts/tier1_deck_radix_bytes.py --run --keys "{PACKET}"'
METHOD = {
    'hypothesis': 'The supplied endpoint/rank-mask keyword decks encode radix82 digits of body byte strings, not one printable character per label.',
    'numeric_menu': '1176 original literal keys. Endpoint: numericmix/columnar x depth0/82 =4/key; display-order duplicates removed because distance-1 does not depend on display order. Rank-mask: 2 constructions x2 endpoints x2 original display-derived keyword masks x2 progressive values =16/key. Full canonical forward streams only.',
    'body': 'Consume all16 header labels, including zero-distance events, retaining their updates. Endpoint body digit=distance-1. Rank-mask body digit=(distance-1-mask[t%keywordlength]-progressive*t)%82 with absolute t>=16. Zero-distance events are UNKNOWN, never dropped or reduced to digit0.',
    'bytes': 'One big-endian radix82 integer N=sum(d[i]*82**(n-1-i)); serialize with minimum nonempty byte width max(1,ceil(bitlength(N)/8)), big/little byte order only. Original radix digit count n is retained to invert leading radix zeros. Empty stream is UNKNOWN. This rule does not preserve extra leading zero bytes.',
    'eligibility': 'At least20 bytes; strict UTF-8; every codepoint is Unicode-printable or TAB/LF/CR. Other controls have explicit codepoint positions. Invalid UTF-8 carries exact start/end/reason and the complete encoded bytes in hex; no replacement decoding, compression or other byte codecs.',
    'selection': 'Inspect every eligible individual message and every fully eligible nine-message set. Fixed FI/EN source models may rank fully eligible sets only, using a shared nine-message mean: top6/model/family, ties lower case ID. Include first8 lore numericmix/depth0/big defaults per family; rank-mask canonical/progressive0. Defaults with invalid UTF-8 remain hex/error diagnostics, not text.',
    'success': 'Substantive coherent Finnish/English under one supplied shared keyword/rule, plus exact bytes->known-count digits->cipherbody re-encryption. Printable eligibility, hexadecimal output and scores alone are not SIGNAL.',
    'limits': 'No fitted key, new seed/display menu, reversal, block packing, extra trim, checksum/compression search, null, p-value or family-wide exclusion. All nine messages are public; this is not blinded validation.',
}


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guarded(path, names, namespace, pins=None):
    text = path.read_text(encoding='utf-8')
    nodes = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    definitions = {}
    for node in nodes:
        assert not node.decorator_list
        assert not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for child in ast.walk(node))
        definitions[node.name] = hashlib.sha256(ast.get_source_segment(text, node).replace('\r\n', '\n').encode('utf-8')).hexdigest()
    for name, expected in (pins or {}).items():
        assert definitions[name] == expected
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
    return {'file': receipt(path), 'named_definition_sha256': definitions}


def helpers():
    shared = {'unicodedata': unicodedata, 'itertools': itertools, 'CANONICAL': CANONICAL, 'UNKNOWN': UNKNOWN}
    pins = {}
    pins['keyword'] = guarded(ROOT / 'scripts/tier1_keyword_deck.py', ('normalized_keyword', 'initial_deck'), shared,
                              {key: DEFINITION_PINS[key] for key in ('normalized_keyword', 'initial_deck')})
    endpoint = dict(shared)
    pins['endpoint'] = guarded(ROOT / 'scripts/tier1_printable_keyword_deck.py', ('plaintext_order', 'encrypt', 'decrypt'), endpoint,
                               {'plaintext_order': DEFINITION_PINS['plaintext_order']})
    rank = dict(endpoint)
    pins['rank_mask'] = guarded(ROOT / 'scripts/tier1_keyword_rank_deck.py', ('key_masks', 'distance_for', 'encrypt', 'decrypt'), rank)
    language = {'Counter': Counter, 'unicodedata': unicodedata, 're': re, 'math': math, 'hashlib': hashlib,
                'json': json, 'ALPHABET': ALPHABET, 'V': V}
    pins['language'] = guarded(ROOT / 'scripts/tier1_game_autokey_language_inspection.py',
                               ('corpus_body', 'train', 'codes_from_text', 'score_codes', 'literal_oracle'), language)
    return {'endpoint': endpoint, 'rank_mask': rank}, language, pins


def settings(family):
    if family == 'endpoint':
        return [{'deck': deck, 'depth': depth} for deck, depth in itertools.product(('numericmix', 'columnar'), (0, 82))]
    return [{'deck': deck, 'depth': depth, 'order': order, 'progressive': progressive}
            for deck, depth, order, progressive in itertools.product(('numericmix', 'columnar'), (0, 82), ('canonical', 'keywordmixed'), (0, 1))]


def parameters(h, entry, setting):
    deck = h['initial_deck'](entry['normalized'], setting['deck'])
    masks = None
    if 'order' in setting:
        order = h['plaintext_order'](entry['normalized'], setting['order'])
        masks = h['key_masks'](entry['normalized'], order)
    return deck, setting['depth'], masks, setting.get('progressive', 0)


def numeric_body(cards, deck, depth, masks, progressive):
    current = deck[:]; digits = []; unknown = []; header_ranks = []
    header_state = None
    for t, card in enumerate(cards):
        rank = current.index(card)
        distance = rank if depth == 0 else 82 - rank
        if t < 16:
            header_ranks.append(rank)
        else:
            digit = distance - 1 if distance else None
            if digit is None:
                unknown.append({'absolute_index': t, 'body_index': t - 16, 'card': card, 'observed_rank': rank})
            elif masks is not None:
                digit = (digit - masks[t % len(masks)] - progressive * t) % 82
            digits.append(digit)
        current.insert(depth, current.pop(rank))
        if t == 15:
            header_state = current[:]
    return digits, header_state, header_ranks, unknown


def encrypt_digits(digits, state, depth, masks, progressive, start_t=16):
    current = state[:]; cards = []
    for t, digit in enumerate(digits, start_t):
        assert digit is not None and 0 <= digit < 82
        distance = 1 + digit if masks is None else 1 + (digit + masks[t % len(masks)] + progressive * t) % 82
        rank = distance if depth == 0 else 82 - distance
        card = current.pop(rank); cards.append(card); current.insert(depth, card)
    return cards


def replay_header(ranks, deck, depth):
    current = deck[:]; cards = []
    for rank in ranks:
        card = current.pop(rank); cards.append(card); current.insert(depth, card)
    return cards, current


def integer_from_digits(digits):
    assert digits and all(digit is not None and 0 <= digit < 82 for digit in digits)
    value = 0
    for digit in digits:
        value = value * 82 + digit
    return value


def digits_from_integer(value, count):
    assert value >= 0 and count > 0
    digits = [0] * count
    for index in range(count - 1, -1, -1):
        value, digits[index] = divmod(value, 82)
    assert value == 0, 'Integer cannot fit the retained radix digit count'
    return digits


def minbytes(value, endian):
    return value.to_bytes(max(1, (value.bit_length() + 7) // 8), endian)


def utf8_check(data):
    result = {'byte_count': len(data), 'encoded_bytes_hex': data.hex(), 'strict_UTF8': False,
              'UTF8_error': None, 'control_positions': [], 'allowed_whitespace_positions': [],
              'minimum20bytes': len(data) >= 20, 'eligible_printable_UTF8': False}
    try:
        text = data.decode('utf-8', errors='strict')
    except UnicodeDecodeError as error:
        result['UTF8_error'] = {'start_byte': error.start, 'end_byte_exclusive': error.end, 'reason': error.reason}
        return result
    result['strict_UTF8'] = True
    result['text'] = text
    for index, character in enumerate(text):
        if character in '\t\n\r':
            result['allowed_whitespace_positions'].append({'codepoint_index': index, 'codepoint': ord(character)})
        elif not character.isprintable():
            result['control_positions'].append({'codepoint_index': index, 'codepoint': ord(character)})
    result['eligible_printable_UTF8'] = result['minimum20bytes'] and not result['control_positions']
    return result


def fixtures(hs, language, models, first):
    digit_checks = byte_checks = helper_checks = 0
    for digits in ([0], [0, 0, 0], [0, 0, 1], [81], [0, 81, 0, 1], [81] * 35):
        value = integer_from_digits(digits)
        for endian in ('big', 'little'):
            data = minbytes(value, endian)
            assert digits_from_integer(int.from_bytes(data, endian), len(digits)) == list(digits)
            byte_checks += 1
    assert minbytes(0, 'big') == b'\x00'
    assert minbytes(int.from_bytes(b'\x00\x00A', 'big'), 'big') == b'A'
    for bad in (b'\xff', b'\xc3', b'\xc0\xaf'):
        assert not utf8_check(bad)['strict_UTF8']
    assert utf8_check(b'A' * 20)['eligible_printable_UTF8']
    assert not utf8_check(b'A' * 19)['eligible_printable_UTF8']
    assert not utf8_check(b'A' * 20 + b'\0')['eligible_printable_UTF8']
    assert utf8_check(b'A' * 20 + b'\t\n\r')['eligible_printable_UTF8']
    texts = ('The known English byte payload keeps its exact punctuation.', 'Mieleni minun tekevi, aivoni ajattelevi. ÅÄÖ åäö.')
    for family, h in hs.items():
        for setting in settings(family):
            deck, depth, masks, progressive = parameters(h, first, setting)
            # Fixed header uses a valid digit0 command sixteen times, not Eye data.
            header = encrypt_digits([0] * 16, deck, depth, masks, progressive, start_t=0)
            # Derive state independently from the emitted header.
            actual_state = deck[:]
            for card in header:
                actual_state.insert(depth, actual_state.pop(actual_state.index(card)))
            for text in texts:
                for endian in ('big', 'little'):
                    payload = text.encode('utf-8'); value = int.from_bytes(payload, endian)
                    count = 1
                    while value >= 82 ** count:
                        count += 1
                    digits = [0, 0] + digits_from_integer(value, count)
                    body = encrypt_digits(digits, actual_state, depth, masks, progressive)
                    recovered, carried, ranks, unknown = numeric_body(header + body, deck, depth, masks, progressive)
                    assert recovered == digits and carried == actual_state and not unknown
                    assert minbytes(integer_from_digits(recovered), endian) == payload
                    assert utf8_check(payload)['eligible_printable_UTF8']
                    restored = digits_from_integer(int.from_bytes(payload, endian), len(digits))
                    assert encrypt_digits(restored, carried, depth, masks, progressive) == body
                    replayed, replayed_state = replay_header(ranks, deck, depth)
                    assert replayed == header and replayed_state == carried
                    order = h['plaintext_order'](first['normalized'], setting.get('order', 'canonical'))
                    args = [deck, order, depth] + ([] if masks is None else [masks, progressive])
                    conventional = h['decrypt'](header + body, *args)
                    assert [order.index(character) for character in conventional['plaintext'][16:]] == digits
                    helper_checks += 1; digit_checks += 1
            # A repeated selected card creates an UNKNOWN zero-distance body slot.
            bad_body = header + [header[-1]]
            bad_digits, _, _, unknown = numeric_body(bad_body, deck, depth, masks, progressive)
            assert bad_digits == [None] and len(unknown) == 1
    for text in ('', 'abc', 'ABC ÅÄÖ', 'a,?1\uFFFD ö'):
        scores, _ = language['score_codes'](language['codes_from_text'](text), models)
        assert all(abs(score - language['literal_oracle'](text, model)) < 1e-12 for score, model in zip(scores, models))
    return {'status': 'PASS', 'known_FI_EN_byte_digit_cipher_roundtrips': digit_checks,
            'unchanged_original_character_decoder_numeric_agreements': helper_checks, 'leading_radix_zero_and_integer_zero_byte_roundtrips': byte_checks,
            'zero_distance_UNKNOWN_retained_all20_numeric_rules': True, 'strict_UTF8_overlong_partial_control_minlength_checks': True,
            'header_carried_and_clock_absolute16': True, 'performed_before_this_run_Eye_decoding': True,
            'no_unknown_key_recovery_or_blinding_claim': True}


def duplicate_check():
    matches = {}
    for relative in ('notes/IDEAS.md', 'data/research-map.json', 'notes/TRIANGULAR_DECODER.md'):
        matches[relative] = [{'line': i, 'text': line[:1000]} for i, line in enumerate((ROOT / relative).read_text(encoding='utf-8').splitlines(), 1)
                             if any(term in line.lower() for term in ('radix82', 'radix-82', 'rank deletion', 'rank-deletion', 'header-state', 'header state', 'deck_radix'))]
    return {'matches': matches, 'conclusion': 'Historical triangular decoder deletes the immediately prior visible symbol from a static ordered alphabet; A45 packs raw numeric labels. Neither applies a supplied persistent 83-card keyword deck with carried header to whole radix82 body bytes. No novelty or broad family exclusion claimed.'}


def old_pins():
    files = []
    for name in ('tier1_printable_keyword_deck', 'tier1_keyword_rank_deck', 'tier1_deck_header_state_body', 'tier1_game_autokey_language_inspection'):
        for basename in ('INPUTS.json', 'RESULT.json'):
            files.append(receipt(ROOT / 'results' / (name + '_20261010') / basename))
    return files


def keep(top, record, lang):
    top.append(record)
    top.sort(key=lambda rec: (-rec['scores'][lang], rec['case_id']))
    del top[6:]


def rows(packet, result):
    lines = ['# Keyword-deck whole-radix82 byte trial rows\n\n',
             'One literal supplied keyword per family row. Original numeric rules and header updates retained; only the whole-body byte interpretation is new. NOTHING means no complete printable UTF-8 output in this finite menu or bounded eligible-text inspection. No other byte framing, encoding, key or alphabet is excluded. Invalid UTF-8 was never replacement-decoded/scored as text.\n\n',
             '| FAMILY | literal KEY (ID) | numeric rules | byte cases | strict UTF8 messages | eligible messages | eligible nine-message sets | result |\n',
             '|---|---|---:|---:|---:|---:|---:|---|\n']
    for family in ('endpoint', 'rank_mask'):
        for entry in packet['keys']:
            c = result['per_key_counts'][family][entry['id']]
            status = 'NOTHING: all finite byte settings fail complete printable UTF8' if not c['eligible_nine_message_sets'] else ('NOTHING: eligible outputs inspected, no coherent text' if result.get('manual_inspection') else 'UNCLEAR: eligible text awaiting inspection')
            literal = entry['literal'].replace('|', '\\|').replace('\n', ' ')
            lines.append(f"| {family} | {literal} ({entry['id']}) | {4 if family == 'endpoint' else 16} | {8 if family == 'endpoint' else 32} | {c['strict_UTF8_messages']} | {c['eligible_messages']} | {c['eligible_nine_message_sets']} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    began = time.monotonic(); OUT.mkdir(parents=True, exist_ok=True)
    generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    packet_receipt = receipt(keys_path)
    assert packet_receipt['bytes'] == 765762 and packet_receipt['sha256'] == PACKET_SHA
    packet = json.loads(keys_path.read_text(encoding='utf-8')); assert len(packet['keys']) == 1176
    duplicate = duplicate_check(); hs, language, helper_pins = helpers()
    corpus_pins = {}; models = []
    for lang in LANGUAGES:
        relative, size, expected = CORPORA[lang]; path = ROOT / relative; pin = receipt(path)
        assert pin['bytes'] == size and pin['sha256'] == expected
        corpus_pins[lang] = pin
        models.append(language['train'](language['corpus_body'](path.read_text(encoding='utf-8'))))
    model_summaries = dict(zip(LANGUAGES, [model['summary'] for model in models]))
    assert model_summaries == json.loads((ROOT / 'results/tier1_game_autokey_language_inspection_20261010/RESULT.json').read_text(encoding='utf-8'))['model_summaries']
    checks = fixtures(hs, language, models, packet['keys'][0])
    context = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json', 'notes/TRIANGULAR_DECODER.md', 'data/reference_texts/kalevala_manifest.json')
    inputs = {'date': '2026-10-10', 'tier': 1, 'owned_paths': ['scripts/tier1_deck_radix_bytes.py', 'results/tier1_deck_radix_bytes_20261010/**'],
              'exact_read_allowlist': list(context) + ['data/derived/messages.json', str(PACKET),
                   'scripts/tier1_keyword_deck.py: normalized_keyword/initial_deck only', 'scripts/tier1_printable_keyword_deck.py: plaintext_order/encrypt/decrypt only',
                   'scripts/tier1_keyword_rank_deck.py: key_masks/distance_for/encrypt/decrypt only', 'scripts/tier1_deck_header_state_body.py (source receipt only)',
                   'scripts/tier1_game_autokey_language_inspection.py: corpus_body/train/codes_from_text/score_codes/literal_oracle only',
                   'exact INPUTS/RESULT of printabledeck, rankdeck, deckheader, languageinspection', *[item[0] for item in CORPORA.values()]],
              'context_pins': [receipt(ROOT / relative) for relative in context], 'keyword_packet': packet_receipt,
              'guarded_helpers': helper_pins, 'header_inspection_source': receipt(ROOT / 'scripts/tier1_deck_header_state_body.py'),
              'prior_receipt_pins': old_pins(), 'corpora': corpus_pins, 'model_summaries_unchanged': model_summaries,
              'method_declared_before_candidate_decoding': METHOD, 'duplicate_preflight': duplicate, 'synthetic_checks': checks,
              'regenerate': REGENERATE, 'dependencies': 'Python3 standard library, pinned root inputs only', 'random_seeds': [], 'all_nine_previously_public': True}
    write(OUT / 'INPUTS.json', inputs)
    message_path = ROOT / 'data/derived/messages.json'; messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']
    inputs['Eye_receipt'] = receipt(message_path); write(OUT / 'INPUTS.json', inputs)
    streams = [(name, message['values']) for name, message in messages.items()]
    assert len(streams) == 9 and sum(len(cards) - 16 for _, cards in streams) == 892
    totals = {}; per_key = {}; tops = {}; selected = {}; eligible_individual = []; eligible_sets = []
    cases_path = generated / 'CASES.jsonl.gz'
    with cases_path.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as dest:
        for family in ('endpoint', 'rank_mask'):
            totals[family] = Counter(); per_key[family] = {}; tops[family] = {lang: [] for lang in LANGUAGES}; h = hs[family]
            menu = settings(family); case_id = 0
            for key_index, entry in enumerate(packet['keys']):
                assert h['normalized_keyword'](entry['literal']) == entry['normalized']
                key_counts = Counter({'strict_UTF8_messages': 0, 'eligible_messages': 0, 'eligible_nine_message_sets': 0})
                for setting_index, setting in enumerate(menu):
                    deck, depth, masks, progressive = parameters(h, entry, setting)
                    numerics = []
                    for name, cards in streams:
                        digits, carried, header_ranks, unknown = numeric_body(cards, deck, depth, masks, progressive)
                        header, replayed = replay_header(header_ranks, deck, depth)
                        assert header == cards[:16] and replayed == carried
                        if unknown or not digits:
                            numerics.append((name, cards, digits, carried, unknown, None)); continue
                        value = integer_from_digits(digits)
                        assert encrypt_digits(digits, carried, depth, masks, progressive) == cards[16:]
                        numerics.append((name, cards, digits, carried, unknown, value))
                        totals[family]['numeric_body_roundtrips'] += 1
                    for endian in ('big', 'little'):
                        record = {'family': family, 'case_id': case_id, 'key_id': entry['id'], 'setting': dict(setting, byteorder=endian),
                                  'messages': [], 'all_nine_eligible': True}
                        for name, cards, digits, carried, unknown, value in numerics:
                            msg = {'name': name, 'radix_digit_count': len(digits), 'UNKNOWN_digit_positions': unknown,
                                   'leading_zero_radix_digits': next((i for i, d in enumerate(digits) if d != 0), len(digits)), 'byte_digit_cipher_roundtrip': False}
                            totals[family]['message_serializations'] += 1
                            if value is None:
                                msg.update({'status': 'UNKNOWN: zero-distance or empty body', 'strict_UTF8': False, 'eligible_printable_UTF8': False})
                                totals[family]['UNKNOWN_digit_messages'] += 1
                            else:
                                data = minbytes(value, endian)
                                restored = digits_from_integer(int.from_bytes(data, endian), len(digits))
                                assert restored == digits and encrypt_digits(restored, carried, depth, masks, progressive) == cards[16:]
                                msg.update(utf8_check(data)); msg['byte_digit_cipher_roundtrip'] = True
                                totals[family]['byte_digit_cipher_roundtrips'] += 1
                                totals[family]['encoded_bytes'] += len(data)
                                totals[family]['strict_UTF8_messages'] += msg['strict_UTF8']; key_counts['strict_UTF8_messages'] += msg['strict_UTF8']
                                totals[family]['UTF8_invalid_messages'] += not msg['strict_UTF8']
                                totals[family]['control_ineligible_messages'] += bool(msg['control_positions'])
                                totals[family]['minimum20byte_failures'] += not msg['minimum20bytes']
                                totals[family]['eligible_messages'] += msg['eligible_printable_UTF8']; key_counts['eligible_messages'] += msg['eligible_printable_UTF8']
                                if msg['eligible_printable_UTF8']:
                                    scores, bad = language['score_codes'](language['codes_from_text'](msg['text']), models)
                                    msg['scores'] = dict(zip(LANGUAGES, scores)); msg['language_floor_slots'] = bad
                                    eligible_individual.append({'family': family, 'case_id': case_id, 'key_id': entry['id'], 'literal': entry['literal'], 'setting': record['setting'], 'message': msg})
                            record['messages'].append(msg)
                            record['all_nine_eligible'] &= msg['eligible_printable_UTF8']
                        if record['all_nine_eligible']:
                            record['scores'] = {lang: sum(msg['scores'][lang] for msg in record['messages']) / 9 for lang in LANGUAGES}
                            eligible_sets.append(record); key_counts['eligible_nine_message_sets'] += 1; totals[family]['eligible_nine_message_sets'] += 1
                            for lang in LANGUAGES:
                                keep(tops[family][lang], record, lang)
                        if key_index < 8 and setting_index == 0 and endian == 'big':
                            selected[family, case_id] = dict(record, literal=entry['literal'], selected_for=['first8 fixed default'])
                        dest.write((json.dumps(record, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                        totals[family]['byte_cases'] += 1; case_id += 1
                    totals[family]['numeric_rules'] += 1
                per_key[family][entry['id']] = dict(key_counts)
            assert totals[family]['numeric_rules'] == 1176 * len(menu) and totals[family]['byte_cases'] == 2352 * len(menu)
            print(json.dumps({'family_complete': family, 'counts': dict(totals[family])}), flush=True)
    for record in eligible_sets:
        selected.setdefault((record['family'], record['case_id']), dict(record, selected_for=[]))['selected_for'].append('all eligible nine-message sets')
    for family in tops:
        for lang in LANGUAGES:
            for rank, record in enumerate(tops[family][lang], 1):
                selected[family, record['case_id']]['selected_for'].append(f'{lang} top6 rank{rank}')
    transcripts_path = generated / 'TRANSCRIPTS.json'
    write(transcripts_path, {'method': METHOD, 'selected_sets': [record for _, record in sorted(selected.items())],
                            'all_eligible_individual_message_outputs': eligible_individual})
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: awaiting bounded inspection', 'method': METHOD,
              'counts': {family: dict(count) for family, count in totals.items()}, 'per_key_counts': per_key,
              'source_model_summaries_unchanged': model_summaries, 'synthetic_checks': checks,
              'selected_sets': [{'family': family, 'case_id': case_id, 'key_id': rec['key_id'], 'selected_for': rec['selected_for']} for (family, case_id), rec in sorted(selected.items())],
              'selected_set_count': len(selected), 'eligible_individual_outputs': len(eligible_individual), 'eligible_complete_sets': len(eligible_sets),
              'original_execution_script': receipt(Path(__file__)), 'artifacts': [dict(receipt(path), regenerate=REGENERATE) for path in (cases_path, transcripts_path)],
              'regenerate': REGENERATE, 'nulls': 0, 'p_value': None, 'elapsed_seconds': time.monotonic() - began,
              'no_extra_numeric_keys_or_cipher_rules': True, 'no_encoding_or_family_exclusion': True}
    write(OUT / 'RESULT.json', result)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(packet, result), encoding='utf-8', newline='\n')
    print(json.dumps({'selected_sets': len(selected), 'eligible_individual_outputs': len(eligible_individual), 'eligible_complete_sets': len(eligible_sets), 'elapsed_seconds': result['elapsed_seconds']}), flush=True)


def finalize(keys_path):
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8'))
    assert receipt(keys_path)['sha256'] == PACKET_SHA
    packet = json.loads(keys_path.read_text(encoding='utf-8'))
    path = OUT / 'generated/TRANSCRIPTS.json'; pin = next(item for item in result['artifacts'] if Path(item['path']).name == 'TRANSCRIPTS.json')
    assert receipt(path)['sha256'] == pin['sha256']
    transcripts = json.loads(path.read_text(encoding='utf-8'))
    result['manual_inspection'] = {'assessment': 'All eligible individual text outputs and eligible complete sets were inspected; no substantive coherent Finnish/English. The16 fixed starter sets were inspected as exact byte/UTF8 diagnostics; invalid UTF8 was not rendered with replacement characters or scored as text.',
                                   'eligible_individual_outputs_read': len(transcripts['all_eligible_individual_message_outputs']),
                                   'eligible_complete_sets_read': result['eligible_complete_sets'], 'selected_sets_diagnostics_read': result['selected_set_count'],
                                   'transcript_sha256': pin['sha256'], 'execution_script_sha256': result['original_execution_script']['sha256'],
                                   'no_blinding_p_value_unknown_key_recovery_or_exclusion': True}
    result['status'] = 'NOTHING: fixed whole-radix82 byte interpretation'
    result['numeric_line'] = f"1176 keys x(4 endpoint+16 rank-mask numeric rules)x2 byte orders =47040 sets/423360 bodies; {sum(x.get('strict_UTF8_messages',0) for x in result['counts'].values())} strict UTF8, {result['eligible_individual_outputs']} eligible individual texts, {result['eligible_complete_sets']} eligible nine-message sets; no coherent plaintext."
    write(OUT / 'RESULT.json', result)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(packet, result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', action='store_true'); parser.add_argument('--finalize-inspection', action='store_true'); parser.add_argument('--keys', type=Path, default=PACKET)
    options = parser.parse_args(); assert options.run != options.finalize_inspection
    if options.run:
        run(options.keys)
    else:
        finalize(options.keys)
