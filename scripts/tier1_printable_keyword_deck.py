"""Literal keyword insertion-deck trial with a fixed complete printable82 inventory.

Known-key fixtures precede Eye access. A tiny fixed probe selects bounded
transcripts for manual inspection; neither validity nor probe score is SIGNAL.
Repository helpers are loaded as two guarded function definitions, never main.
"""
import argparse
import ast
from collections import Counter
import gzip
import hashlib
import heapq
import itertools
import json
from pathlib import Path
import re
import string
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_printable_keyword_deck_20261010'
KEY_PATH = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
KEY_BYTES = 765762
TEMPLATE = WORK / 'scripts/tier1_keyword_deck.py'
ROOT_INPUTS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
               'notes/DEV_STATEMENTS.md', 'data/research-map.json', 'data/derived/messages.json')
PUNCTUATION = '.,:;!?\'-"()/='
INVENTORY = ' ' + string.ascii_uppercase + string.ascii_lowercase + string.digits + 'ÅÄÖåäö' + PUNCTUATION
CANONICAL = ''.join(sorted(INVENTORY))
UNKNOWN = '\uFFFD'
# Fixed before Eye evaluation. These short lists are diagnostic selectors only.
PROBES = {
    'English': {'words': ('THE', 'AND', 'OF', 'TO', 'IN', 'IS', 'IT', 'THAT', 'FOR', 'WITH'),
                'bigrams': ('TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND')},
    'Finnish': {'words': ('JA', 'ON', 'EI', 'SE', 'KUN', 'JOS', 'NIIN', 'ETTÄ', 'ONKO', 'OLE'),
                'bigrams': ('IN', 'EN', 'AN', 'ON', 'TA', 'TE', 'ST', 'SI', 'AI', 'EI')},
}
WORD_RE = re.compile(r'[A-ZÅÄÖ]+')
TOP_TRANSCRIPTS = 12
STARTER_TRANSCRIPTS = 'Best fixed joint-probe case and numericmix/canonical/depth0/full per each first8 pinned starter keys.'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    raw = path.read_bytes()
    norm = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(raw), 'sha256': sha(raw),
            'normalized_utf8_lf_sha256': sha(norm)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def load_template():
    source = TEMPLATE.read_text(encoding='utf-8-sig')
    tree = ast.parse(source)
    names = ('normalized_keyword', 'initial_deck')
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    for node in nodes:
        assert not node.decorator_list
        assert not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                       for child in ast.walk(node))
    namespace = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(TEMPLATE) + ':guarded_definitions', 'exec'), namespace)
    functions = {node.name: sha(ast.get_source_segment(source, node).replace('\r\n', '\n').encode('utf-8'))
                 for node in nodes}
    return namespace['normalized_keyword'], namespace['initial_deck'], functions


def plaintext_order(keyword, mode):
    if mode == 'canonical':
        order = CANONICAL
    elif mode == 'keywordmixed':
        seed = ''.join(dict.fromkeys(char for char in keyword if char in CANONICAL))
        order = seed + ''.join(char for char in CANONICAL if char not in seed)
    else:
        raise ValueError(mode)
    assert len(order) == len(set(order)) == 82 and set(order) == set(CANONICAL)
    return order


def encrypt(text, deck, order, depth):
    current = deck[:]
    character_to_distance = {char: j + 1 for j, char in enumerate(order)}
    cards = []
    for char in text:
        distance = character_to_distance[char]
        rank = distance if depth == 0 else 82 - distance
        assert rank != depth
        card = current.pop(rank)
        current.insert(depth, card)
        cards.append(card)
    return cards


def decrypt(cards, deck, order, depth):
    current = deck[:]
    decoded = []
    invalid = []
    for index, card in enumerate(cards):
        rank = current.index(card)
        distance = rank if depth == 0 else 82 - rank
        if distance:
            char = order[distance - 1]
        else:
            char = UNKNOWN
            invalid.append({'index': index, 'card': card, 'observed_rank': rank})
        decoded.append(char)
        selected = current.pop(rank)
        current.insert(depth, selected)  # Even UNKNOWN events retain their literal update.
    text = ''.join(decoded)
    all_valid = bool(cards) and not invalid
    exact = encrypt(text, deck, order, depth) == cards if all_valid else None
    if all_valid:
        assert exact
    assert text.count(UNKNOWN) == len(invalid)
    return {'plaintext': text, 'events': len(cards), 'invalid_events': len(invalid),
            'invalid_positions_and_ranks': invalid, 'all_valid': all_valid,
            'exact_reencryption': exact}


def probe(text):
    # Case folding is selector-only; decoded output remains byte-for-byte intact.
    tokens = WORD_RE.findall(text.upper())
    token_counts = Counter(tokens)
    bigram_counts = Counter(token[j:j + 2] for token in tokens for j in range(len(token) - 1))
    result = {}
    for language, definition in PROBES.items():
        words = {word: token_counts[word] for word in definition['words'] if token_counts[word]}
        bigrams = {pair: bigram_counts[pair] for pair in definition['bigrams'] if bigram_counts[pair]}
        word_hits, bigram_hits = sum(words.values()), sum(bigrams.values())
        result[language] = {'word_hits': word_hits, 'bigram_hits': bigram_hits,
                            'diagnostic': (8 * word_hits + bigram_hits) / max(1, len(text)),
                            'matched_words': words, 'matched_bigrams': bigrams}
    return result


def settings():
    return [{'deck': deck, 'order': order, 'depth': depth, 'frame': frame}
            for deck, order, depth, frame in itertools.product(
                ('numericmix', 'columnar'), ('canonical', 'keywordmixed'), (0, 82), ('full', 'body16'))]


def setting_name(setting):
    return '.'.join(str(setting[key]) for key in ('deck', 'order', 'depth', 'frame'))


def fixtures(normalize, initial_deck):
    assert len(PUNCTUATION) == len(set(PUNCTUATION)) == 13
    assert len(INVENTORY) == len(set(INVENTORY)) == 82
    assert ''.join(sorted(CANONICAL)) == CANONICAL
    assert normalize(' kolmisilma\u0308 ') == 'KOLMISILMÄ'
    assert normalize(' noita\n ja\tnoita ') == 'NOITA JA NOITA'
    assert initial_deck('AB', 'numericmix')[:2] == [65, 66]
    assert initial_deck('AB', 'columnar') == list(range(0, 83, 2)) + list(range(1, 83, 2))
    texts = [INVENTORY, 'The eyes reveal the world! Noita?', 'Noita ja Kolmisilmä. Ää Öö Åå',
             'The eyes return', 'The eyes reveal the world! Noita?']
    roundtrips, spans, resets = 0, 0, 0
    for literal, deck_mode, order_mode, depth in itertools.product(
            ('NOITA', 'KOLMISILMÄ', 'SAMP0'), ('numericmix', 'columnar'),
            ('canonical', 'keywordmixed'), (0, 82)):
        keyword = normalize(literal)
        deck = initial_deck(keyword, deck_mode)
        order = plaintext_order(keyword, order_mode)
        outputs = [encrypt(text, deck, order, depth) for text in texts]
        for text, cards in zip(texts, outputs):
            result = decrypt(cards, deck, order, depth)
            assert result['plaintext'] == text and result['exact_reencryption']
            assert all(a != b for a, b in zip(cards, cards[1:]))
            roundtrips += 1
        assert outputs[1] == outputs[4] and outputs[1][:9] == outputs[3][:9]
        resets += 1
        spanning = encrypt(order[-1] * 83, deck, order, depth)
        assert sorted(spanning) == list(range(83))
        assert all(a != b for a, b in zip(spanning, spanning[1:]))
        assert decrypt(spanning, deck, order, depth)['plaintext'] == order[-1] * 83
        spans += 1
    assert decrypt([], list(range(83)), CANONICAL, 0)['all_valid'] is False
    assert decrypt([0, 1, 1], list(range(83)), CANONICAL, 0)['invalid_positions_and_ranks'] == [
        {'index': 0, 'card': 0, 'observed_rank': 0}, {'index': 2, 'card': 1, 'observed_rank': 0}]
    assert decrypt([82, 81, 81], list(range(83)), CANONICAL, 82)['invalid_positions_and_ranks'] == [
        {'index': 0, 'card': 82, 'observed_rank': 82}, {'index': 2, 'card': 81, 'observed_rank': 82}]
    assert probe('The and of the world')['English']['word_hits'] == 4
    assert probe('JA ON EI SE')['Finnish']['word_hits'] == 4
    assert probe('T' + UNKNOWN + 'HE')['English']['matched_bigrams'] == {'HE': 1}
    assert probe('the! THE')['English']['matched_words'] == {'THE': 2}
    assert len(settings()) == len({setting_name(s) for s in settings()}) == 16
    return {'inventory_distinct_count': 82, 'punctuation_distinct_count': 13,
            'known_keyword_roundtrips': roundtrips, 'shared_reset_prefix_cases': resets,
            'all83_far_endpoint_cycles': spans, 'both_endpoint_reserved_repeat_empty_cases': True,
            'diagnostic_case_boundaries_UNKNOWN_context_tests': True,
            'decoder_rules': 8, 'frames_per_rule': 2, 'framed_cases_per_keyword': 16,
            'before_Eye_access': True, 'known_key_sanity_not_unknown_key_recovery': True}


def verify_messages(packet):
    assert len(packet['messages']) == 9
    for name, message in packet['messages'].items():
        assert len(message['values']) >= 16
        assert len(message['values']) == len(message['trigrams'])
        for index, (card, trigram) in enumerate(zip(message['values'], message['trigrams'])):
            assert 0 <= card < 83 and trigram['value'] == card and trigram['index'] == index
        assert all(a != b for a, b in zip(message['values'], message['values'][1:]))


def markdown_literal(text):
    return json.dumps(text, ensure_ascii=False).replace('|', '&#124;')


def finalize_inspection():
    path = OUT / 'RESULT.json'
    result = json.loads(path.read_text(encoding='utf-8'))
    assert result['status'] == 'UNCLEAR' and result['manual_inspection']['status'] == 'pending'
    selected = json.loads((OUT / 'generated/selected_transcripts.json').read_text(encoding='utf-8'))
    inspected = Counter(case['key_id'] for case in selected['cases'])
    keys = {case['key_id']: case['literal'] for case in selected['cases']}
    result['status'] = 'NOTHING'
    result['manual_inspection'] = {
        'status': 'completed_no_substantive_readable_passage',
        'cases': len(selected['cases']), 'message_transcripts': 9 * len(selected['cases']),
        'distinct_inspected_keys': len(inspected),
        'distinct_uninspected_keys': result['unique_normalized_literal_keys'] - len(inspected),
        'literal_keys_with_full_transcript_inspection': [
            {'id': key, 'literal': keys[key], 'framed_cases_inspected': inspected[key]} for key in sorted(inspected)],
        'remaining_keys_readability': 'unexamined',
        'selection': selected['selection'],
        'limits': 'NOTHING applies to bounded inspected cases only. Other literal keys remain UNCLEAR: computed, not selected for full inspection. Chance fragments and complete validity supply no SIGNAL; no cipher-family exclusion.'}
    result['key_rows_status_counts'] = {'NOTHING_bounded_inspected_cases': len(inspected),
                                      'UNCLEAR_computed_not_selected_for_full_inspection': result['unique_normalized_literal_keys'] - len(inspected)}
    result['potential_readable_candidates'] = 0
    result['decision'] = 'No substantive coherent English/Finnish in the bounded selected transcripts; exact all-valid reencryption is an implementation property, not evidence of language.'
    with path.open('w', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2); handle.write('\n')
    rows_path = OUT / 'KEY_TRIAL_ROWS.md'
    rows = rows_path.read_text(encoding='utf-8').splitlines()
    finalized = []
    for line in rows:
        if line.startswith('Status: UNCLEAR.'):
            line = 'Overall bounded inspection: NOTHING. Selected fixed-diagnostic and starter transcripts contained no substantive readable passage. Other literal keys are computed but not selected for full inspection; validity is not SIGNAL.'
        if line.startswith('| printable82 fixed-insertion / '):
            key = line.split(' / ', 1)[1].split(' | ', 1)[0]
            if key in inspected:
                line = line.replace('| 0 | UNCLEAR: computed, not selected for full inspection |',
                                    '| ' + str(inspected[key]) + ' | NOTHING: inspected cases only |')
        finalized.append(line)
    with rows_path.open('w', encoding='utf-8', newline='\n') as handle:
        handle.write('\n'.join(finalized) + '\n')
    print(json.dumps({'status': result['status'], 'manual_cases': len(selected['cases']),
                      'message_transcripts': 9 * len(selected['cases'])}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--finalize-no-readable', action='store_true',
                        help='After explicitly inspecting the bounded selected transcripts, finalize own provisional receipt.')
    args = parser.parse_args()
    if args.finalize_no_readable:
        finalize_inspection()
        return
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md')), 'Preserve existing receipts'
    started = time.monotonic()
    normalize, initial_deck, helper_hashes = load_template()
    checks = fixtures(normalize, initial_deck)
    print(json.dumps({'fixtures': checks, 'Eye_values_not_accessed_yet': True}, ensure_ascii=True), flush=True)
    raw_keys = KEY_PATH.read_bytes()
    assert len(raw_keys) == KEY_BYTES and sha(raw_keys) == KEY_SHA, 'Authorized keyword packet pin changed'
    keyword_packet = json.loads(raw_keys.decode('utf-8-sig'))
    records = keyword_packet['keys']
    assert len(records) == 1176 and len({r['normalized'] for r in records}) == 1176
    for record in records:
        assert normalize(record['literal']) == record['normalized']
        assert sha(record['normalized'].encode('utf-8')) == record['normalization_sha256']
        assert [ord(c) for c in record['normalized']] == record['Unicode_ordinals']
        assert [ord(c) % 83 for c in record['normalized']] == record['ordinal_mod83']
    protocol = {
        'family': 'Experimental keyword fixed-insertion83-card deck, complete printable82 inventory.',
        'inventory_unsorted': INVENTORY, 'inventory_canonical_increasing_Unicode': CANONICAL,
        'punctuation13': PUNCTUATION, 'inventory_size': 82,
        'keywordmixed': 'Deduplicate normalized pinned keyword characters present in inventory82; append remaining canonical increasing-Unicode inventory. Same supplied keyword, no second key.',
        'initial_decks': 'Unchanged guarded numericmix/columnar definitions from keyword_deck.py.',
        'ranks': 'Character indexj=0..81 -> distancej+1. Endpoint0 rank=distance; endpoint82 rank=82-distance. All82 nonhold ranks; no fitted palette.',
        'update': 'Locate observed card, decode current nonhold rank or explicit UNKNOWN for hold, remove card and insert at fixed endpoint even for UNKNOWN events.',
        'frames': ['full canonical numerical-card stream', 'body16 canonical numerical-card stream'],
        'resets': 'Same deck and letter order reset per original message and per framing; forward only, no header warmup on body16.',
        'pre_input_menu_count_correction': 'Root confirmed eight decoder rules ×two frames=16 framed cases/key; original eight-settings wording omitted framing, no additional choice introduced.',
        'decoder_rules_per_key': 8, 'frames_per_rule': 2, 'framed_cases_per_key': 16,
        'all_valid_not_SIGNAL': 'After first observed card, all nonrepeated cards necessarily have permitted ranks. Initial hold matches alone may be UNKNOWN. This inventory makes validity common by construction.',
        'diagnostic_only': {'probe': PROBES, 'formula': '(8*whole-word hits + overlapping listed bigram hits)/all events per original message; arithmetic mean over9 messages per language, then max English/Finnish.',
                            'tokenization': '[A-ZÅÄÖ]+ after selector-only uppercase. No bigram crosses punctuation, digits or UNKNOWN. Original case/punctuation/UNKNOWN preserved.',
                            'tie_break': 'Higher joint probe, then earlier pinned keyword index, then earlier declared setting index.',
                            'global_full_transcripts': TOP_TRANSCRIPTS, 'starter_selection': STARTER_TRANSCRIPTS},
        'success': 'Substantive readable English/Finnish under one shared rule across messages and exact reencryption. Chance fragments, validity and probe rankings are insufficient.',
        'not_source_authored': 'Printable82 inventory and rank convention are explicit supplied adaptations, not a developer-authored Eye instruction.',
        'scope': 'One independent supplied key per family/key row; no fitted keys, corpus inputs, private input, language optimizer, p-value or random null.',
        'known_key_fixtures': 'Implementation sanity only, not unknown-key solver recovery or fresh recovery gate.',
    }
    generated = OUT / 'generated'
    generated.mkdir(parents=True, exist_ok=True)
    (generated / 'KEYS.json').write_bytes(raw_keys)
    inputs = {'tier': 1, 'screen': 'printable82_keyword_fixed_insertion',
              'owned_paths': [str(Path(__file__).resolve()), str(OUT.resolve())],
              'exact_allowlist': [str(ROOT / name) for name in ROOT_INPUTS] + [str(TEMPLATE), str(KEY_PATH)],
              'files': [receipt(ROOT / name) for name in ROOT_INPUTS] + [receipt(TEMPLATE), receipt(Path(__file__))],
              'keyword_packet': {'path': str(KEY_PATH), 'bytes': KEY_BYTES, 'sha256': KEY_SHA,
                                 'unique_normalized_keys': len(records),
                                 'source_metadata_only': {k: v for k, v in keyword_packet.items() if k != 'keys'},
                                 'unchanged_copy': str(generated / 'KEYS.json')},
              'guarded_template_definitions': helper_hashes, 'protocol': protocol, 'fixtures': checks,
              'duplicate_preflight': 'Ledger prior literal fixed-insertion deck used30 spread ranks. Existing historical insertion nodes concern open family/known-plaintext/calibration, not this fixed complete printable82 supplied keyword menu. No family novelty or exclusion claim.',
              'limits': 'All nine public messages already known; no blinding/holdout. No prior result files accessed or modified. No extra sources, corpora, game assets/code execution, source download, recursive results/scratch/raw search, private fixture, reviewer or root write.'}
    write_json(OUT / 'INPUTS.json', inputs)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text(encoding='utf-8-sig'))
    verify_messages(packet)
    messages = list(packet['messages'].items())
    framed = {frame: [(name, message['values'][0 if frame == 'full' else 16:]) for name, message in messages]
              for frame in ('full', 'body16')}
    menu = settings()
    cases_total = 0; events_total = 0; invalid_total = 0; all_valid_messages_total = 0; all_nine_total = 0
    reserved_initial = Counter()
    key_summaries = []
    heap = []; starter_selected = {}
    case_counts = generated / 'case_counts.jsonl.gz'
    with case_counts.open('xb') as outer:
        with gzip.GzipFile(filename='', mode='wb', fileobj=outer, mtime=0) as compressed:
            for key_index, record in enumerate(records):
                keyword = record['normalized']
                decks = {mode: initial_deck(keyword, mode) for mode in ('numericmix', 'columnar')}
                orders = {mode: plaintext_order(keyword, mode) for mode in ('canonical', 'keywordmixed')}
                key_all_valid, key_all_nine, key_invalid, key_events = 0, 0, 0, 0
                best = None
                for setting_index, setting in enumerate(menu):
                    results = []
                    for name, cards in framed[setting['frame']]:
                        result = decrypt(cards, decks[setting['deck']], orders[setting['order']], setting['depth'])
                        result['message'] = name
                        result['probe'] = probe(result['plaintext'])
                        if result['invalid_events']:
                            assert result['invalid_events'] == 1 and result['invalid_positions_and_ranks'][0]['index'] == 0
                            reserved_initial[setting['frame']] += 1
                        results.append(result)
                    joint_by_language = {language: sum(r['probe'][language]['diagnostic'] for r in results) / 9
                                         for language in PROBES}
                    joint = max(joint_by_language.values())
                    all_valid = sum(r['all_valid'] for r in results)
                    all_nine = all_valid == 9
                    events = sum(r['events'] for r in results)
                    invalid = sum(r['invalid_events'] for r in results)
                    assert all(r['exact_reencryption'] for r in results if r['all_valid'])
                    cases_total += 1; events_total += events; invalid_total += invalid
                    all_valid_messages_total += all_valid; all_nine_total += all_nine
                    key_all_valid += all_valid; key_all_nine += all_nine; key_invalid += invalid; key_events += events
                    compact = {'key_id': record['id'], 'setting': setting,
                               'joint_probe_diagnostic_only': joint_by_language, 'events': events, 'UNKNOWN': invalid,
                               'all_valid_messages': all_valid, 'all_nine_valid': all_nine,
                               'messages': [{k: v for k, v in r.items() if k != 'plaintext'} for r in results]}
                    compressed.write((json.dumps(compact, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                    candidate = {'key_id': record['id'], 'literal': record['literal'], 'normalized': keyword,
                                 'setting': setting, 'joint_probe_diagnostic_only': joint_by_language,
                                 'all_valid_messages': all_valid, 'all_nine_valid': all_nine, 'messages': results}
                    rank = (joint, -key_index, -setting_index)
                    if len(heap) < TOP_TRANSCRIPTS:
                        heapq.heappush(heap, (rank, candidate))
                    elif rank > heap[0][0]:
                        heapq.heapreplace(heap, (rank, candidate))
                    if key_index < 8:
                        if best is None or rank > best[0]:
                            best = (rank, candidate)
                        if setting == {'deck': 'numericmix', 'order': 'canonical', 'depth': 0, 'frame': 'full'}:
                            starter_selected[(record['id'], setting_name(setting))] = (candidate, ['starter_fixed_rule'])
                if key_index < 8:
                    identifier = (record['id'], setting_name(best[1]['setting']))
                    if identifier in starter_selected:
                        starter_selected[identifier][1].append('starter_best_joint_probe')
                    else:
                        starter_selected[identifier] = (best[1], ['starter_best_joint_probe'])
                key_summaries.append({'id': record['id'], 'literal': record['literal'], 'framed_cases': 16,
                                      'all_valid_message_frames': key_all_valid, 'all_nine_valid_cases': key_all_nine,
                                      'UNKNOWN': key_invalid, 'events': key_events})
                if (key_index + 1) % 200 == 0:
                    print(json.dumps({'keys_done': key_index + 1, 'framed_cases': cases_total,
                                      'all_nine_valid_cases_not_SIGNAL': all_nine_total}, ensure_ascii=True), flush=True)
    selected = {}
    for rank, candidate in sorted(heap, key=lambda row: row[0], reverse=True):
        identifier = (candidate['key_id'], setting_name(candidate['setting']))
        selected[identifier] = (candidate, ['top12_global_joint_probe'])
    for identifier, (candidate, reasons) in starter_selected.items():
        if identifier in selected:
            selected[identifier][1].extend(reasons)
        else:
            selected[identifier] = (candidate, reasons)
    cases = [dict(candidate, selected_for=reasons) for candidate, reasons in selected.values()]
    selection = {'global': 'Top12 fixed joint probe across complete key/menu bank.',
                 'starters': STARTER_TRANSCRIPTS, 'bounded_max_cases': 28,
                 'not_success_score': True, 'all_original_messages_in_each_case': 9}
    write_json(generated / 'selected_transcripts.json', {'selection': selection, 'cases': cases})
    with (generated / 'selected_transcripts.txt').open('x', encoding='utf-8', newline='\n') as handle:
        for candidate in cases:
            handle.write(candidate['key_id'] + ' ' + json.dumps(candidate['literal'], ensure_ascii=False) + ' ' + setting_name(candidate['setting']) + '\n')
            handle.write('Selected: ' + ', '.join(candidate['selected_for']) + '; diagnostic only ' + json.dumps(candidate['joint_probe_diagnostic_only']) + '\n')
            for decoded in candidate['messages']:
                handle.write(decoded['message'] + ' [UNKNOWN=' + str(decoded['invalid_events']) + ']: ' + decoded['plaintext'] + '\n')
            handle.write('\n')
    rows_path = OUT / 'KEY_TRIAL_ROWS.md'
    with rows_path.open('x', encoding='utf-8', newline='\n') as handle:
        handle.write('# Literal printable82 fixed-insertion keyword trial rows\n\n')
        handle.write('Status: UNCLEAR. Manual inspection pending. Validity is expected by construction and is not SIGNAL. One supplied key per row; 8 decoder rules in2frames=16 framed cases; full/body16 forward shared resets. Source aliases/provenance remain pinned in generated/KEYS.json.\n\n')
        handle.write('| Family / key ID | Literal keyword | Independent keys | Decoder rules / frames / cases | All-valid message frames | All-nine valid cases (not SIGNAL) | UNKNOWN / events | Full inspected cases | Status |\n')
        handle.write('| --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |\n')
        for summary in key_summaries:
            handle.write('| printable82 fixed-insertion / ' + summary['id'] + ' | ' + markdown_literal(summary['literal']) +
                         ' | 1 | 8 / 2 / 16 | ' + str(summary['all_valid_message_frames']) + ' | ' + str(summary['all_nine_valid_cases']) +
                         ' | ' + str(summary['UNKNOWN']) + ' / ' + str(summary['events']) + ' | 0 | UNCLEAR: computed, not selected for full inspection |\n')
    regen = 'python scripts/tier1_printable_keyword_deck.py'
    manifest = []
    for name in ('KEYS.json', 'case_counts.jsonl.gz', 'selected_transcripts.json', 'selected_transcripts.txt'):
        path = generated / name
        raw = path.read_bytes()
        manifest.append({'path': str(path), 'bytes': len(raw), 'sha256': sha(raw), 'regenerate': regen})
    result = {'tier': 1, 'screen': 'printable82_keyword_fixed_insertion', 'status': 'UNCLEAR',
              'manual_inspection': {'status': 'pending', 'cases': len(cases), 'message_transcripts': 9 * len(cases),
                                    'selection': selection},
              'unique_normalized_literal_keys': len(records), 'independent_keys_per_row': 1,
              'decoder_rules_per_key': 8, 'frames_per_rule': 2, 'framed_cases_per_key': 16,
              'total_framed_cases': cases_total, 'message_frame_executions': 9 * cases_total,
              'events': events_total, 'UNKNOWN_events': invalid_total,
              'UNKNOWN_fraction': invalid_total / events_total,
              'all_valid_message_frames_NOT_SIGNAL': all_valid_messages_total,
              'all_nine_valid_cases_NOT_SIGNAL': all_nine_total,
              'reserved_initial_unknowns_by_frame': dict(reserved_initial),
              'all_valid_reencryption_checked': True,
              'body16_resets_without_header_warmup': True,
              'fixture_receipt': checks, 'nulls': 0, 'p_value': None,
              'probe_only_for_bounded_transcript_selection': True,
              'runtime_seconds': time.monotonic() - started,
              'regenerate': {'command': regen, 'cwd': str(WORK), 'dependencies': 'Python3 standard library only',
                             'inspection_finalization': 'After bounded transcript inspection, python scripts/tier1_printable_keyword_deck.py --finalize-no-readable',
                             'preservation': 'Initial run refuses existing receipts; regenerate in a fresh owned output location/clean isolated copy, preserving historical artifacts.'},
              'generated_manifest': manifest,
              'limits': 'Exact fixed complete-inventory endpoint-insertion supplied-key menu only. Printed outputs are not an authored hint. All-valid results and isolated chance words do not constitute readable decryption. No p-value, null, independent review, unknown-key recovery or family exclusion.'}
    assert cases_total == 1176 * 16 and len(cases) <= 28
    assert events_total == 1176 * 8 * sum(len(message['values']) + len(message['values'][16:]) for name, message in messages)
    assert sum(s['UNKNOWN'] for s in key_summaries) == invalid_total
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('status', 'total_framed_cases', 'message_frame_executions', 'events',
                                            'UNKNOWN_events', 'all_valid_message_frames_NOT_SIGNAL',
                                            'all_nine_valid_cases_NOT_SIGNAL', 'runtime_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
