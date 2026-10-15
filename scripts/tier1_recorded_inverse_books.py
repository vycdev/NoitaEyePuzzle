#!/usr/bin/env python3
"""Screen29 stage1: prior lore-keyed inverse books, arbitrary small letter cuts.

No old module execution. Reproduce the declared seed rule and match every old
book before canonical access. E1 supplies a necessary allnine condition only.
"""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_recorded_inverse_books_20261015'
OLD = 'results/tier1_sorted_seeded_deck_20261014/'
KEY_PATH = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PINS = {
    KEY_PATH: '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835',
    OLD + 'generated/KEY_REGISTRY.json.gz': 'af8a81555eff3a709e4be49043666af9041bb8d4ab570851c756c7b5b86d3fa9',
    OLD + 'KEY_TRIAL_ROWS.json': '3bd4d7849fc09408ae780b44710efc634d516ca4fcee80060ae648b2379af02c',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
DECODED_BOOK_SHA = '9bd50f5074fe28f33eb429c0d919a85d0a13e968042bcb955646a204fcebe3f0'
J = [0] + [pow(i, -1, 83) for i in range(1, 83)]
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def crc_bzip2(data):
    value = 0xFFFFFFFF
    for byte in data:
        value ^= byte << 24
        for _ in range(8):
            value = ((value << 1) ^ (0x04C11DB7 if value & 0x80000000 else 0)) & 0xFFFFFFFF
    return value ^ 0xFFFFFFFF


def make_book(word):
    raw = unicodedata.normalize('NFC', word).lower().encode('utf-8')
    crc = crc_bzip2(raw)
    seed = 1 + crc % 2147483646
    state, pool, book = seed, list(range(83)), []
    while pool:
        state = (16807 * state) % 2147483647
        # Exact historical binary64 expression; do not substitute state/P.
        index = -int(float(len(pool)) * (float(state) * -4.656612875e-10))
        assert 0 <= index < len(pool)
        book.append(pool.pop(index))
    return {'B': book, 'seed_UTF8_hex': raw.hex(), 'seed_UTF8_sha256': sha(raw),
            'seed_spelling': raw.decode('utf-8'), 'crc_unsigned': crc,
            'seed': seed, 'terminal_state': state, 'draw_count': 83,
            'B_bytes_sha256': sha(bytes(book))}


def read_pinned(path):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == PINS[path], path
    return raw, {'path': path, 'size': len(raw), 'SHA256': sha(raw)}


def validate_books():
    keys_raw, key_pin = read_pinned(KEY_PATH)
    cache_raw, cache_pin = read_pinned(OLD + 'generated/KEY_REGISTRY.json.gz')
    trials_raw, trial_pin = read_pinned(OLD + 'KEY_TRIAL_ROWS.json')
    decoded = gzip.decompress(cache_raw)
    assert len(decoded) == 1742949 and sha(decoded) == DECODED_BOOK_SHA
    packet, cache, trials = json.loads(keys_raw), json.loads(decoded), json.loads(trials_raw)
    assert packet['unique_normalized_keys'] == len(packet['keys']) == len(cache['records']) == len(trials) == 1176
    by_id = {r['id']: r for r in cache['records']}
    aliases, cyclic, records = 0, set(), []
    for index, (row, prior_trial) in enumerate(zip(packet['keys'], trials), 1):
        kid = 'K%04d' % index
        assert row['id'] == prior_trial['key_id'] == kid
        assert sha(row['normalized'].encode('utf-8')) == row['normalization_sha256']
        prior = by_id[kid]
        assert prior['word'] == row['literal']
        generated = make_book(row['literal'])
        assert all(generated[field] == prior[field] for field in generated), kid
        expected_raw = bytes.fromhex(generated['seed_UTF8_hex'])
        assert unicodedata.normalize('NFC', row['normalized']).lower().encode('utf-8') == expected_raw
        for alias in row['literal_aliases']:
            assert unicodedata.normalize('NFC', alias).lower().encode('utf-8') == expected_raw
            aliases += 1
        base = generated['B']
        assert sorted(base) == list(range(83))
        zero = base.index(0)
        cyclic.add(tuple(base[zero:] + base[:zero]))
        records.append({'id': kid, 'word': row['literal'], **generated})
    assert aliases == 1201 and len(cyclic) == 1176
    return records, [key_pin, cache_pin, trial_pin], {
        'status': 'PASS', 'books_matched': len(records), 'literal_aliases_checked': aliases,
        'cyclic_book_classes': len(cyclic), 'book_or_seed_mismatches': 0,
        'decoded_cache_size': len(decoded), 'decoded_cache_SHA256': sha(decoded),
        'seed_recipe': 'NFC/lower/UTF8; CRC32BZIP2;1+crc%2147483646;PM16807/2147483647;binary64 removal',
        'recipe_is_a_hypothesis': True, 'old_experiments_imported_or_run': 0}


def encrypt(text, cutbook, base, slope, rho):
    deck, result = [base[(slope * i + rho) % 83] for i in range(83)], []
    for ch in text:
        cut = cutbook[ch]
        result.append(deck[cut])
        deck = [deck[(cut + J[i]) % 83] for i in range(83)]
    return result


def oracle_cuts(cipher, base, slope, rho):
    inv = pow(slope, -1, 83)
    positions = {card: ((base.index(card) - rho) * inv) % 83 for card in range(83)}
    cuts = []
    for card in cipher:
        cut = positions[card]
        cuts.append(cut)
        positions = {c: J[(p - cut) % 83] for c, p in positions.items()}
    return cuts


def baseline_later(cipher, base):
    start = base.index(cipher[0])
    deck, cuts = [base[(start + J[i]) % 83] for i in range(83)], []
    for card in cipher[1:]:
        cut = deck.index(card)
        cuts.append(cut)
        deck = [deck[(cut + J[i]) % 83] for i in range(83)]
    return cuts


def support_counts(later):
    odd, even = set(later[::2]), set(later[1::2])
    counts = []
    for slope in range(1, 83):
        inv = pow(slope, -1, 83)
        counts.append(len({slope * b % 83 for b in odd} | {inv * b % 83 for b in even}))
    return counts


def controls():
    assertions, fixtures = 0, []

    def check(condition):
        nonlocal assertions
        assert condition
        assertions += 1

    check(crc_bzip2(b'123456789') == 0xFC891918)
    check(make_book('lumikki')['B_bytes_sha256'] == 'c148208ad0e3a2def636fe8a8d4c1ce996988b10b02e7596a16654b9bc21db49')
    check(make_book('A\u0308')['B'] == make_book('\u00c4')['B'])
    words = ('lumikki', 'Kolmisilm\u00e4', 'Noita', 'V\u00e4in\u00e4m\u00f6inen')
    for seed, ((aid, alphabet), word) in enumerate(zip(ALPHABETS.items(), words), 29):
        base = make_book(word)['B']
        source = random.Random(seed)
        cutbook = dict(zip(alphabet, source.sample(range(1, 83), len(alphabet))))
        slope, rho = 1 + seed % 82, (seed * 11) % 83
        text = alphabet * 2 + ('THE EYES ARE OPEN' if aid.startswith('EN') else 'KOLME SILM\u00c4\u00c4')
        cipher = encrypt(text, cutbook, base, slope, rho)
        expected = [cutbook[ch] for ch in text]
        check(oracle_cuts(cipher, base, slope, rho) == expected)
        reverse = {b: ch for ch, b in cutbook.items()}
        check(''.join(reverse[b] for b in expected) == text)
        later = baseline_later(cipher, base)
        counts = support_counts(later)
        for s in range(1, 83):
            inv = pow(s, -1, 83)
            scaled = [b * (s if t % 2 == 0 else inv) % 83 for t, b in enumerate(later)]
            check(scaled == oracle_cuts(cipher, base, s, 0)[1:])
            check(scaled == oracle_cuts(cipher, base, s, 71)[1:])
            check(counts[s - 1] == len(set(scaled)))
        check(counts[slope - 1] == len(alphabet))
        for r in (0, 1, 40, 82):
            check(later == oracle_cuts(cipher, base, 1, r)[1:])
        fixtures.append({'alphabet': aid, 'word': word, 'base_SHA256': sha(bytes(base)),
                         'cutbook': cutbook, 'slope': slope, 'rho': rho, 'text': text,
                         'ciphertext': cipher, 'correct_initializer_later_support': len(alphabet)})
    base = make_book('Sampo')['B']
    cipher = encrypt('ABC', {'A': 0, 'B': 3, 'C': 10}, base, 7, 19)
    check(oracle_cuts(cipher, base, 7, 19) == [0, 3, 10])
    repeated = encrypt('BA', {'A': 0, 'B': 3}, base, 7, 19)
    check(repeated[0] == repeated[1] and baseline_later(repeated, base) == [0])
    return {'status': 'PASS', 'time': now(), 'assertions': assertions, 'public_fixtures': fixtures,
            'scope': 'public seed/position/parity/codebook controls; no blind fitted-key gate credit'}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Fresh output path required'
    save(out / 'CONTROLS.json', controls())
    records, pins, validation = validate_books()  # Before canonical access.
    save(out / 'BOOK_VALIDATION.json', validation)
    raw, canonical_pin = read_pinned('data/derived/messages.json')
    seq = json.loads(raw)['messages']['east1']['values'][1:]
    assert len(seq) == 98 and all(type(c) is int and 0 <= c < 83 for c in seq)
    assert all(x != y for x, y in zip(seq, seq[1:]))
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', pins + [canonical_pin])
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source), 'actual_seconds_cap': 300})
    began, hist, candidates, processed = time.monotonic(), collections.Counter(), [], 0
    with gzip.open(generated / 'CUT_TRAJECTORIES.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream, \
         (out / 'KEY_TRIAL_ROWS.jsonl').open('w', encoding='utf-8', newline='\n') as compact:
        for record in records:
            if time.monotonic() - began > 300:
                break
            base = record['B']
            later = baseline_later(seq, base)
            assert len(later) == 97 and 0 not in later
            counts = support_counts(later)
            minimum, maximum = min(counts), max(counts)
            hist[str(minimum)] += 1
            supported = {aid: [s + 1 for s, count in enumerate(counts) if count <= len(a)]
                         for aid, a in ALPHABETS.items()}
            valid = any(supported.values())
            row = {'id': record['id'], 'word': record['word'], 'message': 'east1',
                   'minimum_later_cut_support': minimum, 'maximum_later_cut_support': maximum,
                   'status': 'NEEDS_CRIB_STAGE' if valid else 'SUPPORT_OBSTRUCTION'}
            compact.write(json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n')
            stream.write(json.dumps({'id': record['id'], 'B_bytes_sha256': record['B_bytes_sha256'],
                                     'later_cuts_s1': later, 'support_counts_s1_to_s82': counts,
                                     'supported_slopes_by_inventory': supported}) + '\n')
            if valid:
                candidates.append({'id': record['id'], 'word': record['word'], 'supported': supported})
            processed += 1
    save(out / 'CANDIDATES.json', candidates)
    result = {'status': 'CAPPED_UNKNOWN' if processed < len(records) else 'CONTINUE_CRIB_STAGE' if candidates else 'NOTHING_SUPPORT_OBSTRUCTION',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'fixed1176 prior seeded books B; D0=B[s*i+rho]; inverse-J update; arbitrary injective letter cuts',
              'frame': 'c0 metadata; c1 text; header15 carries; no body reset',
              'literal_books_total': len(records), 'books_processed': processed, 'books_unvisited': len(records) - processed,
              'first8_prior_keys_included_new_cut_model': True,
              'message_trajectories_per_book': 1, 'message': 'east1', 'later_events_per_trajectory': 97,
              'later_events_total': 97 * processed, 'position_slopes_per_book': 82,
              'rotations_per_slope_covered_by_identity': 83,
              'initializer_settings_covered_including_possible_aliases': processed * 82 * 83,
              'support_minimum_histogram': dict(sorted(hist.items(), key=lambda r: int(r[0]))),
              'books_with_supported_prekeys': len(candidates),
              'actual_crib_source_files_read': 0, 'actual_crib_trials': 0, 'actual_plaintext_outputs': 0,
              'ordinary_plaintext_reencryptions': 0, 'new_key_seed_or_Q_recipes': 0,
              'limits': 'Only the recorded CRC/PM books/affine position prekeys and inverse-J/cut/frame model. '
                        'E1 is a necessary allnine condition, not nine message trajectories or a general GAK exclusion.'}
    save(out / 'RESULT.json', result)
    source_path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {'source': {'path': source_path, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library and exact four input files, including two ignored public packets',
        'regeneration': f'python {source_path} actual --out results/tier1_recorded_inverse_books_20261015/generated/reproduction',
        'note': 'Fresh output path; no old experiment executed. Fresh clone needs pinned public packets. gzip timestamps vary; decoded JSONL deterministic absent cap.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'validate-books', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        result = controls()
        print(json.dumps({k: v for k, v in result.items() if k != 'public_fixtures'}, indent=2))
    elif args.mode == 'validate-books':
        print(json.dumps(validate_books()[2], indent=2))
    else:
        actual(args.out)
