#!/usr/bin/env python3
"""37: exact recorded lore books, prefix reversal, arbitrary small cut tables.

Known initial B makes cuts observable without guessing plaintext. E1 support
gates the full-source crib stage. No affine prekeys or unknown-key optimization.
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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_lore_prefix_cuts_20261015'
CACHE = 'results/tier1_sorted_seeded_deck_20261014/generated/KEY_REGISTRY.json.gz'
CACHE_PIN = 'af8a81555eff3a709e4be49043666af9041bb8d4ab570851c756c7b5b86d3fa9'
DECODED_PIN = '9bd50f5074fe28f33eb429c0d919a85d0a13e968042bcb955646a204fcebe3f0'
OLD_ROWS = 'results/tier1_recorded_inverse_books_20261015/KEY_TRIAL_ROWS.jsonl'
PINS = {OLD_ROWS: '9d0c8b54e94afba63f1b226be490381cc19b2763b34bf00e53c075050e0e3a30',
        'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
CRIB_PINS = {
 'results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
 'results/english_kalevala_small_cribs_20261015/COMPACT_PREFIXES.json': '73faaf796af2fff2b2a33dba4fce799c09aa57b391f635872278e31486d7801c',
 'results/riddle_opening_small_cribs_20261015/COMPACT_PREFIXES.json': 'f940f75abb361455bc259f27242149b66227b9bed1c3fbc959505d573f802958',
}
LIMIT = 300


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=True, separators=(',', ':')) + '\n')


def pinned(path, expected, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == expected, path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def seeded_book(seed):
    assert type(seed) is int and 1 <= seed < 2147483647
    pool, book, state = list(range(83)), [], seed
    while pool:
        state = 16807 * state % 2147483647
        index = -int(float(len(pool)) * (float(state) * -4.656612875e-10))
        book.append(pool.pop(index))
    return book, state


def books(args, inputs):
    if args.keys is None:
        stored = pinned(CACHE, CACHE_PIN, inputs)
        assert len(stored) == 300419
        raw = gzip.decompress(stored)
        assert len(raw) == 1742949 and sha(raw) == DECODED_PIN
        packet = json.loads(raw)
        records = packet['records']
        assert packet['alias_forms'] == 1201
        assert packet['public_packet_pin'] == {'bytes': 765762, 'sha256': '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'}
        for r in records:
            spelling = bytes.fromhex(r['seed_UTF8_hex'])
            assert spelling.decode('utf-8') == r['seed_spelling'] and sha(spelling) == r['seed_UTF8_sha256']
    else:
        assert args.keys_sha, '--keys-sha required with the public literal-key registry'
        raw = args.keys.read_bytes()
        assert sha(raw) == args.keys_sha
        inputs.append({'path': str(args.keys), 'bytes': len(raw), 'SHA256': sha(raw)})
        records = [json.loads(line) for line in raw.splitlines()]
    prior = [json.loads(line) for line in pinned(OLD_ROWS, PINS[OLD_ROWS], inputs).splitlines()]
    assert len(records) == len(prior) == 1176
    assert [r['id'] for r in records] == [f'K{i:04d}' for i in range(1, 1177)]
    deck_hashes, literals = set(), []
    for r, old in zip(records, prior):
        assert r['id'] == old['id'] and r['word'] == old['word']
        deck, terminal = seeded_book(r['seed'])
        assert r['draw_count'] == 83 and terminal == r['terminal_state']
        assert len(deck) == 83 and set(deck) == set(range(83))
        assert sha(bytes(deck)) == r['B_bytes_sha256']
        if 'B' in r:
            assert all(type(x) is int for x in r['B']) and deck == r['B']
        assert r['B_bytes_sha256'] not in deck_hashes
        deck_hashes.add(r['B_bytes_sha256'])
        r['B'] = deck
        literals.append({k: r[k] for k in ('id', 'word', 'seed_spelling', 'crc_unsigned', 'seed',
                        'draw_count', 'terminal_state', 'B_bytes_sha256')})
    return records, literals


def trace(cipher, book):
    deck, cuts = list(book), []
    for card in cipher:
        j = deck.index(card)
        cuts.append(j)
        deck[:j + 1] = deck[:j + 1][::-1]
    return cuts


def encode(cuts, book):
    # Independent in-place pair swaps for literal cut replay.
    deck, cipher = list(book), []
    for j in cuts:
        cipher.append(deck[j])
        for lo in range((j + 1) // 2):
            hi = j - lo
            deck[lo], deck[hi] = deck[hi], deck[lo]
    return cipher


def learn(text, cuts, initial=None):
    mapping = dict(initial or {})  # cut -> letter
    reverse = {ch: cut for cut, ch in mapping.items()}
    for t, (ch, cut) in enumerate(zip(text, cuts)):
        if cut in mapping and mapping[cut] != ch:
            return None, {'event': t, 'reason': 'CUT_HAS_TWO_LETTERS', 'cut': cut}
        if ch in reverse and reverse[ch] != cut:
            return None, {'event': t, 'reason': 'LETTER_HAS_TWO_CUTS', 'letter': ch}
        mapping[cut], reverse[ch] = ch, cut
    return mapping, None


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def known_prefix(rows, name, cipher):
    known = ''
    for row in rows:
        n = min(len(row['text']), lcp(cipher[name], cipher[row['members'][0]]))
        text = row['text'][:n]
        assert known[:min(n, len(known))] == text[:min(n, len(known))]
        if n > len(known):
            known = text
    return known


def spans(symbols, start):
    result, begin, current = [], None, []
    for t in range(start, len(symbols) + 1):
        ch = symbols[t] if t < len(symbols) else None
        if ch is None:
            if current:
                result.append((begin, ''.join(current)))
            begin, current = None, []
        else:
            if begin is None:
                begin = t
            current.append(ch)
    return result


def controls():
    receipts, events = [], 0
    for seed, (aid, alphabet) in zip(range(37300, 37304), ALPHABETS.items()):
        rng, book = random.Random(seed), list(range(83))
        rng.shuffle(book)
        ranks = [82, 81] + rng.sample(list(range(1, 81)), len(alphabet) - 2)
        rankbook = dict(zip(alphabet, ranks))
        crib = (alphabet[0] + alphabet[1]) * 83 + alphabet + ''.join(rng.choice(alphabet) for _ in range(100))
        tail = ''.join(rng.choice(alphabet) for _ in range(200))
        text = crib + tail
        expected = [rankbook[ch] for ch in text]
        cipher = encode(expected, book)
        cuts = trace(cipher, book)
        assert cuts == expected and len(set(cipher)) == 83
        mapping, bad = learn(crib, cuts)
        assert bad is None and len(mapping) == len(alphabet)
        decoded = [mapping.get(j) for j in cuts]
        assert ''.join(decoded) == text
        assert encode([rankbook[ch] for ch in decoded], book) == cipher
        partial = dict(mapping)
        del partial[ranks[0]]
        nullable = [partial.get(j) for j in cuts]
        assert any(x is None for x in nullable)
        assert any(nullable[t] is None and nullable[t + 1] == text[t + 1] for t in range(len(text) - 1))
        assert all(ch is None or ch == text[t] for t, ch in enumerate(nullable))
        events += len(text)
        receipts.append({'public_seed': seed, 'inventory': aid, 'sparse_cut_support': len(set(cuts)),
                         'cards_observed': 83, 'known_characters': len(crib), 'exact_tail_characters': 200,
                         'unknown_meanings_do_not_stop_state_tracking': True, 'full_literal_replay': True})
    book = list(range(83))
    thirtyfive = encode(list(range(1, 36)), book)
    assert len(set(trace(thirtyfive, book))) == 35
    assert trace(encode([0, 82, 81, 82], book), book) == [0, 82, 81, 82]
    assert learn('AB', [7, 7])[0] is None and learn('AA', [7, 8])[0] is None
    assert spans(['A', None, 'B', 'C', None, 'D'], 0) == [(0, 'A'), (2, 'BC'), (5, 'D')]
    return {'status': 'PASS', 'public_given_key_controls': receipts, 'literal_cut_checks': events,
            'exact_tail_characters': 800, 'blind_gate_credit': 0,
            'note': 'Known initial books and supplied cribs; no fitted unknown-state campaign.'}


def crib_rows(inputs):
    result = []
    for path, expected in CRIB_PINS.items():
        result += json.loads(pinned(path, expected, inputs))['hypotheses']
    assert len(result) == 518 and len({r['id'] for r in result}) == 518
    return result


def actual(args):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    began, inputs, raw_source = time.monotonic(), [], Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    control = controls()
    save(out / 'CONTROLS.json', control)
    records, literal_records = books(args, inputs)
    with (out / 'LITERAL_BOOKS.jsonl').open('wb') as stream:
        for r in literal_records:
            stream.write((json.dumps(r, ensure_ascii=True, separators=(',', ':')) + '\n').encode('ascii'))
    literal_sha = sha((out / 'LITERAL_BOOKS.jsonl').read_bytes())
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(raw_source), 'cap_seconds': LIMIT,
         'book_validation': 'all1176 exact B hashes/terminal states match,1201 aggregate aliases; no new key recipe'})
    canonical = json.loads(pinned('data/derived/messages.json', PINS['data/derived/messages.json'], inputs))['messages']
    cipher = {n: canonical[n]['values'][1:] for n in NAMES}
    counts, histogram, survivors, capped = collections.Counter(), collections.Counter(), [], False
    trajectory = gzip.open(generated / 'CUT_TRACES.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    key_rows = (out / 'KEY_TRIAL_ROWS.jsonl').open('w', encoding='ascii', newline='\n')
    for r in records:
        if time.monotonic() - began > LIMIT:
            capped = True
            break
        cuts = trace(cipher['east1'], r['B'])
        assert encode(cuts, r['B']) == cipher['east1']
        counts['E1_trajectories'] += 1
        counts['cipher_events_processed'] += len(cuts)
        counts['cut_trace_roundtrips'] += 1
        support = len(set(cuts))
        histogram[support] += 1
        emit(trajectory, {'key': r['id'], 'message': 'east1', 'cuts': cuts})
        status, all_cuts, union = 'E1_SUPPORT_OBSTRUCTION', {'east1': cuts}, set(cuts)
        if support <= 34:
            for name in NAMES[1:]:
                all_cuts[name] = trace(cipher[name], r['B'])
                assert encode(all_cuts[name], r['B']) == cipher[name]
                union.update(all_cuts[name])
                counts['other_message_trajectories'] += 1
                counts['cipher_events_processed'] += len(all_cuts[name])
                counts['cut_trace_roundtrips'] += 1
                emit(trajectory, {'key': r['id'], 'message': name, 'cuts': all_cuts[name]})
            status = 'UNION_SUPPORT_OBSTRUCTION' if len(union) > 34 else 'SUPPORT_PASS_ONLY'
            if len(union) <= 34:
                survivors.append((r, all_cuts, union))
        counts[status] += 1
        emit(key_rows, {'id': r['id'], 'word': r['word'], 'B_bytes_sha256': r['B_bytes_sha256'],
             'first_cut': cuts[0], 'E1_cut_support': support, 'E1_later_cut_support': len(set(cuts[1:])),
             'union_cut_support_if_checked': len(union) if support <= 34 else None, 'status': status})
    trajectory.close()
    key_rows.close()
    output = gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    trials = gzip.open(generated / 'CRIB_TRIALS.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    maps = gzip.open(generated / 'LETTER_MAPS.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    origins = collections.defaultdict(list)
    rows = crib_rows(inputs) if survivors and not capped else []

    def evaluate(case, selected, record, all_cuts, mapping, eligible):
        counts['retained_partial_letter_maps'] += 1
        emit(maps, {'case': case, 'key': record['id'], 'sources': [r['id'] for r in selected],
             'inventory_ids': eligible, 'cut_to_letter': sorted(mapping.items()), 'unassigned_meanings_filled': 0})
        reverse = {ch: cut for cut, ch in mapping.items()}
        for name in NAMES:
            known = known_prefix(selected, name, cipher)
            symbols = [mapping.get(j) for j in all_cuts[name]]
            assert symbols[:len(known)] == list(known)
            parts = spans(symbols, len(known))
            counts['nullable_message_arrays'] += 1
            counts['source_positions_including_duplicates'] += len(known)
            counts['unknown_positions_including_duplicates'] += sum(ch is None for ch in symbols)
            counts['uncribbed_positions_including_duplicates'] += sum(len(text) for _, text in parts)
            if None not in symbols:
                assert encode([reverse[ch] for ch in symbols], record['B']) == cipher[name]
                counts['ordinary_full_message_reencryptions'] += 1
            emit(output, {'case': case, 'message': name, 'symbols': symbols, 'source_prefix_length': len(known),
                 'uncribbed_spans': parts, 'unassigned_meanings_filled': 0})
            for start, text in parts:
                origins[text].append({'case': case, 'message': name, 'canonical_start': start + 1})

    try:
        for record, all_cuts, union in survivors:
            singles = {}
            for row in rows:
                if time.monotonic() - began > LIMIT:
                    capped = True
                    break
                eligible = [a for a in row['eligible_inventory_ids'] if len(ALPHABETS[a]) >= len(union)]
                counts['single_sources_visited'] += 1
                if not eligible:
                    continue
                mapping, bad = None, None
                for member in row['members']:
                    mapping, bad = learn(row['text'], all_cuts[member], mapping)
                    counts['shared_member_checks'] += 1
                    if bad:
                        break
                case = record['id'] + ':' + row['id']
                if bad:
                    counts['single_CRIB_CONTRADICTION'] += 1
                    emit(trials, {'case': case, 'status': 'CRIB_CONTRADICTION', 'detail': bad})
                else:
                    singles[row['id']] = mapping, eligible
                    evaluate(case, [row], record, all_cuts, mapping, eligible)
                    emit(trials, {'case': case, 'status': 'PARTIAL_LETTER_MAP'})
            if capped:
                break
            groups = [[r for r in rows if r['group'] == g and r['id'] in singles] for g in ('G24', 'G20')]
            for left, right in itertools.product(*groups):
                if time.monotonic() - began > LIMIT:
                    capped = True
                    break
                eligible = sorted(set(singles[left['id']][1]) & set(singles[right['id']][1]))
                if not eligible:
                    continue
                counts['paired_merges'] += 1
                mapping, bad = learn(right['text'], all_cuts[right['members'][0]], singles[left['id']][0])
                case = record['id'] + ':' + left['id'] + '+' + right['id']
                if bad:
                    counts['pair_CRIB_CONTRADICTION'] += 1
                    emit(trials, {'case': case, 'status': 'PAIR_CONTRADICTION', 'detail': bad})
                else:
                    evaluate(case, [left, right], record, all_cuts, mapping, eligible)
                    emit(trials, {'case': case, 'status': 'PARTIAL_LETTER_MAP'})
            if capped:
                break
    finally:
        for stream in (output, trials, maps):
            stream.close()
    reading = []
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for i, (text, refs) in enumerate(sorted(origins.items()), 1):
            reading.append({'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]})
            for ref in refs:
                emit(stream, {'reading_id': i, **ref})
    save(out / 'READING_PACKET.json', reading)
    save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if reading else 'NOTHING',
        'is_SIGNAL': False, 'time': now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT,
        'counts': dict(counts), 'E1_support_histogram': dict(sorted(histogram.items())),
        'literal_books_total': 1176, 'literal_books_unvisited': 1176 - counts['E1_trajectories'],
        'literal_alias_forms_recorded_prior': 1201, 'crib_source_files_opened': len(rows) > 0,
        'unique_reading_items': len(reading), 'unique_reading_characters': sum(len(r['text']) for r in reading),
        'unassigned_meanings_filled': 0, 'initial_books_fitted': 0, 'extra_position_prekeys': 0,
        'model': 'known recorded B; arbitrary injective small-letter cut table; emit D[j], reverse inclusive prefix0..j',
        'frame': 'c0metadata/c1text/header15carry/commonreset',
        'limits': 'Exact1176 initial books only, no shifts/slopes/new RNG variants. Support pass is not plaintext. '
                  'Cut-trace replay is not ordinary plaintext re-encryption. Unknown meanings remain UNKNOWN.'}
    save(out / 'RESULT.json', result)
    command = ('python scripts/tier1_lore_prefix_cuts.py actual --keys ' + (out / 'LITERAL_BOOKS.jsonl').relative_to(ROOT).as_posix()
               + ' --keys-sha ' + literal_sha + ' --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction')
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(raw_source), 'SHA256': sha(raw_source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; literal books can regenerate from committed seed registry, no cache download',
        'regeneration': command, 'note': 'Fresh output path. Exact cached numeric seed/removal recipe validated against all1176 B hashes; '
                  'word/source choice remains unverified for Eye authors. Bulk ignored, gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--keys', type=Path)
    parser.add_argument('--keys-sha')
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), indent=2))
    else:
        actual(args)
