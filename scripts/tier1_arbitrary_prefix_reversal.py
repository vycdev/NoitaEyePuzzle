#!/usr/bin/env python3
"""Screen32: crib-derived partial initial books for pure prefix reversal.

Four fixed small inventories, one rank offset, arbitrary common initial book.
No free book entries or unknown actions are assigned. Stop at unknown cards.
"""
import argparse
import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_prefix_reversal_20261015'
BASE = 'results/grimm_small_cribs_20261012/'
PINS = {
    BASE + 'COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
    BASE + 'ALPHABETS.json': 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
GROUPS = {'G24': ('east1', 'west1', 'east2'), 'G20': ('east4', 'west4', 'east5')}
LIMIT = 300


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n')


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def reachable(alphabet, v):
    ranks = [(p + v) % 83 for p in range(len(alphabet))]
    orbit, frontier = {0}, [0]
    while frontier:
        point = frontier.pop()
        for rank in ranks:
            moved = rank - point if point <= rank else point
            if moved not in orbit:
                orbit.add(moved)
                frontier.append(moved)
    return orbit


def put(book, inverse, slot, card):
    if slot in book and book[slot] != card:
        return {'reason': 'SLOT_COLLISION', 'slot': slot, 'old': book[slot], 'new': card}
    if card in inverse and inverse[card] != slot:
        return {'reason': 'CARD_COLLISION', 'card': card, 'old': inverse[card], 'new': slot}
    book[slot], inverse[card] = card, slot
    return None


def bind(text, cipher, alphabet, v):
    positions, book, inverse = list(range(83)), {}, {}
    for t, (letter, card) in enumerate(zip(text, cipher)):
        rank = (alphabet.index(letter) + v) % 83
        slot = positions[rank]
        bad = put(book, inverse, slot, card)
        if bad:
            return {'status': 'CRIB_CONTRADICTION', 'event': t, **bad}, {}, {}
        positions[:rank + 1] = positions[:rank + 1][::-1]
    return {'status': 'CRIB_FIT', 'bound': len(book)}, book, inverse


def merge(left, right):
    book, inverse = dict(left), {card: slot for slot, card in left.items()}
    for slot, card in right.items():
        bad = put(book, inverse, slot, card)
        if bad:
            return bad, {}, {}
    return None, book, inverse


def read(cipher, alphabet, v, inverse):
    positions, text = list(range(83)), []
    for t, card in enumerate(cipher):
        if card not in inverse:
            return {'status': 'UNKNOWN_FRONTIER', 'event': t, 'card': card, 'text': ''.join(text),
                    'unread_positions': len(cipher) - t, 'updates_after_unknown': 0}
        rank = positions.index(inverse[card])
        letter_index = (rank - v) % 83
        if letter_index >= len(alphabet):
            return {'status': 'KNOWN_INVALID_RANK', 'event': t, 'rank': rank, 'card': card,
                    'text': ''.join(text), 'unread_positions': len(cipher) - t}
        text.append(alphabet[letter_index])
        positions[:rank + 1] = positions[:rank + 1][::-1]
    return {'status': 'COMPLETE_MESSAGE', 'event': len(cipher), 'text': ''.join(text), 'unread_positions': 0}


def replay(text, cipher, alphabet, v, book):
    # Independent literal label deck, with unassigned entries still None.
    deck = [book.get(i) for i in range(83)]
    for t, letter in enumerate(text):
        rank = (alphabet.index(letter) + v) % 83
        assert deck[rank] is not None and deck[rank] == cipher[t]
        deck[:rank + 1] = list(reversed(deck[:rank + 1]))


def encrypt(text, alphabet, v, book):
    deck, cipher = list(book), []
    for letter in text:
        rank = (alphabet.index(letter) + v) % 83
        cipher.append(deck[rank])
        deck[:rank + 1] = list(reversed(deck[:rank + 1]))
    return cipher


def known_prefix(rows, name, cipher):
    known = ''
    for row in rows:
        n = min(len(row['text']), lcp(cipher[name], cipher[row['members'][0]]))
        text = row['text'][:n]
        assert known[:min(len(known), n)] == text[:min(len(known), n)]
        if n > len(known):
            known = text
    return known


def controls():
    checks, receipts = 0, []
    for seed, (aid, alphabet) in zip(range(32300, 32304), ALPHABETS.items()):
        rng, book = random.Random(seed), list(range(83))
        rng.shuffle(book)
        v = 83 - len(alphabet) if seed % 2 == 0 else 81
        zero = alphabet[(-v) % 83] if (-v) % 83 < len(alphabet) else None
        allowed = alphabet.replace(zero, '') if zero else alphabet
        # Adjacent full/82-card reversals compose a one-slot rotation, so this
        # public known-text scaffold visits every initial card without guessing.
        coverage = (alphabet[(82 - v) % 83] + alphabet[(81 - v) % 83]) * 83
        head = (zero if zero else '') + coverage
        crib = head + ''.join(rng.choice(allowed) for _ in range(2000 - len(head)))
        tail = ''.join(rng.choice(allowed) for _ in range(200))
        cipher = encrypt(crib + tail, alphabet, v, book)
        result, partial, inverse = bind(crib, cipher, alphabet, v)
        assert result['status'] == 'CRIB_FIT' and len(partial) == 83
        assert all(partial[i] == book[i] for i in range(83))
        decoded = read(cipher, alphabet, v, inverse)
        assert decoded['status'] == 'COMPLETE_MESSAGE' and decoded['text'] == crib + tail
        replay(decoded['text'], cipher, alphabet, v, partial)
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        # Bad ciphertext cannot bind one slot to two cards; bad inverse cannot alias.
        a, b = {}, {}
        assert put(a, b, 3, 7) is None
        assert put(a, b, 3, 8)['reason'] == 'SLOT_COLLISION'
        assert put(a, b, 4, 7)['reason'] == 'CARD_COLLISION'
        bad, _, _ = merge({3: 7}, {4: 7})
        assert bad['reason'] == 'CARD_COLLISION'
        c, _, _ = bind(crib[:24], cipher[:24], alphabet, v)
        assert c['status'] == 'CRIB_FIT'
        # Exact unknown stop, never jumping to a later known card.
        one = next(ch for ch in allowed if (alphabet.index(ch) + v) % 83 > 0)
        two = next(ch for ch in allowed if ch != one)
        short = encrypt(one + two + one, alphabet, v, book)
        _, p, inv = bind(one, short, alphabet, v)
        stop = read(short, alphabet, v, inv)
        assert stop['status'] == 'UNKNOWN_FRONTIER' and stop['event'] == 1 and stop['text'] == one
        assert stop['unread_positions'] == 2 and stop['updates_after_unknown'] == 0
        run = encrypt(one * 3, alphabet, v, book)
        assert run[0] == run[2] != run[1]
        checks += 12 + len(cipher)
        receipts.append({'public_seed': seed, 'inventory': aid, 'offset': v, 'bound_initial_cards': 83,
                         'known_characters': 2000, 'exact_uncribbed_tail': 200, 'full_replay': True,
                         'first_only_zero_letter': zero})
    # Never-accessed tail remains stationary and un-emitted.
    tiny = encrypt('ABBAABAB' * 20, 'AB', 1, list(range(83)))
    assert max(tiny) <= 2
    assert encrypt('AAA', 'A', 0, list(range(83))) == [0, 0, 0]
    invalid = read([2], 'AB', 1, {2: 50})
    assert invalid['status'] == 'KNOWN_INVALID_RANK' and invalid['event'] == 0
    for alphabet in ALPHABETS.values():
        assert len(reachable(alphabet, 82)) == 2 * (len(alphabet) - 1)
        assert [v for v in range(83) if len(reachable(alphabet, v)) == 83] == list(range(83 - len(alphabet), 82))
        checks += 2
    checks += 3
    return {'status': 'PASS', 'assertions': checks, 'public_given_key_fixtures': receipts,
            'exact_tail_characters': 800, 'blind_gate_credit': 0,
            'notes': 'Long public cribs fully identify these fixtures. Actual short cribs leave free cards; no fitting/search control.',
            'preparation_correction': 'Initial public v82 fixture cannot identify all83 cards: its orbit has2*(N-1) slots. '
                                      'False coverage assertion failed before actual mode. v81 random2000text also left cards unseen. '
                                      'Exact orbit prefilter and explicit public82/81 reversal coverage word added before Eye use; no actual run preceded corrections.'}


def actual(out):
    if out.exists():
        raise RuntimeError('Use a fresh output path; do not overwrite a result.')
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    started, raw_source = time.monotonic(), Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    inputs, data = [], {}
    for path, expected in PINS.items():
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == expected, path
        data[path] = raw
        inputs.append({'path': path, 'bytes': len(raw), 'SHA256': expected})
    save(out / 'INPUTS.json', inputs)
    save(out / 'CONTROLS.json', controls())
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'cap_seconds': LIMIT, 'source_SHA256': sha(raw_source)})
    alphabets = json.loads(data[BASE + 'ALPHABETS.json'])['inventories']
    assert {r['id']: r['characters'] for r in alphabets} == ALPHABETS
    cribs = json.loads(data[BASE + 'COMPACT_PREFIXES.json'])['hypotheses']
    assert len(cribs) == 312
    canonical = json.loads(data['data/derived/messages.json'])['messages']
    cipher = {n: canonical[n]['values'][1:] for n in NAMES}
    assert len(set(itertools.chain.from_iterable(cipher.values()))) == 83
    for row in cribs:
        assert row['text'] == unicodedata.normalize('NFC', row['text'].upper())
        assert tuple(row['members']) == GROUPS[row['group']]
        assert set(row['eligible_inventory_ids']) == {a for a, chars in ALPHABETS.items() if set(row['text']) <= set(chars)}
    counts, singles, origins = collections.Counter(), {}, collections.defaultdict(list)
    orbit_sizes = {aid: [len(reachable(alphabet, v)) for v in range(83)] for aid, alphabet in ALPHABETS.items()}
    offsets = {aid: [v for v, size in enumerate(sizes) if size == 83] for aid, sizes in orbit_sizes.items()}
    save(out / 'CAPACITY.json', {'method': 'orbit of position0 under available inclusive prefix reversals',
                                'orbit_sizes_by_offset': orbit_sizes, 'eligible_offsets': offsets,
                                'frame': 'all83 labels observed in c1 onward across common-reset streams'})
    trial = gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    maps = gzip.open(generated / 'PARTIAL_MAPS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    output = gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    invalids = gzip.open(generated / 'INVALID_FRONTIERS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    capped, pair_total = False, 0

    def evaluate(case, rows, aid, v, book):
        inverse, traces = {c: slot for slot, c in book.items()}, {}
        for name in NAMES:
            traces[name] = read(cipher[name], ALPHABETS[aid], v, inverse)
            counts['identified_frontier_messages_checked'] += 1
            if traces[name]['status'] == 'KNOWN_INVALID_RANK':
                counts['partial_maps_with_known_invalid_frontier'] += 1
                emit(invalids, {'case': case, 'inventory': aid, 'offset': v, 'message': name,
                                'partial_book': sorted(book.items()), 'trace': traces[name]})
                return 'KNOWN_INVALID_FRONTIER'
        counts['retained_partial_maps'] += 1
        counts['bound_card_entries_including_case_duplicates'] += len(book)
        counts['unbound_card_entries_including_case_duplicates'] += 83 - len(book)
        emit(maps, {'case': case, 'sources': [r['id'] for r in rows], 'inventory': aid, 'offset': v,
                    'initial_book_entries': sorted(book.items()), 'unbound': 83 - len(book),
                    'all_message_key_existence_proved': False})
        for name, trace in traces.items():
            known = known_prefix(rows, name, cipher)
            text = trace['text']
            assert len(text) >= len(known) and text.startswith(known)
            replay(text, cipher[name], ALPHABETS[aid], v, book)
            extra = text[len(known):]
            counts['partial_prefix_replays'] += 1
            counts['decoded_message_prefixes'] += 1
            counts['known_source_positions_including_duplicates'] += len(known)
            counts['conditional_uncribbed_positions_including_duplicates'] += len(extra)
            counts['unknown_positions_including_duplicates'] += trace['unread_positions']
            counts['total_positions_including_duplicates'] += len(cipher[name])
            emit(output, {'case': case, 'message': name, 'inventory': aid, 'offset': v,
                          'prefix': text, 'source_prefix_length': len(known),
                          'uncribbed_prefix': extra, 'stopped_event': trace['event'],
                          'status': trace['status'], 'unread_positions': trace['unread_positions'],
                          'updates_after_unknown': 0, 'full_key_existence_proved': False})
            if extra:
                origins[extra].append({'case': case, 'message': name, 'canonical_start': len(known) + 1})
        return 'PARTIAL_ONLY'

    try:
        for row in cribs:
            counts['single_sources_visited'] += 1
            for aid, alphabet in ALPHABETS.items():
                counts['single_nominal_inventory_rows'] += 1
                if aid not in row['eligible_inventory_ids']:
                    counts['single_unsupported_inventory_rows'] += 1
                    continue
                counts['single_eligible_inventory_rows'] += 1
                counts['offsets_rejected_by_prefix_capacity'] += 83 - len(offsets[aid])
                for v in offsets[aid]:
                    if time.monotonic() - started > LIMIT:
                        capped = True
                        break
                    counts['single_offset_tuples_visited'] += 1
                    case = f"{row['id']}:{aid}:{v}"
                    status, book, inverse = 'CRIB_FIT', {}, {}
                    for member in row['members']:
                        result, bound, _ = bind(row['text'], cipher[member], alphabet, v)
                        counts['single_shared_member_checks'] += 1
                        if result['status'] != 'CRIB_FIT':
                            status = result['status']
                            break
                        if book:
                            assert book == bound
                        book = bound
                    if status == 'CRIB_FIT':
                        counts['single_crib_fits_before_frontier_checks'] += 1
                        status = evaluate(case, [row], aid, v, book)
                    singles[(row['id'], aid, v)] = (status, book if status == 'PARTIAL_ONLY' else {})
                    counts['single_' + status] += 1
                    emit(trial, {'kind': 'single', 'case': case, 'source': row['id'], 'inventory': aid,
                                 'offset': v, 'status': status,
                                 **({'contradiction': result} if status == 'CRIB_CONTRADICTION' else {})})
                if capped:
                    break
            if capped:
                break
        groups = [[r for r in cribs if r['group'] == group] for group in ('G24', 'G20')]
        pair_total = len(groups[0]) * len(groups[1])
        for left, right in itertools.product(*groups):
            if capped or time.monotonic() - started > LIMIT:
                capped = True
                break
            counts['pair_source_opportunities_visited'] += 1
            for aid in sorted(set(left['eligible_inventory_ids']) & set(right['eligible_inventory_ids'])):
                counts['pair_eligible_inventory_rows'] += 1
                for v in offsets[aid]:
                    if time.monotonic() - started > LIMIT:
                        capped = True
                        break
                    counts['pair_offset_tuples_visited'] += 1
                    l_status, l_book = singles[(left['id'], aid, v)]
                    r_status, r_book = singles[(right['id'], aid, v)]
                    case = f"{left['id']}+{right['id']}:{aid}:{v}"
                    if l_status != 'PARTIAL_ONLY' or r_status != 'PARTIAL_ONLY':
                        counts['pair_prior_single_obstruction'] += 1
                        continue
                    counts['pair_merges_executed'] += 1
                    bad, book, _ = merge(l_book, r_book)
                    if bad:
                        status = 'BOOK_MERGE_CONTRADICTION'
                    else:
                        status = evaluate(case, [left, right], aid, v, book)
                    counts['pair_' + status] += 1
                    emit(trial, {'kind': 'pair', 'case': case, 'sources': [left['id'], right['id']],
                                 'inventory': aid, 'offset': v, 'status': status,
                                 **({'contradiction': bad} if bad else {})})
                if capped:
                    break
            if capped:
                break
    finally:
        for stream in (trial, maps, output, invalids):
            stream.close()
    packet = []
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for i, (text, refs) in enumerate(sorted(origins.items()), 1):
            packet.append({'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]})
            for ref in refs:
                emit(stream, {'reading_id': i, **ref})
    save(out / 'READING_PACKET.json', packet)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING',
              'is_SIGNAL': False, 'time': now(), 'elapsed_seconds': time.monotonic() - started,
              'cap_seconds': LIMIT, 'counts': dict(counts), 'pair_source_total': pair_total,
              'pair_source_unvisited': pair_total - counts['pair_source_opportunities_visited'],
              'inventory_orders': ALPHABETS, 'eligible_offsets': offsets,
              'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
              'complete_keys': 0, 'ordinary_full_message_reencryptions': 0,
              'unconstrained_initial_cards_filled': 0, 'unknown_actions_branched': 0,
              'model': 'emit rank(index+v mod83), reverse inclusive prefix; arbitrary common initial book',
              'frame': 'c0 metadata/c1 text/header15 carry/common reset',
              'limits': 'Four ordered small inventories and supplied openings. Partial maps stop at first unknown; '
                        'no complete key/existence claim, no transfer to other rank tables/actions/framing.'}
    save(out / 'RESULT.json', result)
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
                'bytes': len(raw_source), 'SHA256': sha(raw_source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size,
                       'SHA256': sha(p.read_bytes())} for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; exactly three pinned computational inputs',
        'regeneration': 'python scripts/tier1_arbitrary_prefix_reversal.py actual --out results/tier1_arbitrary_prefix_reversal_20261015/generated/reproduction',
        'note': 'Fresh output path. Bulk traces/partial books/trials/origins ignored. gzip timestamps vary; no-cap decoded content deterministic.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), indent=2))
    else:
        actual(args.out)
