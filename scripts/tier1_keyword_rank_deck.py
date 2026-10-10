"""Fixed keyword/progressive selectable-rank masks on an endpoint insertion deck.

One literal key; complete printable82 inventory; bounded manual language
inspection selected by the unchanged printable-deck diagnostic, never a p-value.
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
OUT = WORK / 'results/tier1_keyword_rank_deck_20261010'
KEY_PATH = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
KEY_BYTES = 765762
DECK_TEMPLATE = WORK / 'scripts/tier1_keyword_deck.py'
PRINTABLE_TEMPLATE = WORK / 'scripts/tier1_printable_keyword_deck.py'
ROOT_INPUTS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
               'data/research-map.json', 'data/derived/messages.json')
INVENTORY = ' ' + string.ascii_uppercase + string.ascii_lowercase + string.digits + 'ÅÄÖåäö' + '.,:;!?\'-"()/='
CANONICAL = ''.join(sorted(INVENTORY))
UNKNOWN = '\uFFFD'
TOP_TRANSCRIPTS = 12
STARTER_FIXED = {'deck': 'numericmix', 'order': 'canonical', 'depth': 0, 'frame': 'full', 'progressive': 0}


def load_guarded_helpers():
    definitions = {}
    deck_source = DECK_TEMPLATE.read_text(encoding='utf-8-sig')
    printable_source = PRINTABLE_TEMPLATE.read_text(encoding='utf-8-sig')
    printable_tree = ast.parse(printable_source)
    probes_assignment = next(node for node in printable_tree.body if isinstance(node, ast.Assign)
                             and any(isinstance(target, ast.Name) and target.id == 'PROBES' for target in node.targets))
    probes = ast.literal_eval(probes_assignment.value)
    namespace = {'unicodedata': unicodedata, 'hashlib': hashlib, 'json': json,
                 'Counter': Counter, 'CANONICAL': CANONICAL, 'PROBES': probes,
                 'WORD_RE': re.compile(r'[A-ZÅÄÖ]+')}
    selected = []
    for source, path, names in (
            (deck_source, DECK_TEMPLATE, ('normalized_keyword', 'initial_deck')),
            (printable_source, PRINTABLE_TEMPLATE, ('sha', 'receipt', 'write_json',
                'plaintext_order', 'probe', 'verify_messages', 'markdown_literal'))):
        nodes = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in nodes} == set(names)
        for node in nodes:
            assert not node.decorator_list
            assert not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for child in ast.walk(node))
            definitions[node.name] = {'path': str(path), 'normalized_definition_sha256':
                hashlib.sha256(ast.get_source_segment(source, node).replace('\r\n', '\n').encode('utf-8')).hexdigest()}
        selected.extend(nodes)
    exec(compile(ast.Module(body=selected, type_ignores=[]), 'guarded_allowed_keyword_definitions', 'exec'), namespace)
    helpers = {name: namespace[name] for name in definitions}
    return helpers, definitions, probes


def key_masks(keyword, order):
    positions = {character: index for index, character in enumerate(order)}
    return tuple(positions[character] if character in positions else ord(character) % 82 for character in keyword)


def distance_for(index, masks, progressive, t):
    return 1 + (index + masks[t % len(masks)] + progressive * t) % 82


def encrypt(text, deck, order, depth, masks, progressive, start_t=0):
    current = deck[:]
    positions = {character: index for index, character in enumerate(order)}
    cards = []
    for t, character in enumerate(text, start_t):
        distance = distance_for(positions[character], masks, progressive, t)
        rank = distance if depth == 0 else 82 - distance
        assert rank != depth
        card = current.pop(rank)
        current.insert(depth, card)
        cards.append(card)
    return cards


def decrypt(cards, deck, order, depth, masks, progressive, start_t=0):
    current = deck[:]
    text = []; invalid = []
    for index, card in enumerate(cards):
        t = start_t + index
        rank = current.index(card)
        distance = rank if depth == 0 else 82 - rank
        if distance:
            plaintext_index = (distance - 1 - masks[t % len(masks)] - progressive * t) % 82
            character = order[plaintext_index]
        else:
            character = UNKNOWN
            invalid.append({'index': index, 'card': card, 'observed_rank': rank})
        text.append(character)
        selected = current.pop(rank)
        current.insert(depth, selected)
    plaintext = ''.join(text)
    all_valid = bool(cards) and not invalid
    exact = encrypt(plaintext, deck, order, depth, masks, progressive, start_t) == cards if all_valid else None
    if all_valid:
        assert exact
    assert plaintext.count(UNKNOWN) == len(invalid)
    return {'plaintext': plaintext, 'events': len(cards), 'invalid_events': len(invalid),
            'invalid_positions_and_ranks': invalid, 'all_valid': all_valid,
            'exact_reencryption': exact}


def settings():
    return [{'deck': deck, 'order': order, 'depth': depth, 'frame': frame, 'progressive': progressive}
            for deck, order, depth, frame, progressive in itertools.product(
                ('numericmix', 'columnar'), ('canonical', 'keywordmixed'), (0, 82), ('full', 'body16'), (0, 1))]


def setting_name(setting):
    return '.'.join(str(setting[key]) for key in ('deck', 'order', 'depth', 'frame', 'progressive'))


def fixtures(helpers):
    normalize, initial_deck, plaintext_order = (helpers[name] for name in ('normalized_keyword', 'initial_deck', 'plaintext_order'))
    assert len(INVENTORY) == len(set(INVENTORY)) == 82
    assert normalize('kolmisilma\u0308') == 'KOLMISILMÄ'
    assert key_masks('_', CANONICAL) == (ord('_') % 82,)
    assert key_masks('A', CANONICAL) == (CANONICAL.index('A'),)
    assert key_masks('A_A', CANONICAL) == (CANONICAL.index('A'), ord('_') % 82, CANONICAL.index('A'))
    texts = (INVENTORY, 'The eyes reveal the world! Noita?', 'Noita ja Kolmisilmä. Ää Öö Åå',
             'The eyes return', 'The eyes reveal the world! Noita?')
    roundtrips = resets = spans = isomorphs = permutations = 0
    substitution = [(37 * card + 11) % 83 for card in range(83)]
    assert sorted(substitution) == list(range(83))
    for literal, deck_mode, order_mode, depth, progressive in itertools.product(
            ('NOITA', 'KOLMISILMÄ', 'A_B0'), ('numericmix', 'columnar'),
            ('canonical', 'keywordmixed'), (0, 82), (0, 1)):
        keyword = normalize(literal)
        deck = initial_deck(keyword, deck_mode)
        order = plaintext_order(keyword, order_mode)
        masks = key_masks(keyword, order)
        outputs = [encrypt(text, deck, order, depth, masks, progressive) for text in texts]
        for text, cards in zip(texts, outputs):
            result = decrypt(cards, deck, order, depth, masks, progressive)
            assert result['plaintext'] == text and result['exact_reencryption']
            assert all(a != b for a, b in zip(cards, cards[1:]))
            roundtrips += 1
        assert outputs[1] == outputs[4] and outputs[1][:9] == outputs[3][:9]
        resets += 1
        # At any clock value, plaintext indices form a bijection to all nonhold ranks.
        for t in range(83 + len(keyword)):
            assert sorted(distance_for(index, masks, progressive, t) for index in range(82)) == list(range(1, 83))
            permutations += 1
        # Compensating literal plaintext chooses distance82 at every t: an 83-cycle.
        spanning_text = ''.join(order[(81 - masks[t % len(masks)] - progressive * t) % 82] for t in range(83))
        spanning_cards = encrypt(spanning_text, deck, order, depth, masks, progressive)
        assert sorted(spanning_cards) == list(range(83))
        assert decrypt(spanning_cards, deck, order, depth, masks, progressive)['plaintext'] == spanning_text
        spans += 1
        related_deck = [substitution[card] for card in deck]
        cards = encrypt(texts[1], deck, order, depth, masks, progressive, start_t=7)
        related_cards = encrypt(texts[1], related_deck, order, depth, masks, progressive, start_t=7)
        assert related_cards == [substitution[card] for card in cards]
        assert decrypt(related_cards, related_deck, order, depth, masks, progressive, start_t=7)['plaintext'] == texts[1]
        # Matching keyword and progressive phase is sufficient, and is explicit.
        shift = len(keyword) * (82 if progressive else 1)
        shifted_cards = encrypt(texts[1], deck, order, depth, masks, progressive, start_t=7 + shift)
        assert shifted_cards == cards
        isomorphs += 1
    for depth, hold_card, card in ((0, 0, 1), (82, 82, 81)):
        result = decrypt([hold_card, card, card], list(range(83)), CANONICAL, depth, (13,), 1)
        assert [entry['index'] for entry in result['invalid_positions_and_ranks']] == [0, 2]
        assert all(entry['observed_rank'] == depth for entry in result['invalid_positions_and_ranks'])
    assert not decrypt([], list(range(83)), CANONICAL, 0, (0,), 0)['all_valid']
    assert helpers['probe']('The and of the world')['English']['word_hits'] == 4
    assert helpers['probe']('JA ON EI SE')['Finnish']['word_hits'] == 4
    assert helpers['probe']('T' + UNKNOWN + 'HE')['English']['matched_bigrams'] == {'HE': 1}
    assert len(settings()) == len({setting_name(setting) for setting in settings()}) == 32
    return {'known_keyword_roundtrips': roundtrips, 'shared_reset_prefix_cases': resets,
            'all83_distance82_compensation_cycles': spans, 'common_phase_label_isomorphs': isomorphs,
            'all82_rank_bijections_at_tested_clock_values': permutations,
            'inventory82_distinct': True, 'Unicode_mod82_fallback_keeps_key_characters': True,
            'both_endpoint_hold_unknown_repeat_empty_cases': True, 'unchanged_probe_context_cases': True,
            'before_Eye_access': True, 'known_key_sanity_not_recovery_benchmark': True}


def finalize_inspection():
    path = OUT / 'RESULT.json'
    result = json.loads(path.read_text(encoding='utf-8'))
    assert result['status'] == 'UNCLEAR' and result['manual_inspection']['status'] == 'pending'
    selected = json.loads((OUT / 'generated/selected_transcripts.json').read_text(encoding='utf-8'))
    inspected = Counter(case['key_id'] for case in selected['cases'])
    keys = {case['key_id']: case['literal'] for case in selected['cases']}
    result['status'] = 'NOTHING'
    result['manual_inspection'] = {'status': 'completed_no_substantive_readable_passage',
        'cases': len(selected['cases']), 'message_transcripts': 9 * len(selected['cases']),
        'distinct_inspected_keys': len(inspected),
        'distinct_uninspected_keys': result['unique_normalized_literal_keys'] - len(inspected),
        'literal_keys_with_full_transcript_inspection': [{'id': key, 'literal': keys[key], 'framed_cases_inspected': inspected[key]}
                                                       for key in sorted(inspected)],
        'remaining_keys_readability': 'unexamined',
        'selection': selected['selection'],
        'limits': 'NOTHING describes bounded inspected cases. Other literal-key rows remain UNCLEAR/readability-unexamined; probe values and all-valid frames do not establish language or exclude the family.'}
    result['key_rows_status_counts'] = {'NOTHING_bounded_inspected_cases': len(inspected),
                                       'UNCLEAR_computed_not_selected_for_full_inspection': result['unique_normalized_literal_keys'] - len(inspected)}
    result['potential_readable_candidates'] = 0
    with path.open('w', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2); handle.write('\n')
    rows_path = OUT / 'KEY_TRIAL_ROWS.md'
    rows = rows_path.read_text(encoding='utf-8').splitlines()
    assert sum(line.startswith('| rank-mask insertion / ') for line in rows) == 1176
    finalized = []
    for line in rows:
        if line.startswith('Inspection: pending.'):
            line = 'Inspection: complete for the bounded probe/starter selection. No substantive readable passage; other literal keys remain unexamined. Validity is expected, not SIGNAL.'
        if line.startswith('| rank-mask insertion / '):
            key = line.split(' / ', 1)[1].split(' | ', 1)[0]
            if key in inspected:
                line = line.replace('| 0 | UNCLEAR: computed, not selected for full inspection |', '| ' + str(inspected[key]) + ' | NOTHING: inspected cases only |')
        finalized.append(line)
    with rows_path.open('w', encoding='utf-8', newline='\n') as handle:
        handle.write('\n'.join(finalized) + '\n')
    print(json.dumps({'status': result['status'], 'manual_cases': len(selected['cases']),
                      'message_transcripts': 9 * len(selected['cases']), 'key_rows_status_counts': result['key_rows_status_counts']}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--finalize-no-readable', action='store_true')
    args = parser.parse_args()
    if args.finalize_no_readable:
        finalize_inspection()
        return
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md')), 'Preserve existing receipts'
    started = time.monotonic()
    helpers, definitions, probes = load_guarded_helpers()
    checks = fixtures(helpers)
    sha, receipt, write_json, initial_deck, plaintext_order, probe = (helpers[name] for name in
        ('sha', 'receipt', 'write_json', 'initial_deck', 'plaintext_order', 'probe'))
    print(json.dumps({'fixtures': checks, 'Eye_values_not_accessed_yet': True}, ensure_ascii=True), flush=True)
    raw = KEY_PATH.read_bytes()
    assert len(raw) == KEY_BYTES and sha(raw) == KEY_SHA, 'Authorized root key packet pin changed'
    key_packet = json.loads(raw.decode('utf-8-sig'))
    records = key_packet['keys']
    assert len(records) == len({record['normalized'] for record in records}) == 1176
    for record in records:
        assert helpers['normalized_keyword'](record['literal']) == record['normalized']
        assert sha(record['normalized'].encode('utf-8')) == record['normalization_sha256']
        assert [ord(c) for c in record['normalized']] == record['Unicode_ordinals']
        assert [ord(c) % 83 for c in record['normalized']] == record['ordinal_mod83']
    protocol = {
        'family': 'Experimental repeating keyword mask with optional progressive shift on moving endpoint-insertion83-card deck.',
        'independently_supplied_keys': 1, 'inventory82_canonical_increasing_Unicode': CANONICAL,
        'inventory_keywordmixed': 'Unchanged guarded printable-keyword-deck order: dedup normalized in-inventory key characters, then canonical remainder.',
        'initial_decks': 'Unchanged guarded keyword_deck numericmix/columnar definitions.',
        'mask': 'At t=0-based framed position, keychar=normalized_keyword[t%length]. Mask=index in selected plaintext order if present, otherwise ord(keychar)%82. Retain punctuation, underscores and every key character; no phase fitting.',
        'distance': '1+((plaintext_index + mask[t] + progressive*t)%82); progressive exactly0 or1.',
        'depths': [0, 82], 'read_rank': 'distance at depth0; 82-distance at depth82. All82 nonhold distances permitted.',
        'decode': 'Locate observed card currentrank, compute distance; for nonhold inverseindex=(distance-1-mask[t]-progressive*t)%82. Hold is explicit UNKNOWN; every observed event updates deck and advances t.',
        'update': 'Remove observed card and insert at fixed endpoint, including UNKNOWN events.',
        'frames': ['full canonical card stream', 'body16 canonical card stream'],
        'reset': 'Same initial deck, order, keyword and t=0 per original message/frame. Forward only; body16 has no header warmup.',
        'menu': '2 deck constructions ×2 inventory orders ×2 depths ×2 frames ×2 progressive flags=32 cases/key.',
        'universal_no_adjacent_repeat_proof': 'Previous emitted card is moved to the hold endpoint. Every plaintext choice selects a nonhold rank, so the next emitted card differs regardless of keyword mask/progressive clock.',
        'universal_all83_reach_proof': 'For every t, index+mask+progressive*t mod82 is a bijection onto82 nonhold distances. Choose index=(81-mask-progressive*t)%82 at each t to select distance82 repeatedly; endpoint-to-endpoint move is an83-cycle covering every card.',
        'common_action_isomorph_proof_and_phase_limit': 'Card-label substitution commutes with remove/insert at the same selected rank. Identical future plaintext actions preserve related decks when mask and progressive phase match: same t mod keywordlength and, for progressive1, same t mod82 suffice. Different-phase matching passages are not automatically explained; arbitrary shared passages do not prove related states.',
        'all_valid_not_SIGNAL': 'All nonrepeat events after the first are permitted; only initial hold collisions can be UNKNOWN in these Eye streams.',
        'diagnostic_only': {'unchanged_probe': probes, 'formula': '(8*whole-word hits+overlapping listed bigram hits)/all events per message; mean across9 by language, maxEN/FI.',
            'unchanged_tokenization': '[A-ZÅÄÖ]+ after selector-only uppercase; no context across punctuation/digits/UNKNOWN. Exact original case/punctuation retained.',
            'tie_break': 'Higher joint probe, earlier pinned key index, earlier declared menu index.',
            'full_transcripts': 'Top12 global joint cases, plus best joint case and fixed numericmix/canonical/depth0/full/progressive0 per first8 starter keys; ≤28 distinct cases.'},
        'success': 'Substantive coherent English/Finnish under one identical rule across messages plus exact reencryption. Chance words, high probe or all-valid text are insufficient.',
        'readability_coverage': 'Log which literal keys/cases received full manual inspection; other key rows remain UNCLEAR/readability-unexamined.',
        'not_authored': 'Supplied Vigenere-style rank mask is an experimental adaptation, not a source-authored Noita instruction.',
        'no_null_or_p_value': True, 'no_corpus_training_optimizer_or_key_fitting': True,
    }
    generated = OUT / 'generated'
    generated.mkdir(parents=True, exist_ok=True)
    (generated / 'KEYS.json').write_bytes(raw)
    inputs = {'tier': 1, 'screen': 'keyword_rank_mask_deck',
        'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_allowlist': [str(ROOT / name) for name in ROOT_INPUTS] + [str(DECK_TEMPLATE), str(PRINTABLE_TEMPLATE), str(KEY_PATH)],
        'files': [receipt(ROOT / name) for name in ROOT_INPUTS] + [receipt(DECK_TEMPLATE), receipt(PRINTABLE_TEMPLATE), receipt(Path(__file__))],
        'guarded_function_definitions': definitions,
        'keyword_packet': {'path': str(KEY_PATH), 'bytes': KEY_BYTES, 'sha256': KEY_SHA, 'normalized_keys': 1176,
            'source_metadata_only': {key: value for key, value in key_packet.items() if key != 'keys'},
            'unchanged_owned_copy': str(generated / 'KEYS.json')},
        'fixtures': checks, 'protocol': protocol,
        'duplicate_preflight': 'Prior keyword insertion trial had a fixed letter-rank mapping. Historical period83 node is F83 additive/consecutive≤30 ranks; radix82 packing is rank deletion with byte policies. This new fixed keyword/progressive rank mask updates an insertion deck; no historical family exclusion or novelty claim.',
        'limits': 'No corpus/private fixture, prior generated results, unknown-key fit, extra source, source execution, game code, recursive search, review, root write or prior receipt modification. Public all9 inputs exposed; no blinding/holdout.'}
    write_json(OUT / 'INPUTS.json', inputs)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text(encoding='utf-8-sig'))
    helpers['verify_messages'](packet)
    messages = list(packet['messages'].items())
    framed = {frame: [(name, message['values'][0 if frame == 'full' else 16:]) for name, message in messages]
              for frame in ('full', 'body16')}
    menu = settings(); heap = []; starter_selected = {}; key_summaries = []
    totals = Counter(); reserved_initial = Counter()
    with (generated / 'case_counts.jsonl.gz').open('xb') as outer:
        with gzip.GzipFile(filename='', mode='wb', fileobj=outer, mtime=0) as compressed:
            for key_index, record in enumerate(records):
                keyword = record['normalized']
                decks = {mode: initial_deck(keyword, mode) for mode in ('numericmix', 'columnar')}
                orders = {mode: plaintext_order(keyword, mode) for mode in ('canonical', 'keywordmixed')}
                masks_by_order = {mode: key_masks(keyword, order) for mode, order in orders.items()}
                key_counts = Counter(); best = None
                for setting_index, setting in enumerate(menu):
                    results = []
                    for name, cards in framed[setting['frame']]:
                        result = decrypt(cards, decks[setting['deck']], orders[setting['order']], setting['depth'],
                                         masks_by_order[setting['order']], setting['progressive'])
                        result['message'] = name; result['probe'] = probe(result['plaintext'])
                        if result['invalid_events']:
                            assert result['invalid_events'] == 1 and result['invalid_positions_and_ranks'][0]['index'] == 0
                            reserved_initial[setting['frame']] += 1
                        results.append(result)
                    by_language = {language: sum(result['probe'][language]['diagnostic'] for result in results) / 9 for language in probes}
                    joint = max(by_language.values())
                    counts = {'events': sum(result['events'] for result in results),
                              'UNKNOWN': sum(result['invalid_events'] for result in results),
                              'all_valid_messages': sum(result['all_valid'] for result in results),
                              'all_nine_valid': all(result['all_valid'] for result in results)}
                    totals.update(counts); key_counts.update(counts)
                    totals['cases'] += 1
                    compact = {'key_id': record['id'], 'setting': setting, 'joint_probe_diagnostic_only': by_language,
                        **counts, 'messages': [{key: value for key, value in result.items() if key != 'plaintext'} for result in results]}
                    compressed.write((json.dumps(compact, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                    candidate = {'key_id': record['id'], 'literal': record['literal'], 'normalized': keyword,
                        'setting': setting, 'joint_probe_diagnostic_only': by_language, **counts, 'messages': results}
                    rank = (joint, -key_index, -setting_index)
                    if len(heap) < TOP_TRANSCRIPTS:
                        heapq.heappush(heap, (rank, candidate))
                    elif rank > heap[0][0]:
                        heapq.heapreplace(heap, (rank, candidate))
                    if key_index < 8:
                        if best is None or rank > best[0]:
                            best = (rank, candidate)
                        if setting == STARTER_FIXED:
                            starter_selected[(record['id'], setting_name(setting))] = (candidate, ['starter_fixed_rule'])
                if key_index < 8:
                    identifier = (record['id'], setting_name(best[1]['setting']))
                    if identifier in starter_selected:
                        starter_selected[identifier][1].append('starter_best_joint_probe')
                    else:
                        starter_selected[identifier] = (best[1], ['starter_best_joint_probe'])
                key_summaries.append({'id': record['id'], 'literal': record['literal'], **key_counts})
                if (key_index + 1) % 200 == 0:
                    print(json.dumps({'keys_done': key_index + 1, 'framed_cases': totals['cases'],
                        'all_nine_valid_not_SIGNAL': totals['all_nine_valid']}, ensure_ascii=True), flush=True)
    selected = {}
    for rank, candidate in sorted(heap, key=lambda row: row[0], reverse=True):
        selected[(candidate['key_id'], setting_name(candidate['setting']))] = (candidate, ['top12_global_joint_probe'])
    for identifier, (candidate, reasons) in starter_selected.items():
        if identifier in selected:
            selected[identifier][1].extend(reasons)
        else:
            selected[identifier] = (candidate, reasons)
    cases = [dict(candidate, selected_for=reasons) for candidate, reasons in selected.values()]
    selection = {'global': 'Top12 fixed unchanged joint-probe cases over all keys32setting menu.',
        'starters': 'First8 keys: best joint case plus fixed numericmix/canonical/depth0/full/progressive0.',
        'bounded_max_cases': 28, 'not_success_score': True, 'all_original_messages_each_case': 9}
    write_json(generated / 'selected_transcripts.json', {'selection': selection, 'cases': cases})
    with (generated / 'selected_transcripts.txt').open('x', encoding='utf-8', newline='\n') as handle:
        for case in cases:
            handle.write(case['key_id'] + ' ' + json.dumps(case['literal'], ensure_ascii=False) + ' ' + setting_name(case['setting']) + '\n')
            handle.write('Selected: ' + ', '.join(case['selected_for']) + '; diagnostic only ' + json.dumps(case['joint_probe_diagnostic_only']) + '\n')
            for message in case['messages']:
                handle.write(message['message'] + ' [UNKNOWN=' + str(message['invalid_events']) + ']: ' + message['plaintext'] + '\n')
            handle.write('\n')
    with (OUT / 'KEY_TRIAL_ROWS.md').open('x', encoding='utf-8', newline='\n') as handle:
        handle.write('# Literal keyword/progressive rank-mask insertion-deck trials\n\n')
        handle.write('Inspection: pending. Only bounded fixed-diagnostic/starter cases will receive full language inspection; all-valid text is not SIGNAL. One supplied key per row,32framed cases. Phase condition: matching keyword and progressive phases plus label-related deck states suffice for common-action isomorphs; different-phase matching passages are not automatically explained.\n\n')
        handle.write('| Family / key ID | Literal keyword | Independent keys | Framed cases | All-valid message frames | All-nine valid (not SIGNAL) | UNKNOWN / events | Full inspected cases | Status |\n')
        handle.write('| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- |\n')
        for summary in key_summaries:
            handle.write('| rank-mask insertion / ' + summary['id'] + ' | ' + helpers['markdown_literal'](summary['literal']) +
                ' | 1 | 32 | ' + str(summary['all_valid_messages']) + ' | ' + str(summary['all_nine_valid']) +
                ' | ' + str(summary['UNKNOWN']) + ' / ' + str(summary['events']) + ' | 0 | UNCLEAR: computed, not selected for full inspection |\n')
    command = 'python scripts/tier1_keyword_rank_deck.py'
    manifest = []
    for name in ('KEYS.json', 'case_counts.jsonl.gz', 'selected_transcripts.json', 'selected_transcripts.txt'):
        path = generated / name; raw = path.read_bytes()
        manifest.append({'path': str(path), 'bytes': len(raw), 'sha256': sha(raw), 'regenerate': command,
            'keyword_source': str(KEY_PATH), 'keyword_packet_sha256': KEY_SHA})
    result = {'tier': 1, 'screen': 'keyword_rank_mask_deck', 'status': 'UNCLEAR',
        'unique_normalized_literal_keys': 1176, 'independent_keys_per_row': 1, 'framed_cases_per_key': 32,
        'total_framed_cases': totals['cases'], 'message_frame_executions': totals['cases'] * 9,
        'events': totals['events'], 'UNKNOWN_events': totals['UNKNOWN'], 'UNKNOWN_fraction': totals['UNKNOWN'] / totals['events'],
        'all_valid_message_frames_NOT_SIGNAL': totals['all_valid_messages'], 'all_nine_valid_cases_NOT_SIGNAL': totals['all_nine_valid'],
        'reserved_initial_unknowns_by_frame': dict(reserved_initial), 'all_valid_exact_reencryption_checked': True,
        'manual_inspection': {'status': 'pending', 'cases': len(cases), 'message_transcripts': len(cases) * 9, 'selection': selection},
        'fixtures': checks, 'nulls': 0, 'p_value': None, 'runtime_seconds': time.monotonic() - started,
        'generated_manifest': manifest,
        'regenerate': {'command': command, 'cwd': str(WORK), 'root_keyword_packet': str(KEY_PATH), 'packet_sha256': KEY_SHA,
            'dependencies': 'Python3 standard library and guarded exact allowed helper definitions only.',
            'inspection_finalization': 'After inspecting bounded saved cases, python scripts/tier1_keyword_rank_deck.py --finalize-no-readable',
            'preservation': 'Run refuses existing receipts. Regenerate in a clean isolated owned copy, preserving prior artifacts.'},
        'limits': 'Exact32case supplied-key mask menu only; no fitted key, additional phases, dictionary/corpus, training, language optimizer, p-value, blinded holdout or source-authored instruction. All-valid reencryption is expected, not readability. Uninspected literal-key text remains unexamined.'}
    assert totals['cases'] == 1176 * 32 and len(cases) <= 28
    assert totals['events'] == 1176 * 16 * sum(len(message['values']) + len(message['values'][16:]) for name, message in messages)
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('status', 'total_framed_cases', 'message_frame_executions', 'events',
        'UNKNOWN_events', 'all_valid_message_frames_NOT_SIGNAL', 'all_nine_valid_cases_NOT_SIGNAL', 'runtime_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
