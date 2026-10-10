"""Direct source-keyword fixed-insertion deck trials; no fitted keys or score.

Run with --keys EXACT_ROOT_FORWARDED_PATH --keys-sha256 EXACT_FORWARDED_HASH.
One literal keyword determines both initial deck and optional plaintext order.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import unicodedata
import time

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_keyword_deck_20261010'
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ'
DISTANCES = tuple(1 + 81 * j // 29 for j in range(30))
DISTANCE_TO_POSITION = {distance: j + 1 for j, distance in enumerate(DISTANCES)}
ROOT_INPUTS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'notes/SOURCES.md',
               'notes/LORE_CLUES.md', 'data/research-map.json', 'data/derived/messages.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def normalized_keyword(literal):
    keyword = ' '.join(unicodedata.normalize('NFC', unicodedata.normalize('NFC', literal).upper()).split())
    assert keyword
    return keyword


def initial_deck(keyword, construction):
    if construction == 'numericmix':
        seed = list(dict.fromkeys(ord(char) % 83 for char in keyword))
        deck = seed + [card for card in range(83) if card not in seed]
    elif construction == 'columnar':
        deck = sorted(range(83), key=lambda index: (keyword[index % len(keyword)], index))
    else:
        raise ValueError(construction)
    assert sorted(deck) == list(range(83))
    return deck


def plaintext_order(keyword, mode):
    if mode == 'alphabetic':
        order = ALPHABET
    elif mode == 'keywordmixed':
        seed = ''.join(dict.fromkeys(c for c in keyword if c in ALPHABET))
        order = seed + ''.join(c for c in ALPHABET if c not in seed)
    else:
        raise ValueError(mode)
    assert len(order) == 30 and set(order) == set(ALPHABET)
    return order


def permitted_rank(position, depth):
    assert 1 <= position <= 30 and depth in (0, 82)
    distance = DISTANCES[position - 1]
    return distance if depth == 0 else 82 - distance


def encrypt(text, deck, order, depth):
    current = deck[:]
    out = []
    for char in text:
        assert char in order
        rank = permitted_rank(order.index(char) + 1, depth)
        card = current.pop(rank)
        out.append(card)
        current.insert(depth, card)
    return out


def decrypt(cards, deck, order, depth):
    current = deck[:]
    decoded, ranks, invalid = [], [], []
    runs, run_start, run_chars = [], None, []
    for index, card in enumerate(cards):
        assert 0 <= card < 83
        rank = current.index(card)
        position = DISTANCE_TO_POSITION.get(rank if depth == 0 else 82 - rank)
        valid = position is not None
        char = order[position - 1] if valid else None
        decoded.append(char); ranks.append(rank)
        if valid:
            if run_start is None:
                run_start = index
            run_chars.append(char)
        else:
            invalid.append({'index': index, 'card': card, 'observed_rank': rank})
            if run_start is not None:
                runs.append({'start': run_start, 'length': len(run_chars), 'text': ''.join(run_chars)})
            run_start, run_chars = None, []
        selected = current.pop(rank)
        assert selected == card
        current.insert(depth, selected)  # Invalid events update exactly as valid ones.
    if run_start is not None:
        runs.append({'start': run_start, 'length': len(run_chars), 'text': ''.join(run_chars)})
    all_valid = bool(cards) and not invalid
    text = ''.join(decoded) if all_valid else None
    reencryption = encrypt(text, deck, order, depth) == cards if all_valid else None
    if all_valid:
        assert reencryption
    return {'plaintext_with_UNKNOWN': ''.join(c if c is not None else '\uFFFD' for c in decoded),
            'plaintext_complete': text, 'events': len(cards), 'valid_events': len(cards) - len(invalid),
            'invalid_events': len(invalid), 'invalid_positions_and_ranks': invalid, 'observed_ranks': ranks,
            'all_valid': all_valid, 'exact_reencryption': reencryption,
            'longest_valid_runs': sorted(runs, key=lambda run: (-run['length'], run['start']))[:3],
            'longest_valid_run_length': max((r['length'] for r in runs), default=0)}


def settings():
    return [{'deck': deck, 'rank_order': order, 'depth': depth, 'frame': frame}
            for deck in ('numericmix', 'columnar') for order in ('alphabetic', 'keywordmixed')
            for depth in (0, 82) for frame in ('full', 'body16')]


def setting_name(setting):
    return '.'.join(str(setting[k]) for k in ('deck', 'rank_order', 'depth', 'frame'))


def fixtures():
    assert len(ALPHABET) == len(set(ALPHABET)) == 30
    assert normalized_keyword('kolmisilma\u0308') == 'KOLMISILMÄ'
    assert normalized_keyword('  noita \n ja\t noita  ') == 'NOITA JA NOITA'
    assert len(DISTANCES) == len(set(DISTANCES)) == 30 and DISTANCES[0] == 1 and DISTANCES[-1] == 82
    assert initial_deck('AB', 'numericmix')[:2] == [65, 66]
    assert initial_deck('AB', 'columnar') == list(range(0, 83, 2)) + list(range(1, 83, 2))
    assert plaintext_order('NOITA', 'keywordmixed').startswith('NOITA')
    texts = ['THE EYES REVEAL THE WORLD', 'NOITA JA KOLMISILMÄ', 'ÄÄ ÖÖ ÅÅ AAA', 'THE EYES RETURN', 'THE EYES REVEAL THE WORLD']
    cases, full_span_cases = 0, 0
    for literal in ('NOITA', 'KOLMISILMÄ', 'SAMP0'):
        keyword = normalized_keyword(literal)
        for deck_mode in ('numericmix', 'columnar'):
            deck = initial_deck(keyword, deck_mode)
            for order_mode in ('alphabetic', 'keywordmixed'):
                order = plaintext_order(keyword, order_mode)
                for depth in (0, 82):
                    outputs = [encrypt(text, deck, order, depth) for text in texts]
                    for text, cards in zip(texts, outputs):
                        result = decrypt(cards, deck, order, depth)
                        assert result['plaintext_complete'] == text and result['exact_reencryption']
                        assert all(a != b for a, b in zip(cards, cards[1:]))
                        assert all(rank != depth for rank in result['observed_ranks'])
                        cases += 1
                    assert outputs[0] == outputs[4] and outputs[0][:9] == outputs[3][:9]
                    spanning = encrypt(order[-1] * 83, deck, order, depth)
                    assert sorted(spanning) == list(range(83)) and all(a != b for a, b in zip(spanning, spanning[1:]))
                    assert decrypt(spanning, deck, order, depth)['plaintext_complete'] == order[-1] * 83
                    full_span_cases += 1
    deck = list(range(83))
    unknown = decrypt([0, 2, 0], deck, ALPHABET, 0)
    assert unknown['invalid_events'] == 2 and unknown['observed_ranks'] == [0, 2, 1]
    assert unknown['plaintext_with_UNKNOWN'] == '\uFFFD\uFFFDA' and unknown['exact_reencryption'] is None
    assert unknown['longest_valid_runs'] == [{'start': 2, 'length': 1, 'text': 'A'}]
    assert decrypt([], deck, ALPHABET, 0)['all_valid'] is False
    assert decrypt([82], deck, ALPHABET, 82)['invalid_events'] == 1
    assert decrypt([81, 81], deck, ALPHABET, 82)['observed_ranks'] == [81, 82]
    assert decrypt([81, 81], deck, ALPHABET, 82)['invalid_events'] == 1
    assert len(settings()) == 16 and len({setting_name(s) for s in settings()}) == 16
    return {'planted_literal_keyword_roundtrips': cases, 'known_keys_only_not_unknown_solver_recovery': True,
            'far_endpoint_distance82_reaches_all83_cards_roundtrips': full_span_cases,
            'spread_rank_palette_30_distinct_nonhold_distances': list(DISTANCES),
            'shared_prefix_and_per_message_reset': True, 'no_adjacent_ciphercard_repeats_when_hold_rank_excluded': True,
            'keyword_constructions_bijections': True, 'invalid_in_place_still_updates_deck': True,
            'both_endpoint_ranks_and_empty_cases': True, 'longest_runs_diagnostic_only': True,
            'settings_per_independent_literal_key': 16, 'performed_before_Eye_values': True}


def verify_messages(packet):
    assert len(packet['messages']) == 9
    for name, message in packet['messages'].items():
        assert len(message['values']) >= 16
        assert all(0 <= card < 83 for card in message['values'])
        assert len(message['values']) == len(message['trigrams'])
        for j, (card, trigram) in enumerate(zip(message['values'], message['trigrams'])):
            assert trigram['value'] == card and trigram['index'] == j
        assert all(a != b for a, b in zip(message['values'], message['values'][1:]))


def markdown_literal(text):
    return json.dumps(text, ensure_ascii=False).replace('|', '&#124;').replace('\n', '\\n')


def compact_decryption(decoded):
    result = {k: v for k, v in decoded.items() if k not in ('invalid_positions_and_ranks', 'observed_ranks')}
    result['invalid_rank_counts'] = dict(sorted(Counter(e['observed_rank'] for e in decoded['invalid_positions_and_ranks']).items()))
    assert sum(result['invalid_rank_counts'].values()) == result['invalid_events']
    assert result['plaintext_with_UNKNOWN'].count('\uFFFD') == result['invalid_events']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keys', type=Path, required=True)
    parser.add_argument('--keys-sha256', required=True)
    args = parser.parse_args()
    assert len(args.keys_sha256) == 64
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md')), 'Preserve existing receipts'
    started = time.monotonic()
    checks = fixtures()
    raw = args.keys.read_bytes()
    assert sha(raw) == args.keys_sha256, 'Forwarded keyword packet changed; do not evaluate'
    keyword_packet = json.loads(raw.decode('utf-8-sig'))
    assert keyword_packet['schema'] == 'Eye_keyword_packet_v1'
    records = keyword_packet['keys']
    assert len(records) == 1176 and len({record['normalized'] for record in records}) == len(records)
    for record in records:
        assert isinstance(record['literal'], str) and normalized_keyword(record['literal']) == record['normalized']
        assert sha(record['normalized'].encode('utf-8')) == record['normalization_sha256']
        assert [ord(c) for c in record['normalized']] == record['Unicode_ordinals']
        assert [ord(c) % 83 for c in record['normalized']] == record['ordinal_mod83']
    protocol = {
        'family': 'Fixed-insertion83-card deck, one source keyword, shared initial deck/rank order, reset per original message.',
        'normalization': 'Exact pinned packet: NFC uppercase NFC, collapse whitespace to one SPACE. No transliteration/punctuation/underscore/digit removal.',
        'deck_numericmix': 'Deduplicate ord(character)%83 in keyword order, then unused0..82 ascending.',
        'deck_columnar': 'Sort card indices0..82 by (repeated normalized keyword character at index%keywordlength,index).',
        'alphabetic_rank_order': ALPHABET,
        'keywordmixed_rank_order': 'Deduplicate normalized keyword characters present in alphabet30, then remaining alphabet30 in literal order. Same keyword, no second key.',
        'selectable_positions': 'Letter indexj=0..29 has fixed distance=1+floor(81*j/29), spanning1..82. Depth0 rank=distance; depth82 rank=82-distance. Zero-based83-card ranks.',
        'distance_palette': list(DISTANCES),
        'preflight_correction': 'Before any Eye trial, root replaced the impossible consecutive1..30 endpoint slice (only31 cards reachable) with this fixed uniform spread. Original slice is not a completed screen; no Eye decryption ran under it.',
        'palette_scope': 'Uniformly spread nonhold register is an explicit unverified adaptation, not an authored Noita clue. Far distance82 cycles through all83 cards; all selected ranks exclude insertiondepth and forbid immediate cipher repeats.',
        'transition': 'Read observedcard, locate currentrank, decode only permittedrank, remove that card and insert atdepth0or82. All invalid/UNKNOWN events still update in place.',
        'frames': ['full canonical numerical labels', 'canonical numerical labels after first16 labels'],
        'directions': 'Forward only. Each original message resets same initial deck and rank order; no header warm-up on body16.',
        'settings_per_literal_key': 16, 'independent_keys': 1,
        'success': 'Substantive English/Finnish under one identical family/literal-key/settings rule across all nine messages, all events valid, exact inverse reencryption. Validity alone/chance words are insufficient.',
        'decision': 'NOTHING if no complete nine-message settings; otherwise UNCLEAR pending direct plaintext inspection, SIGNAL only substantive consistent passages and exact reencryption.',
        'longest_runs': 'Diagnostic only; never concatenate across UNKNOWN, alter maps, omit invalids or infer text from isolated runs.',
        'nulls': '0, per explicit direct keyword-decryption scope; no structure/language-score/p-value claim.',
        'known_synthetic_keys': 'Implementation sanity only, not fresh unknown-key solver recovery or planted-key recovery gate.'}
    inputs = {'tier': 1, 'screen': 'keyword_fixed_insertion',
              'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'KEY_TRIAL_ROWS.md'), str(OUT / 'generated')],
              'exact_root_input_allowlist': {name: receipt(ROOT / name) for name in ROOT_INPUTS},
              'keyword_packet': {'path': str(args.keys.resolve()), 'bytes': len(raw), 'sha256': sha(raw), 'root_forwarded_expected_sha256': args.keys_sha256},
              'keyword_packet_metadata': {k: v for k, v in keyword_packet.items() if k not in ('keys', 'regenerate')},
              'keyword_records_provenance': 'All records/aliases/origins retained unchanged in ignored generated/KEYS.json, exact packet hash/size pinned above.',
              'protocol': protocol, 'implementation_fixtures': checks,
              'duplicate_scope': 'Open fixed-depth-insertion family already in research map; new deterministic source-keyword initial decks/rank keys only. A75 interprets labels as MTF ranks, unlike observed card labels located in a changing keyed deck. No palette/annealing/known-plaintext solver tuning.',
              'A87_status': 'Stopped entirely by user steering; p=.010 exploratory across many earlier screens, no Tier2 work.',
              'source_script': receipt(Path(__file__)), 'dependencies': 'Python standard library, no imported repository/game/source execution.',
              'regenerate': f'python scripts/tier1_keyword_deck.py --keys "{args.keys.resolve()}" --keys-sha256 {args.keys_sha256} (fresh owned output directory)'}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', inputs)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_messages(packet)
    generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    (generated / 'KEYS.json').write_bytes(raw)
    rows, candidates, settings_total, total_events, invalids = [], [], 0, 0, 0
    with (generated / 'decryptions.jsonl.gz').open('xb') as raw_handle:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw_handle, mtime=0) as handle:
            for key_index, record in enumerate(records):
                literal = record['literal']; keyword = record['normalized']
                allvalid, nine, longest = 0, 0, 0
                for setting in settings():
                    deck = initial_deck(keyword, setting['deck']); order = plaintext_order(keyword, setting['rank_order'])
                    decoded = {}
                    for name, message in packet['messages'].items():
                        cards = message['values'][16:] if setting['frame'] == 'body16' else message['values']
                        full_decoding = decrypt(cards, deck, order, setting['depth'])
                        total_events += full_decoding['events']; invalids += full_decoding['invalid_events']
                        decoded[name] = compact_decryption(full_decoding)
                    complete = all(message['all_valid'] and message['exact_reencryption'] for message in decoded.values())
                    trial = {'key_id': record['id'], 'literal_key': literal, 'normalized_key': keyword,
                             'setting': setting, 'initial_deck': deck, 'plaintext_rank_order': order, 'messages': decoded,
                             'all_valid_messages': sum(d['all_valid'] for d in decoded.values()), 'nine_message_candidate': complete}
                    if complete:
                        candidates.append({'literal_key': literal, 'setting': setting, 'plaintexts': {name: d['plaintext_complete'] for name, d in decoded.items()}, 'exact_reencryption': True})
                        print(json.dumps({'complete_candidate_requires_language_inspection': record['id'], 'setting': setting,
                                          'plaintext_previews': {name: d['plaintext_complete'][:180] for name, d in decoded.items()}}, ensure_ascii=True), flush=True)
                    handle.write((json.dumps(trial, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                    settings_total += 1; allvalid += trial['all_valid_messages']; nine += complete
                    longest = max(longest, max(d['longest_valid_run_length'] for d in decoded.values()))
                rows.append({'family': 'fixed-insertion keyword deck', 'key_id': record['id'], 'literal_key': literal, 'independent_keys': 1,
                             'settings': 16, 'all_valid_messages': allvalid, 'nine_message_candidates': nine,
                             'longest_valid_run': longest, 'status': 'UNCLEAR' if nine else 'NOTHING'})
                if (key_index + 1) % 100 == 0:
                    print(json.dumps({'completed_keys': key_index + 1, 'total': len(records), 'elapsed_seconds': time.monotonic() - started}), flush=True)
    if candidates:
        write_json(generated / 'nine_message_candidates.json', candidates)
    markdown = ['# Direct keyword fixed-insertion deck trials', '',
                'One independent literal source keyword per row.16 fixed settings per key; all-valid messages counts message/settings executions out of144. Complete candidates require all nine under one setting and exact reencryption. Longest runs are diagnostic only. No p-value or null/structure screen.', '',
                '| Family | Literal KEY | Independent keys | Settings | All-valid messages | Nine-message candidates | Longest valid run | Tier1 |',
                '|---|---|---:|---:|---:|---:|---:|---|']
    markdown.extend('| ' + ' | '.join(str(row[k]) if k != 'literal_key' else markdown_literal(row[k]) for k in
                    ('family', 'literal_key', 'independent_keys', 'settings', 'all_valid_messages', 'nine_message_candidates', 'longest_valid_run', 'status')) + ' |' for row in rows)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text('\n'.join(markdown) + '\n', encoding='utf-8', newline='\n')
    manifest = [{'path': str(path.relative_to(OUT)), 'bytes': path.stat().st_size, 'sha256': sha(path.read_bytes())}
                for path in sorted(generated.iterdir()) if path.is_file()]
    result = {'tier': 1, 'screen': 'keyword_fixed_insertion', 'result': 'UNCLEAR' if candidates else 'NOTHING',
              'literal_keys': len(records), 'independent_keys_per_trial': 1, 'settings_per_key': 16, 'settings_total': settings_total,
              'message_setting_executions': settings_total * 9, 'all_valid_message_executions': sum(row['all_valid_messages'] for row in rows),
              'nine_message_candidates': len(candidates), 'events': total_events, 'invalid_events': invalids,
              'longest_valid_run': max((row['longest_valid_run'] for row in rows), default=0), 'key_rows_count': len(rows),
              'literal_KEY_row_file': 'KEY_TRIAL_ROWS.md', 'first8_user_starter_rows': rows[:8],
              'status_counts': dict(Counter(row['status'] for row in rows)),
              'bulk_format': 'gzip deterministic-mtime JSONLines, one record per key/settings case; UNKNOWN at every invalid event plus per-message invalidrank counts. Exact packet copied unchanged; no output fitting.',
              'protocol': protocol, 'implementation_fixtures': checks, 'keyword_packet': inputs['keyword_packet'],
              'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()),
              'key_rows_sha256': sha((OUT / 'KEY_TRIAL_ROWS.md').read_bytes()), 'source_script': inputs['source_script'],
              'generated_manifest': manifest, 'generated_total_bytes': sum(m['bytes'] for m in manifest),
              'limitations': ['Fixed literal constructions only, not the open fixed-insertion family or an unknown-key solver exclusion.',
                              'Source/lore provenance is key candidacy, not an authored Eye instruction or plaintext claim.',
                              'Invalid events cannot be repaired/dropped; longest valid runs and chance words are diagnostic only.',
                              'All-nine previously exposed; no hidden holdout, recovery gate, Tier2 freeze/review/map work.'],
              'dependencies': inputs['dependencies'], 'regenerate': inputs['regenerate'], 'elapsed_seconds': time.monotonic() - started}
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('result', 'literal_keys', 'settings_total', 'all_valid_message_executions', 'nine_message_candidates', 'events', 'invalid_events', 'longest_valid_run')}, ensure_ascii=True))


if __name__ == '__main__':
    main()
