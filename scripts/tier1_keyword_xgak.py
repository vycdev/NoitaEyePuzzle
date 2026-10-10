"""One-key deterministic position-dependent swap/shuffle deck trials.

python scripts/tier1_keyword_xgak.py --keys PINNED_PATH --keys-sha256 PINNED_HASH
No key fitting, language score, hidden input, independent recovery or source claim.
"""
import argparse
import ast
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_keyword_xgak_20261010'
DECK_SOURCE = WORK / 'scripts/tier1_keyword_deck.py'
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ'
RANKS = tuple(1 + 81 * j // 29 for j in range(30))
RANK_TO_LETTER = {rank: j for j, rank in enumerate(RANKS)}
ROOT_INPUTS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'notes/SOURCES.md',
               'data/research-map.json', 'data/derived/messages.json')
PINNED_HASH = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
Q_MODES = ('unicode_sort', 'sha256_sort')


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


def deck_helpers():
    source = DECK_SOURCE.read_text('utf-8-sig')
    tree = ast.parse(source)
    names = ('normalized_keyword', 'initial_deck', 'plaintext_order')
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert sorted(n.name for n in selected) == sorted(names)
    assert all(not n.decorator_list for n in selected)
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for f in selected for n in ast.walk(f))
    literal = next(node.value for node in tree.body if isinstance(node, ast.Assign) and
                   any(isinstance(t, ast.Name) and t.id == 'ALPHABET' for t in node.targets))
    assert ast.literal_eval(literal) == ALPHABET
    namespace = {'ALPHABET': ALPHABET, 'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(DECK_SOURCE), 'exec'), namespace)
    return namespace, {'path': str(DECK_SOURCE.resolve()), 'functions': {
        node.name: sha(ast.get_source_segment(source, node).replace('\r\n', '\n').replace('\r', '\n').encode('utf-8'))
        for node in selected}, 'scope': 'Three pure FunctionDefs only; no module main/imports or completed-results access.'}


def q_bank(keyword, mode):
    encoded = keyword.encode('utf-8')
    tables = []
    for rank in range(83):
        if mode == 'unicode_sort':
            indices = sorted(range(1, 83), key=lambda i: (ord(keyword[(i - 1 + rank) % len(keyword)]), i))
        elif mode == 'sha256_sort':
            prefix = encoded + b'\x00' + str(rank).encode('ascii') + b'\x00'
            indices = sorted(range(1, 83), key=lambda i: (hashlib.sha256(prefix + str(i).encode('ascii')).digest(), i))
        else:
            raise ValueError(mode)
        assert sorted(indices) == list(range(1, 83))
        tables.append(tuple(indices))
    return tuple(tables)


def action_bank(q_tables):
    # Source-specified operation: swap0/r, then new=[swapped0]+[swapped[i] for i in Q_r].
    actions = tuple((rank,) + tuple(0 if i == rank else i for i in q_tables[rank]) for rank in range(83))
    assert all(sorted(action) == list(range(83)) for action in actions)
    return actions


def encrypt(text, initial, order, actions, final_state=False):
    deck = initial[:]
    cards = []
    char_to_rank = {char: RANKS[j] for j, char in enumerate(order)}
    for char in text:
        rank = char_to_rank[char]
        card = deck[rank]
        cards.append(card)
        deck = [deck[i] for i in actions[rank]]
        assert deck[0] == card
    return (cards, deck) if final_state else cards


def decode_positions(cards, initial, actions):
    deck = initial[:]
    positions = []
    invalid_ranks = Counter()
    for card in cards:
        rank = deck.index(card)
        position = RANK_TO_LETTER.get(rank)
        positions.append(position)
        if position is None:
            invalid_ranks[rank] += 1
        deck = [deck[i] for i in actions[rank]]  # Includes literal reservedQ0, no guess/delete.
        assert deck[0] == card
    return positions, dict(sorted(invalid_ranks.items()))


def text_diagnostics(positions, invalid_ranks, order):
    decoded = [order[j] if j is not None else '\uFFFD' for j in positions]
    runs, start, chars = [], None, []
    for index, (j, char) in enumerate(zip(positions, decoded)):
        if j is not None:
            if start is None:
                start = index
            chars.append(char)
        else:
            if start is not None:
                runs.append((len(chars), start, ''.join(chars)))
            start, chars = None, []
    if start is not None:
        runs.append((len(chars), start, ''.join(chars)))
    longest = sorted(runs, key=lambda r: (-r[0], r[1]))[:1]
    invalid = sum(invalid_ranks.values())
    assert invalid == sum(j is None for j in positions)
    complete = bool(positions) and not invalid
    result = {'events': len(positions), 'valid_events': len(positions) - invalid, 'invalid_events': invalid,
              'invalid_rank_counts': invalid_ranks, 'reserved_rank0_events': invalid_ranks.get(0, 0),
              'all_valid': complete, 'exact_reencryption': None,
              'preview_first24_slots': ''.join(decoded[:24]),
              'longest_valid_run_length': max((r[0] for r in runs), default=0),
              'longest_valid_run': [{'start': r[1], 'length': r[0], 'text_first80': r[2][:80], 'text_truncated': len(r[2]) > 80} for r in longest]}
    return result, ''.join(decoded) if complete else None


def fixtures(helpers):
    assert len(RANKS) == len(set(RANKS)) == 30 and RANKS[0] == 1 and RANKS[-1] == 82 and 0 not in RANKS
    assert set(ALPHABET) == set(helpers['plaintext_order']('NOITA', 'keywordmixed'))
    simple = q_bank('AB', 'unicode_sort')
    assert simple[1] == tuple(range(2, 83, 2)) + tuple(range(1, 83, 2))
    actions = action_bank(simple)
    expected = [1] + list(range(2, 83, 2)) + [0] + list(range(3, 83, 2))
    assert [i for i in actions[1]] == expected
    assert encrypt('AB', list(range(83)), ALPHABET, actions) == [1, 6]
    label_substitution = [(5 * card + 7) % 83 for card in range(83)]
    assert sorted(label_substitution) == list(range(83))
    known_roundtrips = ranges = isomorphs = literal_updates = 0
    texts = ['THE EYES REVEAL THE WORLD', 'NOITA JA KOLMISILMÄ', 'ÄÄ ÖÖ ÅÅ AAA', 'THE EYES RETURN', 'THE EYES REVEAL THE WORLD']
    reach_text = ''.join(random.Random(202610100088).choices(ALPHABET, k=2000))
    for literal in ('NOITA', 'KOLMISILMÄ'):
        keyword = helpers['normalized_keyword'](literal)
        for mode in Q_MODES:
            tables = q_bank(keyword, mode); actions = action_bank(tables)
            for rank in range(83):
                before = list(range(83)); swapped = before[:]
                swapped[0], swapped[rank] = swapped[rank], swapped[0]
                literal_after = [swapped[0]] + [swapped[i] for i in tables[rank]]
                assert literal_after == [before[i] for i in actions[rank]]
                assert literal_after[0] == before[rank]
                literal_updates += 1
            for construction in ('numericmix', 'columnar'):
                initial = helpers['initial_deck'](keyword, construction)
                for order_mode in ('alphabetic', 'keywordmixed'):
                    order = helpers['plaintext_order'](keyword, order_mode)
                    outputs = []
                    for text in texts:
                        cards = encrypt(text, initial, order, actions)
                        positions, invalid = decode_positions(cards, initial, actions)
                        diagnostic, decoded = text_diagnostics(positions, invalid, order)
                        assert decoded == text and diagnostic['all_valid']
                        assert encrypt(decoded, initial, order, actions) == cards
                        assert all(a != b for a, b in zip(cards, cards[1:]))
                        outputs.append(cards); known_roundtrips += 1
                    assert outputs[0] == outputs[4] and outputs[0][:9] == outputs[3][:9]
                    reach = encrypt(reach_text, initial, order, actions)
                    assert set(reach) == set(range(83))
                    ranges += 1
                    related = [label_substitution[card] for card in initial]
                    a, astate = encrypt(texts[0], initial, order, actions, True)
                    b, bstate = encrypt(texts[0], related, order, actions, True)
                    assert b == [label_substitution[card] for card in a]
                    assert bstate == [label_substitution[card] for card in astate]
                    isomorphs += 1
            positions, invalid = decode_positions([0, 0], list(range(83)), actions)
            assert positions == [None, None] and invalid == {0: 2}
            empty, plaintext = text_diagnostics([], {}, ALPHABET)
            assert not empty['all_valid'] and plaintext is None
    return {'known_keyword_exact_encrypt_decrypt_roundtrips': known_roundtrips,
            'literal_swap_then_Q_equals_precomputed_update_all83_ranks': literal_updates,
            'all83_cards_reached_under_fixed2000_letter_synthetic_words': ranges,
            'common_future_action_label_isomorphism_controls': isomorphs,
            'shared_reset_prefix_and_no_adjacent_ciphercard_invariants': True,
            'Q_permutations_nonhold_and_full_updates_bijective': True,
            'Q0_reserved_repeat_initial_and_empty_cases': True,
            'known_keys_only_not_unknown_solver_recovery': True, 'performed_before_Eye_values': True}


def verify_messages(packet):
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        assert len(message['values']) >= 16 and len(message['values']) == len(message['trigrams'])
        assert all(0 <= card < 83 for card in message['values'])
        assert all(t['value'] == value and t['index'] == j for j, (value, t) in enumerate(zip(message['values'], message['trigrams'])))
        assert all(a != b for a, b in zip(message['values'], message['values'][1:]))


def markdown_literal(literal):
    return json.dumps(literal, ensure_ascii=False).replace('|', '&#124;')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keys', type=Path, required=True)
    parser.add_argument('--keys-sha256', required=True)
    args = parser.parse_args()
    assert args.keys_sha256 == PINNED_HASH
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md')), 'Preserve completed receipts'
    started = time.monotonic()
    helpers, helper_info = deck_helpers()
    checks = fixtures(helpers)
    raw = args.keys.read_bytes()
    assert len(raw) == 765762 and sha(raw) == PINNED_HASH
    keyword_packet = json.loads(raw.decode('utf-8-sig'))
    records = keyword_packet['keys']
    assert keyword_packet['schema'] == 'Eye_keyword_packet_v1' and len(records) == 1176
    assert len({record['normalized'] for record in records}) == 1176
    for record in records:
        assert helpers['normalized_keyword'](record['literal']) == record['normalized']
        assert sha(record['normalized'].encode('utf-8')) == record['normalization_sha256']
        assert [ord(char) % 83 for char in record['normalized']] == record['ordinal_mod83']
    protocol = {
        'family': 'Position-dependent fixed-hold swap/Q deck, experimental XGAK-style keyword adaptation.',
        'normalization_initial_decks_letter_orders': 'Exactly previous keyword-deck guarded constructions; pinnedNFC uppercase/collapsed whitespace with punctuation/digits/ÅÄÖ retained; numericmix/columnar decks; alphabetic/keywordmixed30 orders.',
        'alphabetic_letter_order': ALPHABET, 'nonhold_letter_positions': list(RANKS),
        'hold': 0, 'literal_transition': 'Observe/emit card currently at rankr; swap deck positions0/r; then newdeck=[swapped[0]]+[swapped[i] for i in sorted_nonhold_Qr]. Qr depends on observedrank, not cardlabel.',
        'Q_unicode': 'Sort i=1..82 by (ord(K[(i-1+r)%len(K)]),i).',
        'Q_sha256': 'Sort i=1..82 by (SHA256(K_utf8+NUL+ASCII_decimal(r)+NUL+ASCII_decimal(i)).digest(),i); no delimiter/offset/hash variants.',
        'complexity': 'One independently supplied keyword,82 derived nonhold transition tables per expansion,plus diagnostic reservedQ0. Tables are82-position permutations; no claim of one simple hand-cipher operation.',
        'Q0': 'Same fixed expansion at rank0; rank0 is never a valid letter. Reserved extension keeps initial/repeated-card invalid events in-place and still updates Q0.',
        'invalid_events': 'Every outside-letter rank gives one UNKNOWN and still runs that observedr-specific update; no plaintext guess, drop or filler deletion.',
        'frames': ['full canonical labels', 'body16 canonical labels with fresh shared reset, no header warm-up'],
        'directions': 'Forward only, initialdeck/letterorder/Qbanks shared across all nine,reset each originalmessage.',
        'menu': '2initialdecks x2letterorders x2Qexpansions x2frames=16 settings/literalkeyword; hold0 only.',
        'implementation_equivalence': 'Precompute actionpositionmap [r]+[0 if i==r else i for i in Qr], exactly swap then Q; all83-rank synthetic literal replay checked beforeEyes.',
        'decision': 'Substantive readable English/Finnish under one identical rule across all nine plus exact reencryption supplies SIGNAL. No all-valid nine-message candidate=NOTHING; validity-only complete candidates=UNCLEAR pending direct language inspection.',
        'no_scores_or_fitting': 'No p-value/null, language corpus/dictionary/structure score, optimization, alternate mappings/hash algorithms/reversals/hold82.',
        'bounded_diagnostics': 'Per-message events/invalid-rank counts,reservedrank0count,first24 decodedslots andone longest validrun (up to80characters), all explicit UNKNOWN. No full invalid plaintext streams stored; validcomplete candidates retain fulltext for exact reencryption.'}
    inputs = {'tier': 1, 'screen': 'keyword_position_Q_xgak',
              'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'KEY_TRIAL_ROWS.md'), str(OUT / 'generated')],
              'exact_root_input_allowlist': {name: receipt(ROOT / name) for name in ROOT_INPUTS},
              'keyword_packet': {'path': str(args.keys.resolve()), 'bytes': len(raw), 'sha256': sha(raw)},
              'keyword_packet_metadata': {k: v for k, v in keyword_packet.items() if k not in ('keys', 'regenerate')},
              'template_source': receipt(DECK_SOURCE), 'guarded_helpers': helper_info,
              'protocol': protocol, 'implementation_fixtures': checks,
              'duplicate_scope': 'Map records fixed common-shuffle moving-hold rejection; this Qr depends on selectedrank, so that common-Q orbit premise changes. Prior insertion-keyword menu has a different remove/insert transition. No claim of universal compatibility/exclusion or novelty for XGAK.',
              'source_script': receipt(Path(__file__)), 'dependencies': 'Python standard library; three guarded prior keyword-deck functions only.',
              'limits': ['Unicode-sort and especially hash expansion are invented deterministic keyword mechanisms,not authored Noita encryption instructions.',
                         'One supplied keyword expands into82 nonhold permutation tables plusQ0; modelcomplexity remains visible.',
                         'Known synthetic keys test implementation,not unknown-key recovery/calibration or independent prediction.',
                         'All-nine previously exposed,no hidden holdout,Tier2freeze/review,map or broad family exclusion.',
                         'Unknown positions stay in the state evolution; diagnostic chance runs/validity alone are not readable decryption.'],
              'regenerate': f'python scripts/tier1_keyword_xgak.py --keys "{args.keys.resolve()}" --keys-sha256 {PINNED_HASH} (fresh owned output directory)'}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', inputs)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_messages(packet)
    generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    (generated / 'KEYS.json').write_bytes(raw)
    rows, candidates = [], []
    total_cases = total_events = invalid_events = reserved0_events = 0
    with (generated / 'case_counts.jsonl.gz').open('xb') as raw_handle:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw_handle, mtime=0) as handle:
            for key_index, record in enumerate(records):
                keyword, literal = record['normalized'], record['literal']
                allvalid, nine, longest, case_count = 0, 0, 0, 0
                for qmode in Q_MODES:
                    tables = q_bank(keyword, qmode); actions = action_bank(tables)
                    bank_hash = sha(bytes(i for table in tables for i in table))
                    for deck_mode in ('numericmix', 'columnar'):
                        initial = helpers['initial_deck'](keyword, deck_mode)
                        for frame in ('full', 'body16'):
                            positions, invalid, cards_by_message = {}, {}, {}
                            for name, message in packet['messages'].items():
                                cards = message['values'][16:] if frame == 'body16' else message['values']
                                positions[name], invalid[name] = decode_positions(cards, initial, actions)
                                cards_by_message[name] = cards
                            for order_mode in ('alphabetic', 'keywordmixed'):
                                order = helpers['plaintext_order'](keyword, order_mode)
                                decoded, complete_texts = {}, {}
                                for name in positions:
                                    diagnostic, text = text_diagnostics(positions[name], invalid[name], order)
                                    if text is not None:
                                        diagnostic['exact_reencryption'] = encrypt(text, initial, order, actions) == cards_by_message[name]
                                        assert diagnostic['exact_reencryption']
                                        complete_texts[name] = text
                                    decoded[name] = diagnostic
                                complete = len(complete_texts) == 9
                                setting = {'deck': deck_mode, 'rank_order': order_mode, 'Q_expansion': qmode, 'frame': frame}
                                trial = {'key_id': record['id'], 'literal_key': literal, 'setting': setting, 'independent_keywords': 1,
                                         'derived_nonhold_Qtables': 82, 'reserved_Q0': True, 'Qbank_sha256': bank_hash,
                                         'messages': decoded, 'all_valid_messages': len(complete_texts), 'nine_message_candidate': complete}
                                if complete:
                                    candidates.append({'literal_key': literal, 'setting': setting, 'plaintexts': complete_texts, 'exact_reencryption': True})
                                    print(json.dumps({'complete_candidate_requires_language_inspection': record['id'], 'setting': setting,
                                                      'plaintext_previews': {name: text[:180] for name, text in complete_texts.items()}}, ensure_ascii=True), flush=True)
                                handle.write((json.dumps(trial, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
                                allvalid += len(complete_texts); nine += complete; case_count += 1; total_cases += 1
                                total_events += sum(d['events'] for d in decoded.values())
                                invalid_events += sum(d['invalid_events'] for d in decoded.values())
                                reserved0_events += sum(d['reserved_rank0_events'] for d in decoded.values())
                                longest = max(longest, max(d['longest_valid_run_length'] for d in decoded.values()))
                assert case_count == 16
                rows.append({'family': 'position-dependent keyword XGAK-style', 'key_id': record['id'], 'literal_key': literal,
                             'independent_keys': 1, 'derived_nonhold_Qtables_per_setting': 82, 'reserved_Q0': True, 'settings': case_count,
                             'all_valid_messages': allvalid, 'nine_message_candidates': nine, 'longest_valid_run': longest,
                             'status': 'UNCLEAR' if nine else 'NOTHING'})
                if (key_index + 1) % 100 == 0:
                    print(json.dumps({'completed_keys': key_index + 1, 'total': len(records), 'elapsed_seconds': time.monotonic() - started}), flush=True)
    if candidates:
        write_json(generated / 'nine_message_candidates.json', candidates)
    markdown = ['# Position-dependent keyword XGAK-style trials', '',
                'One independent source keyword per row;82 derived nonhold transition tables plus reservedQ0 per expansion/setting.16 fixed settings perkey; all-valid messages counts executions out of144. Nine-message candidates require one common rule and exact reencryption; validity/chance words alone are not SIGNAL. Longest runs diagnostic only. No p-values or structure scoring.', '',
                '| Family | Literal KEY | Independent keys | Derived nonhold tables | Reserved Q0 | Settings | All-valid messages | Nine-message candidates | Longest valid run | Tier1 |',
                '|---|---|---:|---:|---|---:|---:|---:|---:|---|']
    markdown.extend('| ' + ' | '.join(str(row[key]) if key != 'literal_key' else markdown_literal(row[key]) for key in
                    ('family', 'literal_key', 'independent_keys', 'derived_nonhold_Qtables_per_setting', 'reserved_Q0', 'settings', 'all_valid_messages', 'nine_message_candidates', 'longest_valid_run', 'status')) + ' |' for row in rows)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text('\n'.join(markdown) + '\n', encoding='utf-8', newline='\n')
    manifest = [{'path': str(path.relative_to(OUT)), 'bytes': path.stat().st_size, 'sha256': sha(path.read_bytes())}
                for path in sorted(generated.iterdir()) if path.is_file()]
    result = {'tier': 1, 'screen': 'keyword_position_Q_xgak', 'result': 'UNCLEAR' if candidates else 'NOTHING',
              'literal_keys': len(records), 'independent_keys_per_trial': 1, 'derived_nonhold_Qtables_per_expansion': 82, 'reserved_Q0': True,
              'settings_per_key': 16, 'settings_total': total_cases, 'message_setting_executions': total_cases * 9,
              'all_valid_message_executions': sum(row['all_valid_messages'] for row in rows), 'nine_message_candidates': len(candidates),
              'events': total_events, 'invalid_events': invalid_events, 'reserved_rank0_events': reserved0_events,
              'longest_valid_run': max(row['longest_valid_run'] for row in rows), 'key_rows_count': len(rows),
              'first8_user_starter_rows': rows[:8], 'status_counts': dict(Counter(row['status'] for row in rows)),
              'protocol': protocol, 'implementation_fixtures': checks, 'keyword_packet': inputs['keyword_packet'],
              'guarded_helpers': helper_info, 'source_script': inputs['source_script'],
              'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'key_rows_sha256': sha((OUT / 'KEY_TRIAL_ROWS.md').read_bytes()),
              'generated_manifest': manifest, 'generated_total_bytes': sum(m['bytes'] for m in manifest),
              'limits': inputs['limits'], 'dependencies': inputs['dependencies'], 'regenerate': inputs['regenerate'],
              'elapsed_seconds': time.monotonic() - started}
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('result', 'literal_keys', 'settings_total', 'all_valid_message_executions',
                      'nine_message_candidates', 'events', 'invalid_events', 'reserved_rank0_events', 'longest_valid_run', 'elapsed_seconds')}, ensure_ascii=True))


if __name__ == '__main__':
    main()
